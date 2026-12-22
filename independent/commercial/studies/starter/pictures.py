"""Charts for the starter exercises, drawn with matplotlib. SPDX-License-Identifier: MIT"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
BLUE, ORANGE, AQUA, INK, SOFT, GRID = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e4e4e4"      # blue: as built. orange: with your change


def sheet(title, rows=1, across=1, high=3.4, **k):
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": SOFT, "axes.labelcolor": INK, "text.color": INK, "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": .8, "axes.axisbelow": True, "legend.frameon": False, "lines.linewidth": 2})
    f, a = plt.subplots(rows, across, figsize=(8, high * rows), squeeze=False, layout="constrained", **k); f.suptitle(title, x=.01, ha="left", fontsize=12, fontweight="bold"); return f, a.ravel()


def label(ax, x, y, says=None, keys=True):
    ax.set_xlabel(x); ax.set_ylabel(y)
    if says: ax.set_title(says, loc="left", fontsize=10, color=SOFT)
    if keys: ax.legend(loc="best")


def note(ax, x, y, text, dx=8, dy=8, **k): ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points", color=INK, fontsize=9, **k)


def save(f, path): path.parent.mkdir(parents=True, exist_ok=True); f.savefig(path, dpi=110, facecolor="white"); plt.close(f)
