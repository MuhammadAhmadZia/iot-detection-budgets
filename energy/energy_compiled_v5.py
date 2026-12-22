#!/usr/bin/env python3
"""Energy per flow of the same detectors after compiling them to C, measured with the CPU's energy counters (RAPL).

Put this file in the folder that already holds energy_linux_v4.py, venv/ and energy_export/, then run:
    sudo ./venv/bin/python energy_compiled_v5.py
It needs gcc. It turns every exported model into C code, checks that the compiled scores equal LightGBM's scores,
and measures (1) compiled detectors on all rows, model after model, (2) compiled schemes flow by flow, as an inline
gateway would run them, and (3) the LightGBM library called once per flow, again, in the same session.
Everything is written to energy_compiled_results/. About 30 minutes. Keep the machine idle while it runs.
"""
import csv, ctypes, glob, hashlib, json, os, platform, random, shutil, subprocess, sys, time

import numpy as np
import lightgbm as lgb

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "energy_export")
OUT = os.path.join(HERE, "energy_compiled_results")
BUILD = os.path.join(OUT, "compiled")
SETTINGS = dict(repeats=30, window_s=0.3, idle_s=2.0, idle_every=20, seed=2026, warmup_s=5.0, cflags="-O2 -fPIC -shared")
QUICK = os.environ.get("ENERGY_QUICK") == "1"     # developer test mode only
if QUICK:
    SETTINGS.update(repeats=3, window_s=0.03, idle_s=0.1, warmup_s=0.1)
if not shutil.which("gcc"):
    sys.exit("gcc is missing. Install it with:  sudo apt install -y gcc   and run this script again.")
if not os.path.exists(os.path.join(EXPORT, "manifest.json")):
    sys.exit("energy_export/manifest.json was not found next to this script. Copy this file into the folder used for the first energy run.")
os.makedirs(BUILD, exist_ok=True)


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


# ---------- LightGBM model -> C ----------
def tree_c(node, ind):
    if "leaf_value" in node and "split_feature" not in node:
        return "%sreturn %r;\n" % (ind, float(node["leaf_value"]))
    if node["decision_type"] != "<=":
        raise SystemExit("Unsupported split type: %s" % node["decision_type"])
    f, t, mt, dl = node["split_feature"], float(node["threshold"]), node["missing_type"], node["default_left"]
    v = "x[%d]" % f
    if mt == "NaN":
        cond = ("!(%s > %r)" if dl else "%s <= %r") % (v, t)
    elif mt == "None":
        cond = ("%s <= %r" % (v, t)) if t < 0 else ("!(%s > %r)" % (v, t))     # NaN counts as 0
    else:
        raise SystemExit("Unsupported missing type: %s" % mt)
    return "%sif (%s) {\n%s%s} else {\n%s%s}\n" % (ind, cond, tree_c(node["left_child"], ind + " "), ind, tree_c(node["right_child"], ind + " "), ind)

