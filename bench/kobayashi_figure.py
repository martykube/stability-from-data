"""Figure for reproductions/kobayashi-2021.md: error in the real eigenvalue at C+ and C- (the hardest to recover),
by route, without noise and with 1 % noise. Reads results/kobayashi-lorenz.json and results/kobayashi-controls.txt.
Usage: kobayashi_figure.py  ->  reproductions/kobayashi-2021-errors.png"""
import os, re, json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", "results")
rows = json.load(open(os.path.join(R, "kobayashi-lorenz.json")))
# smoothed-data cubic (1 % noise only): best window per noise draw, worst of the 3 eigenvalue errors at C+ and C-
best = {}
for line in open(os.path.join(R, "kobayashi-controls.txt")):
    m = re.match(r"(\d+) cubic smoothed w (\d+) \|.*C\+ loc \S+ max (\S+) \| C- loc \S+ max (\S+)", line)
    if m: s = m.group(1); best[s] = min(best.get(s, 9), max(float(m.group(3)), float(m.group(4))))
ROUTES = [("model-cubic", "Reservoir model, then cubic fit\n(the paper's route)"), ("data-cubic", "Cubic fit directly on the data"),
          ("smoothed", "Cubic fit on smoothed data\n(best window)"), ("data-LQN", "Local quadratic fit on the data")]
fig, axs = plt.subplots(1, 2, figsize=(10, 3.9), sharey=True)
for ax, noise, title in zip(axs, (0.0, 0.01), ("No noise", "1 % measurement noise")):
    for y, (route, _) in enumerate(ROUTES):
        if route == "smoothed":
            if noise: ax.scatter([100 * v for v in best.values()], [y] * len(best), s=36, color="#1a5fb4", zorder=3)
            else: ax.text(3e-3, y, "not needed", va="center", fontsize=8, color="0.45")
            continue
        for r in rows:
            if r["route"] != route or r["noise"] != noise or r["fp"] not in ("C+", "C-"): continue
            e = 100 * r["err"][0]; failed = "model_std" in r and max(abs(v - 1) for v in r["model_std"]) > 0.5
            missed = route == "data-LQN" and r["fp"] == "C-" and r["loc"] > 1
            if missed: continue
            ax.scatter([e], [y], s=36, zorder=3, facecolor="none" if failed else "#1a5fb4", edgecolor="#c01c28" if failed else "#1a5fb4")
        if route == "data-LQN" and noise: ax.text(48, y - 0.3, "C- missed", fontsize=8, color="0.45", ha="center")
    ax.set_xscale("log"); ax.set_xlim(1e-3, 300); ax.set_title(title, fontsize=11); ax.set_xlabel("error in the real eigenvalue at C+, C- (%)")
    ax.grid(axis="x", color="0.9"); ax.tick_params(labelsize=9)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
axs[0].set_yticks(range(len(ROUTES))); axs[0].set_yticklabels([l for _, l in ROUTES], fontsize=9); axs[0].invert_yaxis()
axs[0].scatter([], [], s=36, facecolor="none", edgecolor="#c01c28", label="free run left the attractor"); fig.legend(fontsize=8, frameon=False, loc="lower center", ncol=1, bbox_to_anchor=(0.5, -0.01))
fig.tight_layout(rect=(0, 0.05, 1, 1)); out = os.path.join(H, "..", "reproductions", "kobayashi-2021-errors.png"); fig.savefig(out, dpi=150); print("wrote", os.path.normpath(out))
