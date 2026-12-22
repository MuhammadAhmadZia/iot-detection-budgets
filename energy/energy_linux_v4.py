#!/usr/bin/env python3
"""Energy per prediction of the exported detectors, measured with the CPU's own energy counters (RAPL).

Usage (from the folder that holds this file and the energy_export folder):
    sudo ./venv/bin/python energy_linux_v4.py
Without sudo the counters are usually unreadable; the script then measures CPU time only and says so.
It reads the models in energy_export/, runs them on one CPU core, and writes everything to energy_results/.
About 20 to 30 minutes. Keep the machine otherwise idle while it runs (close browsers and other programs).
"""
import glob, json, os, platform, random, sys, time

import numpy as np
import lightgbm as lgb

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "energy_export")
OUT = os.path.join(HERE, "energy_results")
SETTINGS = dict(repeats=30, window_s=0.3, idle_s=2.0, idle_every=20, single_row_window_s=0.3, seed=2026, warmup_s=5.0)
QUICK = os.environ.get("ENERGY_QUICK") == "1"     # developer test mode only
if QUICK:
    SETTINGS.update(repeats=2, window_s=0.02, idle_s=0.1, single_row_window_s=0.02, warmup_s=0.1)
os.makedirs(OUT, exist_ok=True)


# ---------- energy counters ----------
def rapl_zones():
    zones = []
    root = os.environ.get("RAPL_ROOT", "/sys/class/powercap")      # RAPL_ROOT: developer test only
    for z in sorted(glob.glob(root + "/intel-rapl:*")):
        if z.count(":") != 1:          # top-level zones only (one per CPU package)
            continue
        try:
            name = open(z + "/name").read().strip()
            int(open(z + "/energy_uj").read())
            rng = int(open(z + "/max_energy_range_uj").read())
        except Exception:
            continue
        if name.startswith("package"):
            zones.append((z + "/energy_uj", rng))
    return zones

ZONES = rapl_zones()
MODE = "rapl" if ZONES else "time only"

def read_energy():
    return [int(open(p).read()) for p, _ in ZONES]

def energy_between(e0, e1):
    tot = 0
    for (p, rng), a, b in zip(ZONES, e0, e1):
        tot += b - a if b >= a else b + rng - a
    return tot / 1e6          # joules


def measure(fn, window):
    """Run fn() repeatedly for at least `window` seconds; return (predictions, seconds, joules or nan)."""
    n = 0
    e0 = read_energy() if ZONES else None
    t0 = time.perf_counter()
    while True:
        n += fn()
        t = time.perf_counter() - t0
        if t >= window:
            break
    e1 = read_energy() if ZONES else None
    return n, t, (energy_between(e0, e1) if ZONES else float("nan"))

def idle(seconds):
    e0 = read_energy() if ZONES else None
    t0 = time.perf_counter(); time.sleep(seconds); t = time.perf_counter() - t0
    return (energy_between(e0, read_energy()) / t) if ZONES else float("nan")


# ---------- models and rows ----------
man = json.load(open(os.path.join(EXPORT, "manifest.json")))
rows = {ds: np.ascontiguousarray(np.load(os.path.join(EXPORT, r["file"])), dtype=np.float64) for ds, r in man["rows"].items()}
items = []
for mid, m in man["models"].items():
    items.append(dict(id=mid, dataset=m["dataset"], kind=m["kind"], technique=m["technique"], split_nodes=m["split_nodes"],
                      models=[lgb.Booster(model_file=os.path.join(EXPORT, m["file"]))], modes=["batch"]))
for sid, s in man.get("schemes", {}).items():
    items.append(dict(id=sid, dataset=s["dataset"], kind="scheme: " + s["scheme"], technique="", split_nodes=s["split_nodes"],
                      models=[lgb.Booster(model_file=os.path.join(EXPORT, f)) for f in s["files"]], modes=["batch", "single row"]))
print("Loaded %d technique models and %d deployment schemes; rows: %s" % (
    len(man["models"]), len(man.get("schemes", {})), {k: v.shape for k, v in rows.items()}))

core = (os.cpu_count() or 1) - 1
try:
    os.sched_setaffinity(0, {core})
except Exception:
    core = "not pinned"

def batch_fn(item):
    X = rows[item["dataset"]]
    def f():
        for b in item["models"]:
            b.predict(X, num_threads=1)
        return len(X)
    return f