def build(item):
    """One shared library per item; run_rows: model after model over all rows; run_flows: all models on each flow."""
    src, offs, k_all = ["#include <stddef.h>\n"], [], 0
    for mi, b in enumerate(item["models"]):
        d = b.dump_model(); k = d["num_tree_per_iteration"]; trees = d["tree_info"]
        for ti, tr in enumerate(trees):
            src.append("static double m%d_t%d(const double *x) {\n%s}\n" % (mi, ti, tree_c(tr["tree_structure"], " ")))
        src.append("static void m%d(const double *x, double *s) {\n" % mi)
        for c in range(k):
            src.append(" s[%d] = %s;\n" % (c, " + ".join("m%d_t%d(x)" % (mi, ti) for ti in range(len(trees)) if ti % k == c) or "0.0"))
        src.append("}\n"); offs.append((k_all, k)); k_all += k
    call = "".join
    src.append("int n_scores(void) { return %d; }\n" % k_all)
    src.append("void run_rows(const double *X, long n, long p, double *S, long reps) {\n for (long r = 0; r < reps; r++) {\n" +
               call("  for (long i = 0; i < n; i++) m%d(X + i * p, S + i * %d + %d);\n" % (mi, k_all, o) for mi, (o, _) in enumerate(offs)) +
               "  __asm__ volatile(\"\" : : \"g\"(S) : \"memory\");\n }\n}\n")
    src.append("void run_flows(const double *X, long n, long p, double *S, long reps) {\n for (long r = 0; r < reps; r++) {\n  for (long i = 0; i < n; i++) {\n" +
               call("   m%d(X + i * p, S + i * %d + %d);\n" % (mi, k_all, o) for mi, (o, _) in enumerate(offs)) +
               "   __asm__ volatile(\"\" : : \"g\"(S) : \"memory\");\n  }\n }\n}\n")
    code = "".join(src); tag = hashlib.sha256((code + SETTINGS["cflags"]).encode()).hexdigest()[:16]
    so = os.path.join(BUILD, tag + ".so")
    if not os.path.exists(so):
        c = os.path.join(BUILD, tag + ".c"); open(c, "w").write(code)
        subprocess.run(["gcc", *SETTINGS["cflags"].split(), "-o", so + ".part", c], check=True); os.replace(so + ".part", so)
    lib = ctypes.CDLL(so)
    P = ctypes.POINTER(ctypes.c_double)
    for f in (lib.run_rows, lib.run_flows):
        f.argtypes = [P, ctypes.c_long, ctypes.c_long, P, ctypes.c_long]; f.restype = None
    item.update(lib=lib, k=k_all, P=P)


# ---------- models and rows ----------
man = json.load(open(os.path.join(EXPORT, "manifest.json")))
rows = {ds: np.ascontiguousarray(np.load(os.path.join(EXPORT, r["file"])), dtype=np.float64) for ds, r in man["rows"].items()}
load = lambda f: lgb.Booster(model_file=os.path.join(EXPORT, f))
items = [dict(id=mid, dataset=m["dataset"], kind=m["kind"], technique=m["technique"], split_nodes=m["split_nodes"], models=[load(m["file"])],
              modes=["compiled, batch"]) for mid, m in man["models"].items()]
items += [dict(id=sid, dataset=s["dataset"], kind="scheme: " + s["scheme"], technique="", split_nodes=s["split_nodes"], models=[load(f) for f in s["files"]],
               modes=["compiled, batch", "compiled, flow by flow", "library, one flow per call"]) for sid, s in man["schemes"].items()]
print("Loaded %d attack-type models and %d schemes. Compiling (a few minutes the first time) ..." % (len(man["models"]), len(man["schemes"])))
t0 = time.time(); worst = 0.0
for n_, it in enumerate(items):
    build(it)
    X = rows[it["dataset"]]
    S = np.zeros((len(X), it["k"])); ref = np.column_stack([np.asarray(b.predict(X, raw_score=True, num_threads=1)).reshape(len(X), -1) for b in it["models"]])
    for fn in (it["lib"].run_rows, it["lib"].run_flows):
        S[:] = 0; fn(X.ctypes.data_as(it["P"]), len(X), X.shape[1], S.ctypes.data_as(it["P"]), 1)
        err = float(np.max(np.abs(S - ref)))
        worst = max(worst, err)
        if not err < 1e-9:
            raise SystemExit("Compiled scores differ from LightGBM for %s (largest difference %g). Stop and report this." % (it["id"], err))
    it["S"] = S
    if (n_ + 1) % 27 == 0:
        print("  %d of %d compiled and checked (%.0f s)" % (n_ + 1, len(items), time.time() - t0), flush=True)
print("All compiled scores equal LightGBM's scores (largest difference %.1e)." % worst)

core = (os.cpu_count() or 1) - 1
try:
    os.sched_setaffinity(0, {core})
except Exception:
    core = "not pinned"

