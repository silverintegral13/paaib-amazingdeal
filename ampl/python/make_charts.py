"""Draws the Question 2 charts from the csv files written by the AMPL run files.
The case has no coordinates, so city positions on the map are worked out from the
case distance matrix (see map_data.py)."""
import csv, json, logging
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from map_data import distances, positions, outline
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "charts"; OUT.mkdir(exist_ok=True)
BLUE, ORANGE, GREY, INK, MUTED, GRID = "#257de0", "#f47230", "#b9b9b9", "#191919", "#666666", "#e4e4e4"
plt.rcParams.update({"font.family": ["Liberation Sans", "Arial", "DejaVu Sans"], "font.size": 10, "text.color": INK,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": "#bbbbbb"})
def read(n):
    with open(BASE / "csv" / n) as f: return list(csv.DictReader(f))

# ---- positions from the distance matrix in AmazingDeal.dat, and the India outline
D = distances()
LL = positions(D)
(BASE / "csv" / "map_positions.json").write_text(json.dumps(LL.round(5).tolist()))
FLAT = np.cos(np.radians(22))            # so that east-west and north-south look right
X = LL * [FLAT, 1]

fig, axes = plt.subplots(1, 2, figsize=(7.4, 4.5))
for ax, q in zip(axes, ("3a", "3b")):
    p = read(f"plan_{q}.csv")
    sd = np.array([r["same_day"] == "1" for r in p]); f = np.array([r["ffc"] == "1" for r in p])
    for part in outline():
        ax.fill(*(np.array(part) * [FLAT, 1]).T, fc="#f6f6f6", ec="#8a8a8a", lw=0.6, zorder=0)
    ax.scatter(*X[~sd].T, s=5, color=GREY, lw=0, label="Next day only")
    ax.scatter(*X[sd].T, s=7, color=BLUE, lw=0, label="Same day")
    ax.scatter(*X[f].T, s=26, marker="D", color=ORANGE, ec="white", lw=0.8, label="FFC", zorder=5)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"Question 3({q[1]}): {f.sum()} FFCs", fontsize=11, weight="bold")
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncols=3, frameon=False)
fig.savefig(OUT / "1_ffc_maps.png", dpi=200, facecolor="white", bbox_inches="tight"); plt.close(fig)

sweep = read("sweep.csv")
def lines(lever, xlabel, file, labels):
    fig, ax = plt.subplots(figsize=(6.6, 3.3))
    for q, c in (("3a", BLUE), ("3b", ORANGE)):
        pts = [(float(r["value"]), int(r["ffc"])) for r in sweep if r["lever"] == lever and r["question"] == q]
        ax.plot(*zip(*pts), color=c, lw=2, marker="o", ms=4.5, mec="white", mew=0.8)
        v, dx, dy, ha = labels[q]
        y = dict(pts)[v]
        ax.annotate("Top cities fixed, 3(a)" if q == "3a" else "Cities chosen by the model, 3(b)", (v, y),
                    xytext=(dx, dy), textcoords="offset points", ha=ha, fontsize=9.5)
    ax.set_ylim(0); ax.set_xlabel(xlabel); ax.set_ylabel("Minimum number of FFCs")
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0)
    fig.savefig(OUT / file, dpi=200, facecolor="white", bbox_inches="tight"); plt.close(fig)
lines("share", "Share of cities in each of the three tiers that need same day delivery (%)", "2_ffc_vs_share.png",
      {"3a": (50.0, -8, 6, "right"), "3b": (60.0, 8, -12, "left")})
lines("range", "Same day range of an FFC (km)", "3_ffc_vs_range.png", {"3a": (125.0, 8, 4, "left"), "3b": (150.0, -50, -40, "left")})
print("charts written to", OUT)