def single_fn(item):
    X = rows[item["dataset"]]; state = {"i": 0}
    def f():
        i = state["i"] % len(X); state["i"] += 1
        x = X[i:i + 1]
        for b in item["models"]:
            b.predict(x, num_threads=1)
        return 1
    return f

def governor():
    try:
        return open("/sys/devices/system/cpu/cpu%s/cpufreq/scaling_governor" % (core if isinstance(core, int) else 0)).read().strip()
    except Exception:
        return "unknown"

def cpu_model():
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except Exception:
        pass
    return platform.processor()

ENV = {"date_utc": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "cpu": cpu_model(), "logical_cpus": os.cpu_count(),
       "kernel": platform.release(), "python": platform.python_version(), "numpy": np.__version__, "lightgbm": lgb.__version__,
       "measurement": MODE, "rapl_packages": len(ZONES), "pinned_core": core, "governor": governor(), "running_as_root": os.geteuid() == 0,
       "settings": SETTINGS, "quick_mode": QUICK}
json.dump(ENV, open(os.path.join(OUT, "energy_env.json"), "w"), indent=2)
print(json.dumps(ENV, indent=2))
if MODE != "rapl":
    print("\nNOTE: energy counters are not readable, so only CPU time is measured. Run with sudo to measure energy.\n")

# ---------- measurement ----------
rng = random.Random(SETTINGS["seed"])
jobs = [(it, mode) for it in items for mode in it["modes"]]
for it, mode in jobs:                                   # check every model runs before measuring
    (batch_fn(it) if mode == "batch" else single_fn(it))()
measure(batch_fn(items[0]), SETTINGS["warmup_s"])       # warm-up
MEAS = os.path.join(OUT, "energy_measurements.csv")
with open(MEAS, "w") as f:
    f.write("repeat,id,dataset,kind,technique,split_nodes,mode,predictions,seconds,joules,idle_watts\n")
idle_w = [idle(SETTINGS["idle_s"])]
t_start = time.time(); done = 0
for rep in range(SETTINGS["repeats"]):
    order = jobs[:]; rng.shuffle(order)                 # random order spreads temperature drift over all models
    for it, mode in order:
        if done % SETTINGS["idle_every"] == 0 and done:
            idle_w.append(idle(SETTINGS["idle_s"]))
        fn = batch_fn(it) if mode == "batch" else single_fn(it)
        n, t, j = measure(fn, SETTINGS["window_s"] if mode == "batch" else SETTINGS["single_row_window_s"])
        with open(MEAS, "a") as f:
            f.write('%d,%s,%s,"%s","%s",%d,%s,%d,%.6f,%.6f,%.4f\n' % (rep, it["id"], it["dataset"], it["kind"], it["technique"],
                                                                      it["split_nodes"], mode, n, t, j, idle_w[-1]))
        done += 1
    el = time.time() - t_start
    print("repeat %2d/%d done | %.1f min elapsed, about %.1f min left" % (rep + 1, SETTINGS["repeats"], el / 60, el / (rep + 1) * (SETTINGS["repeats"] - rep - 1) / 60))

# ---------- summary ----------
import csv
recs = list(csv.DictReader(open(MEAS)))
idle_med = float(np.median(idle_w)) if MODE == "rapl" else float("nan")
by = {}
for r in recs:
    k = (r["id"], r["mode"])
    n, t, j = int(r["predictions"]), float(r["seconds"]), float(r["joules"])
    by.setdefault(k, {"r": r, "us": [], "gross": [], "net": []})
    by[k]["us"].append(t / n * 1e6)
    if MODE == "rapl":
        by[k]["gross"].append(j / n * 1e6)
        by[k]["net"].append((j - idle_med * t) / n * 1e6)
summary = []
for (mid, mode), v in by.items():
    r = v["r"]
    q = lambda a, p: float(np.percentile(a, p)) if a else float("nan")
    summary.append(dict(id=mid, dataset=r["dataset"], kind=r["kind"], technique=r["technique"], split_nodes=int(r["split_nodes"]), mode=mode,
                        repeats=len(v["us"]), us_per_prediction=round(q(v["us"], 50), 3),
                        net_uj_per_prediction=round(q(v["net"], 50), 3), net_uj_q25=round(q(v["net"], 25), 3), net_uj_q75=round(q(v["net"], 75), 3),
                        gross_uj_per_prediction=round(q(v["gross"], 50), 3)))
