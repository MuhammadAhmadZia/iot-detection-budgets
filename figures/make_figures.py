"""Builds Figures 1-6 of the detection-budget paper from the study's result tables.
Usage: python make_figures.py DATA_DIR OUT_DIR
DATA_DIR holds the CSV files written by detection_budget_full_v4.ipynb plus the energy_*.csv files."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt

DATA, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
mpl.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "Arial", "DejaVu Sans"], "font.size": 8,
    "axes.labelsize": 8, "axes.titlesize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "xtick.minor.width": 0.4, "ytick.minor.width": 0.4, "pdf.fonttype": 42, "legend.frameon": False, "axes.titlelocation": "left"})
W = 6.5
D = ["CICIoT2023", "CIC-IIoT-2025", "CICIoMT2024"]
NAME = {D[0]: "CICIoT2023", D[1]: "CIC IIoT 2025", D[2]: "CICIoMT2024"}
COL = {D[0]: "#1B5E9B", D[1]: "#C8641B", D[2]: "#2F7F6B"}
MK = {D[0]: "o", D[1]: "s", D[2]: "^"}
GREY = "#6B6B6B"
TOP = "L2 +10s"

bud = pd.read_csv(DATA / "budgets.csv"); sweep = pd.read_csv(DATA / "sweep_all_runs.csv")
trans = pd.read_csv(DATA / "transfer_summary.csv")
esch = pd.read_csv(DATA / "energy_schemes.csv"); etyp = pd.read_csv(DATA / "energy_types.csv")
cost = pd.read_csv(DATA / "cost.csv"); cost["kind"] = "technique " + cost.model
etyp = etyp.merge(cost[["dataset", "technique", "kind", "trees", "depth"]], left_on=["dataset", "attack_type", "kind"], right_on=["dataset", "technique", "kind"])
etyp["comparisons"] = etyp.trees * etyp.depth
b2 = bud[bud.level == TOP].set_index(["dataset", "technique"])


def save(fig, name):
    fig.savefig(OUT / (name + ".png"), dpi=600); fig.savefig(OUT / (name + ".pdf")); FIGS[name] = fig


def log_nodes(ax, axis="x", hi=None):
    a = ax.xaxis if axis == "x" else ax.yaxis
    (ax.set_xscale if axis == "x" else ax.set_yscale)("log")
    a.set_major_locator(mpl.ticker.FixedLocator([1, 10, 100, 1000, 10000]))
    a.set_major_formatter(mpl.ticker.FixedFormatter(["1", "10", "100", "1,000", "10,000"]))
    a.set_minor_formatter(mpl.ticker.NullFormatter())


FIGS = {}

# ---------- Figure 1: workflow of the study ----------
from matplotlib.patches import FancyBboxPatch
INK, LINE, BLUE, PALE = "#1A1A1A", "#59636E", COL[D[0]], "#A9C4DE"
fig = plt.figure(figsize=(W, 4.85)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, 4.85); ax.axis("off")
BH = 1.2; Y = (3.55, 1.98, 0.08); BW, GAP = 1.26, 0.245; BW3, GAP3 = 1.02, 0.169; X0 = 0.32
FILL = ("#F3F6F9", "#EAF1F8", "#F3F6F9")
cx = [X0 + BW / 2 + i * (BW + GAP) for i in range(4)]; cx3 = [X0 + BW3 / 2 + i * (BW3 + GAP3) for i in range(5)]


def box(c, row, n, title, sub, w=BW):
    y = Y[row]
    ax.add_patch(FancyBboxPatch((c - w / 2, y), w, BH, boxstyle="round,pad=0,rounding_size=0.06", fc=FILL[row], ec="#AEB8C2", lw=0.7, zorder=1))
    ax.text(c - w / 2 + 0.06, y + BH - 0.06, str(n), ha="left", va="top", fontsize=7, color=GREY, zorder=3)
    ax.text(c, y + 0.46, title, ha="center", va="center", fontsize=8, fontweight="bold", color=INK, zorder=3)
    ax.text(c, y + 0.215, sub, ha="center", va="center", fontsize=7, color=INK, linespacing=1.15, zorder=3)
    return c, y + 0.83  # centre of the pictogram


def arrow(p, q_, **k):
    ax.annotate("", q_, p, arrowprops=dict(arrowstyle="-|>,head_width=0.18,head_length=0.36", lw=1.1, color=LINE, shrinkA=0, shrinkB=0, **k), zorder=2)


def rect(x, y, w, h, c): ax.add_patch(plt.Rectangle((x, y), w, h, fc=c, lw=0, zorder=3))


for row, t in enumerate(("Data", "Detection budget", "Evaluation")):
    ax.text(0.13, Y[row] + BH / 2, t, rotation=90, ha="center", va="center", fontsize=8, color=GREY)
# row 1, left to right
x, y = box(cx[0], 0, 1, "Three testbeds", "flow records from\nthe IoT-PRISM release")
for i, d in enumerate(D): ax.scatter(x + (i - 1) * 0.3, y, s=85, marker=MK[d], color=COL[d], lw=0, zorder=3)
x, y = box(cx[1], 0, 2, "Clean and sample", "10 s of history, duplicates\nremoved, split by time")
for i in range(5): rect(x - 0.36, y - 0.19 + i * 0.085, 0.45, 0.055, BLUE); rect(x + 0.13, y - 0.19 + i * 0.085, 0.23, 0.055, PALE)
x, y = box(cx[2], 0, 3, "19 attack types", "mapped to MITRE ATT&CK\ntactics and techniques")
for j, n in enumerate((12, 4, 2, 1)):
    for i in range(n): rect(x - 0.42 + i * 0.071, y + 0.12 - j * 0.1, 0.052, 0.07, (BLUE, "#5B8DBD", PALE, "#C8641B")[j])
x, y = box(cx[3], 0, 4, "Three history levels", "record only, 1 s, or 10 s\n(137, 176, 196 features)")
for i, w_ in enumerate((0.0, 0.10, 0.62)): rect(x + 0.27 - w_, y + 0.10 - i * 0.13, w_, 0.09, PALE); rect(x + 0.27, y + 0.10 - i * 0.13, 0.09, 0.09, BLUE)
# row 2, right to left
g = sweep[(sweep.dataset == D[0]) & (sweep.level == TOP) & (sweep.technique == "ARP spoofing") & (sweep.seed == 0)]
rounds, deps = sorted(g.trees.unique()), sorted(g.depth.unique())
x, y = box(cx[3], 1, 5, "Train 45 sizes", "3 depths, 1 to 200 trees,\nper attack, five seeds")
ax.scatter([x - 0.42 + 0.06 * rounds.index(t) for t in g.trees], [y - 0.14 + 0.14 * deps.index(z) for z in g.depth], s=1.5 + 32 * g.split_nodes / g.split_nodes.max(), color=BLUE, lw=0, zorder=3)
x, y = box(cx[2], 1, 6, "Set the threshold", "highest F1 on the\nvalidation rows")
u = np.linspace(-1, 1, 80); ax.plot(x + 0.42 * u, y - 0.17 + 0.33 * np.exp(-((u - 0.15) / 0.42) ** 2), color=BLUE, lw=1.2, zorder=3)
ax.plot([x + 0.063] * 2, [y - 0.19, y + 0.2], color="#C8641B", lw=1.0, ls=(0, (3, 2)), zorder=3)
best = g.sort_values(["val_f1", "split_nodes"], ascending=[False, True]).iloc[0]
knee = g[g.val_f1 >= best.val_f1 - 0.01].sort_values(["split_nodes", "trees"]).iloc[0]
for c_, n_, t_, sub_, pick in ((cx[1], 7, "Find the best", "size with the highest\nvalidation F1", best), (cx[0], 8, "Read the budget", "smallest size within\n0.01 F1 of the best", knee)):
    x, y = box(c_, 1, n_, t_, sub_)
    fx = lambda v: x - 0.42 + 0.84 * np.log10(v) / np.log10(7469); fy = lambda v: y - 0.2 + 0.36 * (v - 0.7) / 0.29
    ax.scatter(fx(g.split_nodes), fy(g.val_f1), s=3.5, color="#9FB3C8", lw=0, zorder=3)
    ax.scatter(fx(pick.split_nodes), fy(pick.val_f1), s=30, marker="D", facecolor="white" if n_ == 7 else BLUE, edgecolor=BLUE, lw=1.1, zorder=4)
# row 3, parallel evaluations
x, y = box(cx3[0], 2, 9, "Agreement", "order of budgets\nacross testbeds", BW3)
for l_, r_ in ((0, 1), (1, 0), (2, 2), (3, 3)):
    ax.plot([x - 0.22, x + 0.22], [y + 0.16 - 0.11 * l_, y + 0.16 - 0.11 * r_], color="#9FB3C8", lw=0.9, zorder=3)
    ax.scatter([x - 0.22], [y + 0.16 - 0.11 * l_], s=11, color=BLUE, lw=0, zorder=4); ax.scatter([x + 0.22], [y + 0.16 - 0.11 * r_], s=11, marker="s", color=COL[D[1]], lw=0, zorder=4)
x, y = box(cx3[1], 2, 10, "Transfer", "other testbeds,\nno retraining", BW3)
for d, sx in ((D[0], -0.27), (D[1], 0.27)): ax.scatter(x + sx, y, s=62, marker=MK[d], color=COL[d], lw=0, zorder=3)
arrow((x - 0.15, y + 0.05), (x + 0.15, y + 0.05)); arrow((x + 0.15, y - 0.05), (x - 0.15, y - 0.05))
x, y = box(cx3[2], 2, 11, "History", "F1 and size at\neach history level", BW3)
for i, (p_, q_) in enumerate(((0.28, -0.28), (0.1, -0.2), (0.24, -0.02))):
    yy = y + 0.13 - 0.13 * i; ax.plot([x + p_, x + q_], [yy, yy], color="#C9CED4", lw=1.4, zorder=3)
    ax.scatter(x + p_, yy, s=15, facecolor="white", edgecolor=BLUE, lw=0.9, zorder=4); ax.scatter(x + q_, yy, s=15, color=BLUE, lw=0, zorder=4)
x, y = box(cx3[3], 2, 12, "Deployment", "six schemes that\ncover all attacks", BW3)
for j, n in enumerate((1, 4, 19)):
    for i in range(n): rect(x - 0.37 + i * 0.0395, y + 0.08 - j * 0.13, 0.028, 0.085, BLUE)
x, y = box(cx3[4], 2, 13, "Energy", "CPU counters,\n30 repeats", BW3)
ax.plot([x - 0.37, x - 0.22, x - 0.22, x - 0.02, x - 0.02, x + 0.1, x + 0.1, x + 0.25, x + 0.25, x + 0.37], [y + v for v in (-0.15, -0.15, 0.13, 0.13, -0.15, -0.15, 0.13, 0.13, -0.15, -0.15)], color="#C8641B", lw=1.2, zorder=3)
# flow
m1, m2 = Y[0] + BH / 2, Y[1] + BH / 2
for i in range(3):
    arrow((cx[i] + BW / 2, m1), (cx[i + 1] - BW / 2, m1)); arrow((cx[i + 1] - BW / 2, m2), (cx[i] + BW / 2, m2))
arrow((cx[3], Y[0]), (cx[3], Y[1] + BH)); ax.text(cx[3] - 0.07, (Y[0] + Y[1] + BH) / 2, "training part", ha="right", va="center", fontsize=7.5)
yb = Y[2] + BH + 0.42
ax.plot([cx[0], cx[0]], [Y[1], yb], color=LINE, lw=1.1, zorder=2); ax.plot([cx3[0], cx3[4]], [yb, yb], color=LINE, lw=1.1, zorder=2, solid_capstyle="round")
for c in cx3: arrow((c, yb), (c, Y[2] + BH))
ax.text((cx3[2] + cx3[3]) / 2, yb + 0.03, "budget and best detectors", ha="center", va="bottom", fontsize=7.5)
arrow((cx3[3] + BW3 / 2, Y[2] + BH / 2), (cx3[4] - BW3 / 2, Y[2] + BH / 2))
xr = W - 0.14; yd = yb
ax.plot([cx[3] + BW / 2, xr, xr, cx3[4] + 0.0], [m1, m1, yd, yd], color="#C8641B", lw=1.0, ls=(0, (4, 2.5)), zorder=2)
ax.text(xr - 0.05, m2, "test part", rotation=90, ha="right", va="center", fontsize=7.5, color="#A34E12")
save(fig, "Fig1_workflow")

# ---------- Figure 2: how a budget is read ----------
fig, axs = plt.subplots(1, 2, figsize=(W, 2.5), sharey=True)
fig.subplots_adjust(left=0.085, right=0.985, bottom=0.18, top=0.9, wspace=0.08)
for ax, (ds, t) in zip(axs, [(D[0], "Port scan"), (D[0], "ARP spoofing")]):
    g = sweep[(sweep.dataset == ds) & (sweep.level == TOP) & (sweep.technique == t) & (sweep.seed == 0)]
    best = g.sort_values(["val_f1", "split_nodes"], ascending=[False, True]).iloc[0]
    knee = g[g.val_f1 >= best.val_f1 - 0.01].sort_values(["split_nodes", "trees"]).iloc[0]
    ax.axhspan(best.val_f1 - 0.01, best.val_f1, color="#DCE6F0", lw=0, zorder=0)
    ax.scatter(g.split_nodes, g.val_f1, s=11, color="#9FB3C8", lw=0, zorder=2)
    ax.scatter([knee.split_nodes], [knee.val_f1], s=48, marker="D", color=COL[D[0]], zorder=4, clip_on=False)
    ax.scatter([best.split_nodes], [best.val_f1], s=48, marker="D", facecolor="white", edgecolor=COL[D[0]], lw=1.3, zorder=4)
    log_nodes(ax); ax.set_xlim(0.75, 16000); ax.set_ylim(0.62, 1.02)
    ax.set_title(t); ax.set_xlabel("Model size (split nodes)")
    kn, cn = int(knee.split_nodes), int(best.split_nodes)
    ax.annotate("budget detector,\n%s node%s" % (format(kn, ","), "" if kn == 1 else "s"), (knee.split_nodes, knee.val_f1),
                xytext=(10, -22) if kn == 1 else (-18, -40), textcoords="offset points", ha="left" if kn == 1 else "right",
                arrowprops=dict(arrowstyle="-", lw=0.6, color=GREY, shrinkB=4))
    ax.annotate("best detector,\n%s nodes" % format(cn, ","), (best.split_nodes, best.val_f1),
                xytext=(4, -40) if kn == 1 else (12, -66), textcoords="offset points", ha="left" if kn == 1 else "right",
                arrowprops=dict(arrowstyle="-", lw=0.6, color=GREY, shrinkB=4))
axs[0].set_ylabel("Validation F1")
save(fig, "Fig2_budget_reading")

# ---------- Figure 3: budgets ----------
tac = {"Impact": [], "Reconnaissance": [], "Credential Access": [], "Initial Access": []}
for t in b2.loc[D[0]].sort_values("knee_nodes").index:
    tac[b2.loc[(D[0], t)].tactic].append(t)
fig, ax = plt.subplots(figsize=(W, 4.5)); fig.subplots_adjust(left=0.225, right=0.825, bottom=0.095, top=0.94)
y, ticks, labs = 0, [], []
for T, tl in tac.items():
    y0 = y
    for t in tl:
        v = [b2.loc[(d, t)].knee_nodes for d in D if (d, t) in b2.index]
        ax.plot([min(v), max(v)], [y, y], color="#C9CED4", lw=1.4, zorder=1, solid_capstyle="round")
        for d, off in zip(D, (-0.2, 0.0, 0.2)):
            if (d, t) in b2.index:
                ax.scatter(b2.loc[(d, t)].knee_nodes, y + off, s=30, marker=MK[d], color=COL[d], zorder=3, lw=0.5, edgecolor="white", clip_on=False)
        ticks.append(y); labs.append(t); y += 1
    ax.text(1.02, (y0 + y - 1) / 2, T, transform=ax.get_yaxis_transform(), va="center", color=GREY)
    if T != "Initial Access":
        ax.axhline(y, color="#E3E6EA", lw=0.7, zorder=0)
    y += 1
ax.set_yticks(ticks, labs); ax.tick_params(axis="y", length=0); ax.set_ylim(y - 1.4, -0.6)
log_nodes(ax); ax.set_xlim(0.8, 5000); ax.set_xlabel("Budget: smallest detector within 0.01 F1 of the best (split nodes)")
h = [plt.Line2D([], [], marker=MK[d], color=COL[d], ls="", ms=5.2, label=NAME[d]) for d in D]
ax.legend(handles=h, loc="lower left", bbox_to_anchor=(-0.01, 1.0), ncol=3, handletextpad=0.2, columnspacing=1.4)
ax.spines["left"].set_visible(False)
save(fig, "Fig3_budgets")

# ---------- Figure 4: transfer ----------
order = [t for T in tac for t in tac[T]]
pairs = [(D[0], D[1]), (D[1], D[0]), (D[0], D[2]), (D[2], D[0]), (D[1], D[2]), (D[2], D[1])]
short = {D[0]: "IoT 23", D[1]: "IIoT 25", D[2]: "IoMT 24"}
q = trans[(trans.level == TOP) & (trans.model == "ceiling")].set_index(["train_dataset", "test_dataset", "technique"]).retuned_threshold
M = np.array([[q.get((a, b, t), np.nan) for a, b in pairs] for t in order])
fig, ax = plt.subplots(figsize=(W * 0.78, 4.7)); fig.subplots_adjust(left=0.30, right=0.90, bottom=0.03, top=0.90)
cm = mpl.colormaps["Blues"].copy(); cm.set_bad("#F4F4F4")
im = ax.imshow(np.ma.masked_invalid(M), cmap=cm, vmin=0.2, vmax=1.0, aspect="auto")
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        if np.isfinite(M[i, j]):
            ax.text(j, i, "%.2f" % M[i, j], ha="center", va="center", fontsize=7.5, color="white" if M[i, j] > 0.68 else "#1A1A1A",
                    fontweight="bold" if M[i, j] < 0.5 else "normal")
ax.set_xticks(range(6), ["%s\nto %s" % (short[a], short[b]) for a, b in pairs]); ax.xaxis.tick_top()
ax.set_yticks(range(len(order)), order); ax.tick_params(length=0)
for s in ax.spines.values(): s.set_visible(False)
ax.set_xticks(np.arange(-.5, 6), minor=True); ax.set_yticks(np.arange(-.5, len(order)), minor=True)
ax.grid(which="minor", color="white", lw=1.2); ax.tick_params(which="minor", length=0)
cb = fig.colorbar(im, cax=fig.add_axes([0.925, 0.30, 0.018, 0.36])); cb.outline.set_visible(False); cb.ax.tick_params(length=0)
cb.set_ticks([0.2, 0.6, 1.0]); cb.ax.set_title("F1", fontsize=8, loc="left")
save(fig, "Fig4_transfer")

# ---------- Figure 5: history ----------
hist = pd.read_csv(DATA / "history_vs_size.csv")
hist["gain"] = hist["F1 L2"] - hist["F1 L0"]
up = hist[hist.gain > 0.05].sort_values("gain", ascending=False)
cut = hist[(hist.gain <= 0.05) & (hist["size cut from history"] >= 5)].sort_values("size cut from history", ascending=False)
fig, axs = plt.subplots(1, 2, figsize=(W, 4.1), sharey=True)
fig.subplots_adjust(left=0.21, right=0.985, bottom=0.105, top=0.90, wspace=0.10)
ypos, y = [], 0
for g in (up, cut):
    for r in g.to_dict("records"):
        c, m = COL[r["dataset"]], MK[r["dataset"]]
        for ax, p0, p1 in ((axs[0], r["F1 L0"], r["F1 L2"]), (axs[1], r["knee L0"], r["knee L2"])):
            ax.plot([p0, p1], [y, y], color="#C9CED4", lw=1.6, zorder=1, clip_on=False)
            ax.scatter(p0, y, s=26, marker=m, facecolor="white", edgecolor=c, lw=1.1, zorder=3, clip_on=False)
            ax.scatter(p1, y, s=26, marker=m, color=c, zorder=4, clip_on=False)
        ypos.append((y, r["technique"])); y += 1
    y += 0.8
split = len(up) - 0.1
for ax in axs:
    ax.axhline(split, color="#E3E6EA", lw=0.7); ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
axs[0].set_yticks([p for p, _ in ypos], [t for _, t in ypos]); axs[0].set_ylim(y - 1.2, -0.7)
axs[0].set_xlim(-0.03, 1.03); axs[0].set_xlabel("Best test F1")
log_nodes(axs[1]); axs[1].set_xlim(0.8, 7000); axs[1].set_xlabel("Budget (split nodes)")
h = [plt.Line2D([], [], marker=MK[d], color=COL[d], ls="", ms=5, label=NAME[d]) for d in D]
h += [plt.Line2D([], [], marker="o", mfc="white", mec=GREY, ls="", ms=5, label="record only"), plt.Line2D([], [], marker="o", color=GREY, ls="", ms=5, label="with 10 s of history")]
fig.legend(handles=h, loc="upper left", bbox_to_anchor=(0.2, 1.0), ncol=5, handletextpad=0.1, columnspacing=1.0)
save(fig, "Fig5_history")

# ---------- Figure 6: energy ----------
ctyp = pd.read_csv(DATA / "energy_compiled_types.csv").merge(etyp[["dataset", "attack_type", "kind", "comparisons"]], on=["dataset", "attack_type", "kind"])
csch = pd.read_csv(DATA / "energy_compiled_schemes.csv")
fig, axs = plt.subplots(1, 2, figsize=(W, 3.2), gridspec_kw=dict(width_ratios=[1, 1.02]))
fig.subplots_adjust(left=0.085, right=0.985, bottom=0.15, top=0.83, wspace=0.62)
ax = axs[0]
for d in D:
    g, h = etyp[etyp.dataset == d], ctyp[ctyp.dataset == d]
    ax.scatter(g.comparisons, g.net_uj, s=17, marker=MK[d], facecolor=COL[d], edgecolor="white", lw=0.4)
    ax.scatter(h.comparisons, h.net_uj, s=15, marker=MK[d], facecolor="white", edgecolor=COL[d], lw=0.8)
log_nodes(ax); ax.set_yscale("log"); ax.set_xlim(0.7, 2000); ax.set_ylim(0.007, 500)
ax.yaxis.set_major_locator(mpl.ticker.FixedLocator([0.01, 0.1, 1, 10, 100])); ax.yaxis.set_major_formatter(mpl.ticker.FixedFormatter(["0.01", "0.1", "1", "10", "100"])); ax.yaxis.set_minor_formatter(mpl.ticker.NullFormatter())
ax.set_xlabel("Node comparisons per flow (trees × depth)"); ax.set_ylabel("Net energy per flow (µJ)")
ax.text(1, 17, "LightGBM library", color="#1A1A1A"); ax.text(30, 0.045, "compiled to C", color="#1A1A1A")
ax.set_title("(a) One detector, batch mode", pad=6)
ax = axs[1]
lib = esch[esch["mode"] == "single row"].set_index(["dataset", "scheme"]).net_uj
com = csch[csch["mode"] == "compiled, flow by flow"].set_index(["dataset", "scheme"]).net_uj
ref, y, ticks = "one attack detector (knee)", 0.0, []
for sch, lab in (("technique bank (knee)", "Bank per attack,\nbudget size"), ("one multi-class model (knee)", "One multi-class\nmodel"), ("one attack detector (ceiling)", "One detector,\nbest size")):
    ticks.append((y + 1, lab))
    for d in D:
        a, b = lib[d, sch] / lib[d, ref], com[d, sch] / com[d, ref]
        ax.plot([a, b], [y, y], color="#C9CED4", lw=1.6, zorder=1)
        ax.scatter(a, y, s=26, marker=MK[d], color=COL[d], zorder=4)
        ax.scatter(b, y, s=26, marker=MK[d], facecolor="white", edgecolor=COL[d], lw=1.1, zorder=3)
        ax.text(b * (1.25 if b > a else 1 / 1.25), y, ("%.0f" if b >= 9.95 else "%.1f") % b, color="#1A1A1A", va="center", ha="left" if b > a else "right", fontsize=7.5)
        print("%s | %s | library %.2f | compiled %.2f" % (d, sch, a, b)); y += 1
    y += 0.8
ax.set_xscale("log"); ax.set_xlim(0.9, 600); ax.set_ylim(y - 1.1, -0.7); ax.set_yticks([p for p, _ in ticks], [t for _, t in ticks]); ax.tick_params(axis="y", length=0)
ax.xaxis.set_major_locator(mpl.ticker.FixedLocator([1, 10, 100])); ax.xaxis.set_major_formatter(mpl.ticker.FixedFormatter(["1", "10", "100"])); ax.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
ax.axvline(1, color="#C9CED4", lw=0.8, zorder=0); ax.spines["left"].set_visible(False)
ax.set_xlabel("Energy relative to one detector of budget size"); ax.set_title("(b) Deployment schemes, flow by flow", pad=6)
h = [plt.Line2D([], [], marker=MK[d], color=COL[d], ls="", ms=5, label=NAME[d]) for d in D]
h += [plt.Line2D([], [], marker="o", color=GREY, ls="", ms=5, label="LightGBM library"), plt.Line2D([], [], marker="o", mfc="white", mec=GREY, ls="", ms=5, label="compiled to C")]
fig.legend(handles=h, loc="upper left", bbox_to_anchor=(0.07, 1.0), ncol=5, handletextpad=0.1, columnspacing=1.2)
save(fig, "Fig6_energy")