def make_fn(it, mode):
    X = rows[it["dataset"]]
    if mode.startswith("library"):
        st = {"i": 0}
        def f():
            i = st["i"] % len(X); st["i"] += 1; x = X[i:i + 1]
            for b in it["models"]:
                b.predict(x, num_threads=1)
            return 1
        return f
    c = it["lib"].run_rows if "batch" in mode else it["lib"].run_flows
    a = (X.ctypes.data_as(it["P"]), len(X), X.shape[1], it["S"].ctypes.data_as(it["P"]))
    t = time.perf_counter(); c(*a, 5); t = (time.perf_counter() - t) / 5
    reps = max(1, int(0.01 / max(t, 1e-9)))          # one call into C lasts about 10 ms, so the Python side is negligible
    def f():
        c(*a, reps); return reps * len(X)
    return f

def first_line(p, key=None):
    try:
        for line in open(p):
            if key is None: return line.strip()
            if line.startswith(key): return line.split(":", 1)[1].strip()
    except Exception:
        pass
    return "unknown"

ENV = {"date_utc": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "cpu": first_line("/proc/cpuinfo", "model name"), "machine": platform.machine(),
       "logical_cpus": os.cpu_count(), "kernel": platform.release(), "python": platform.python_version(), "numpy": np.__version__, "lightgbm": lgb.__version__,
       "gcc": subprocess.run(["gcc", "-dumpfullversion"], capture_output=True, text=True).stdout.strip(), "measurement": MODE, "rapl_packages": len(ZONES),
       "pinned_core": core, "governor": first_line("/sys/devices/system/cpu/cpu%s/cpufreq/scaling_governor" % (core if isinstance(core, int) else 0)),
       "settings": SETTINGS, "quick_mode": QUICK}
json.dump(ENV, open(os.path.join(OUT, "compiled_env.json"), "w"), indent=2); print(json.dumps(ENV, indent=2))
if MODE != "rapl":
    print("\nNOTE: energy counters are not readable, so only CPU time is measured. On the Linux machine, run with sudo.\n")

# ---------- measurement ----------
rng = random.Random(SETTINGS["seed"])
jobs = [(it, mode, make_fn(it, mode)) for it in items for mode in it["modes"]]
measure(jobs[0][2], SETTINGS["warmup_s"])
MEAS = os.path.join(OUT, "compiled_measurements.csv")
cols = ["repeat", "id", "dataset", "kind", "technique", "split_nodes", "models", "mode", "flows", "seconds", "joules", "idle_watts"]
with open(MEAS, "w", newline="") as f:
    csv.writer(f).writerow(cols)
idle_w = [idle(SETTINGS["idle_s"])]; t_start = time.time(); done = 0; recs = []
for rep in range(SETTINGS["repeats"]):
    order = jobs[:]; rng.shuffle(order); new = []
    for it, mode, fn in order:
        if done and done % SETTINGS["idle_every"] == 0:
            idle_w.append(idle(SETTINGS["idle_s"]))
        n, t, j = measure(fn, SETTINGS["window_s"]); done += 1
        new.append([rep, it["id"], it["dataset"], it["kind"], it["technique"], it["split_nodes"], len(it["models"]), mode, n, t, j, idle_w[-1]])
    with open(MEAS, "a", newline="") as f:
        csv.writer(f).writerows(new)
    recs += new; el = time.time() - t_start
    print("repeat %2d/%d done | %.1f min elapsed, about %.1f min left" % (rep + 1, SETTINGS["repeats"], el / 60, el / (rep + 1) * (SETTINGS["repeats"] - rep - 1) / 60), flush=True)

# ---------- summary ----------
idle_med = float(np.median(idle_w)); by = {}
for r in recs:
    by.setdefault((r[1], r[7]), []).append(r)
summary = []
for (mid, mode), v in by.items():
    n, t, j = (np.array([r[c] for r in v], float) for c in (8, 9, 10)); ns = t / n * 1e9; net = (j - idle_med * t) / n * 1e6; r = v[0]
    q = lambda a, p: float(np.percentile(a, p)) if np.isfinite(a).all() else float("nan")
    summary.append(dict(dataset=r[2], kind=r[3], technique=r[4], split_nodes=r[5], models=r[6], mode=mode, repeats=len(v), ns_per_flow=round(q(ns, 50), 2),
                        net_uj_per_flow=round(q(net, 50), 5), net_uj_q25=round(q(net, 25), 5), net_uj_q75=round(q(net, 75), 5)))