summary.sort(key=lambda s: (s["dataset"], s["kind"], s["split_nodes"]))
with open(os.path.join(OUT, "energy_summary.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(summary[0])); w.writeheader(); w.writerows(summary)

def spearman(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3:
        return float("nan")
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])

def md_table(rows_, cols):
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for r in rows_:
        out.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
    return "\n".join(out)

metric = "net_uj_per_prediction" if MODE == "rapl" else "us_per_prediction"
corr = []
for ds in sorted(set(s["dataset"] for s in summary)):
    t = [s for s in summary if s["dataset"] == ds and s["kind"].startswith("technique") and s["mode"] == "batch"]
    big = [s for s in t if s["split_nodes"] > 20]
    corr.append(dict(dataset=ds, models=len(t), **{"Spearman nodes vs %s, all models" % metric: round(spearman([s["split_nodes"] for s in t], [s[metric] for s in t]), 2),
                                                  "models > 20 nodes": len(big),
                                                  "Spearman, models > 20 nodes": round(spearman([s["split_nodes"] for s in big], [s[metric] for s in big]), 2)}))
neg = sum(1 for s in summary if MODE == "rapl" and s["net_uj_per_prediction"] < 0)
integ = [dict(item="Energy counters readable (RAPL)", expected="yes", found="yes" if MODE == "rapl" else "no"),
         dict(item="Technique models measured", expected=len(man["models"]), found=len({s["id"] for s in summary if s["kind"].startswith("technique")})),
         dict(item="Deployment schemes measured", expected=len(man.get("schemes", {})), found=len({s["id"] for s in summary if s["kind"].startswith("scheme")})),
         dict(item="Repeats per measurement", expected=SETTINGS["repeats"], found=min(s["repeats"] for s in summary)),
         dict(item="Measurements with negative net energy", expected=0, found=neg),
         dict(item="Idle package power, median of %d readings (W)" % len(idle_w), expected="-", found=round(idle_med, 2) if MODE == "rapl" else "n/a"),
         dict(item="Idle package power, lowest to highest (W)", expected="-",
              found=("%.2f to %.2f" % (min(idle_w), max(idle_w))) if MODE == "rapl" else "n/a")]
for r in integ:
    r["status"] = "OK" if str(r["expected"]) == str(r["found"]) else ("INFO" if r["expected"] == "-" else "CHECK")

L = ["# ENERGY_RESULTS_FOR_CLAUDE: full_v4 energy run on the Linux machine", "",
     "Written by energy_linux_v4.py. Every number in this file comes from this run. Energy is the CPU package energy (RAPL) while one "
     "core runs the models, minus the idle package power times the run time (`net`); `gross` keeps the idle part. Values are medians "
     "over %d repeats, in microjoules (uJ) or microseconds (us) per prediction. Batch = %d rows per call; single row = one row per call."
     % (SETTINGS["repeats"], len(next(iter(rows.values())))), "",
     "## Part 1. Integrity", "", md_table(integ, ["item", "expected", "found", "status"]), "",
     "## Part 2. Machine", "", "```json", json.dumps(ENV, indent=2), "```", "",
     "## Part 3. Does model size track energy?", "", md_table(corr, list(corr[0])), "",
     "## Part 4. Deployment schemes", "",
     md_table([s for s in summary if s["kind"].startswith("scheme")],
              ["dataset", "kind", "split_nodes", "mode", "us_per_prediction", "net_uj_per_prediction", "net_uj_q25", "net_uj_q75", "gross_uj_per_prediction"]), "",
     "## Part 5. Technique models (batch)", "",
     md_table([s for s in summary if s["kind"].startswith("technique")],
              ["dataset", "technique", "kind", "split_nodes", "us_per_prediction", "net_uj_per_prediction", "net_uj_q25", "net_uj_q75", "gross_uj_per_prediction"]), "",
     "Files: energy_results/energy_measurements.csv (every measurement), energy_summary.csv, energy_env.json.", "", "END OF ENERGY RESULTS"]
open(os.path.join(OUT, "ENERGY_RESULTS_FOR_CLAUDE.md"), "w").write("\n".join(L))
print("\n".join(L[:12 + len(integ)]))
print("\nSaved:", os.path.join(OUT, "ENERGY_RESULTS_FOR_CLAUDE.md"))
print("ENERGY RUN FINISHED")
