"""Debug picture of a board region with coordinates. usage: view.py board out.png x0 y0 x1 y1 [layers]"""
import sys, pcbnew
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
mm = pcbnew.ToMM
b = pcbnew.LoadBoard(sys.argv[1]); out = sys.argv[2]
x0, y0, x1, y1 = map(float, sys.argv[3:7])
layers = sys.argv[7].split(",") if len(sys.argv) > 7 else ["F.Cu", "B.Cu"]
col = {"F.Cu": "red", "B.Cu": "blue", "In1.Cu": "green", "In2.Cu": "orange"}
fig, ax = plt.subplots(figsize=(18, 18 * (y1 - y0) / (x1 - x0) + 0.5))
def inside(x, y): return x0 - 2 <= x <= x1 + 2 and y0 - 2 <= y <= y1 + 2
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        p = t.GetPosition(); x, y = mm(p.x), mm(p.y)
        if inside(x, y):
            ax.add_patch(Circle((x, y), mm(t.GetWidth(pcbnew.F_Cu)) / 2, color="gray", alpha=0.8))
            ax.text(x, y, t.GetNetname().split("/")[-1][:8], fontsize=4, ha="center", va="center")
    else:
        L = b.GetLayerName(t.GetLayer())
        if L not in layers: continue
        s, e = t.GetStart(), t.GetEnd()
        if inside(mm(s.x), mm(s.y)) or inside(mm(e.x), mm(e.y)):
            ax.plot([mm(s.x), mm(e.x)], [mm(s.y), mm(e.y)], color=col[L], lw=mm(t.GetWidth()) * 72 * 18 / (x1 - x0) / 1.0, alpha=0.45, solid_capstyle="round")
for fp in b.GetFootprints():
    L = b.GetLayerName(fp.GetLayer())
    p = fp.GetPosition()
    for pad in fp.Pads():
        bb = pad.GetBoundingBox(); x, y = mm(bb.GetLeft()), mm(bb.GetTop())
        if not inside(x, y): continue
        th = pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
        ax.add_patch(Rectangle((x, y), mm(bb.GetWidth()), mm(bb.GetHeight()), color="black" if th else col.get(L, "k"), alpha=0.35 if L in layers or th else 0.08))
        if L in layers or th:
            ax.text(x + mm(bb.GetWidth()) / 2, y + mm(bb.GetHeight()) / 2, f"{pad.GetNumber()}\n{pad.GetNetname().split('/')[-1][:9]}", fontsize=3.5, ha="center", va="center")
    if inside(mm(p.x), mm(p.y)) and L in layers:
        ax.text(mm(p.x), mm(p.y), fp.GetReference(), fontsize=7, color="darkgreen", ha="center", va="center", weight="bold")
ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); ax.set_aspect("equal")
import numpy as np
ax.set_xticks(np.arange(np.floor(x0), x1 + 0.01, 1)); ax.set_yticks(np.arange(np.floor(y0), y1 + 0.01, 1))
ax.tick_params(labelsize=6); ax.grid(True, lw=0.2)
fig.tight_layout(); fig.savefig(out, dpi=110)