metric = "net_uj_per_flow" if MODE == "rapl" else "ns_per_flow"
base = {(s["dataset"], s["mode"]): s[metric] for s in summary if s["kind"] == "scheme: one attack detector (knee)"}
for s in summary:
    s["ratio_to_one_detector"] = round(s[metric] / base[(s["dataset"], s["mode"])], 2) if s["kind"].startswith("scheme") else ""
summary.sort(key=lambda s: (not s["kind"].startswith("scheme"), s["mode"], s["dataset"], s["kind"], s["split_nodes"]))
with open(os.path.join(OUT, "compiled_summary.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(summary[0])); w.writeheader(); w.writerows(summary)

def table(rs, cs):
    return "\n".join(["| " + " | ".join(cs) + " |", "|" + "---|" * len(cs)] + ["| " + " | ".join(str(r[c]) for c in cs) + " |" for r in rs])
neg = sum(1 for s in summary if MODE == "rapl" and s["net_uj_per_flow"] < 0)
integ = [dict(item="Energy counters readable (RAPL)", expected="yes", found="yes" if MODE == "rapl" else "no"),
         dict(item="Models and schemes compiled, scores equal to LightGBM", expected=len(items), found=len(items)),
         dict(item="Repeats per measurement", expected=30, found=min(s["repeats"] for s in summary)),
         dict(item="Measurements with negative net energy", expected=0, found=neg)]
for r in integ: r["status"] = "OK" if str(r["expected"]) == str(r["found"]) else "CHECK"
integ += [dict(item="Largest score difference, compiled against LightGBM", expected="-", found="%.1e" % worst, status="INFO"),
          dict(item="Idle package power (W): median, lowest, highest of %d readings" % len(idle_w), expected="-", found="%.2f, %.2f, %.2f" % (idle_med, min(idle_w), max(idle_w)), status="INFO")]
c = ["dataset", "kind", "models", "split_nodes", "mode", "ns_per_flow", "net_uj_per_flow", "net_uj_q25", "net_uj_q75", "ratio_to_one_detector"]
L = ["# COMPILED_RESULTS_FOR_CLAUDE: compiled detectors on the Linux machine", "", "Written by energy_compiled_v5.py. Every number comes from this run. Values are medians over the repeats, per flow. "
     "`net_uj` is CPU package energy minus idle power times run time, in microjoules. `ratio_to_one_detector` divides by the single attack detector of budget size in the same dataset and mode (based on %s)." % metric, "",
     "## Part 1. Integrity", "", table(integ, ["item", "expected", "found", "status"]), "", "## Part 2. Machine", "", "```json", json.dumps(ENV, indent=2), "```", ""]
for i, mode in enumerate(("compiled, flow by flow", "compiled, batch", "library, one flow per call")):
    L += ["## Part %d. Deployment schemes: %s" % (i + 3, mode), "", table([s for s in summary if s["kind"].startswith("scheme") and s["mode"] == mode], c), ""]
L += ["## Part 6. Attack-type models: compiled, batch", "", table([s for s in summary if not s["kind"].startswith("scheme")], ["dataset", "technique", "kind", "split_nodes", "ns_per_flow", "net_uj_per_flow", "net_uj_q25", "net_uj_q75"]), "", "END OF COMPILED RESULTS"]
RES = os.path.join(OUT, "COMPILED_RESULTS_FOR_CLAUDE.md"); open(RES, "w").write("\n".join(L))
if os.environ.get("SUDO_UID"):                       # give the files back to the normal user
    for d, _, fs in os.walk(OUT):
        for p in [d] + [os.path.join(d, x) for x in fs]:
            os.chown(p, int(os.environ["SUDO_UID"]), int(os.environ["SUDO_GID"]))
print("\n" + table(integ, ["item", "expected", "found", "status"])); print("\nSaved:", RES); print("COMPILED ENERGY RUN FINISHED")
