"""Draw every passing leg joint: what bought drives reach and what a perfect stage reaches. Writes fronts.svg."""
import sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
matplotlib.rcParams['svg.hashsalt'] = 'gearing'
import matplotlib.pyplot as plt
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import front as f
from catalog import DRIVES, IDEAL, UNITS

INK, SOFT = '#191919', '#666666'
fig, axs = plt.subplots(1, 2, figsize=(10, 5.2), sharey=True, sharex=True)
for ax, (name, c) in zip(axs, (('Printed values', f.NOMINAL), ('Weak motor, sticky gear', f.STRESS))):
    pts = lambda drives: {(r['inertia'], r['winding_W']) for r in f.options('leg', drives, c) if not r['fault']}
    ax.scatter(*zip(*sorted(pts([IDEAL]))), s=62, facecolors='none', edgecolors='#f47230', linewidths=1.5, label='perfect custom stage')
    small, every = pts([d for d in DRIVES if d['name'] != 'VESC 75/300']), pts(DRIVES)
    ax.scatter(*zip(*sorted(small)), s=20, color='#257de0', label='small bought drive')
    ax.scatter(*zip(*sorted(every-small)), s=26, color='#8a63d2', marker='s', label='needs the large bought VESC 75/300')
    print(name, 'perfect', len(pts([IDEAL])), 'small', len(small), 'all', len(every))
    if c is f.NOMINAL:
        u = next(u for u in UNITS if u['name'] == 'RobStride 04')
        r = f.unit('leg', u, 12)
        ax.plot([u['j'], u['j']*5.95], [r['winding_W']]*2, color='#00b894', lw=2, marker='D', ms=8, label='RobStride 04: printed inertia to 5.95 x printed')
    ax.set_title(name, loc='left', color=INK, fontsize=11)
    ax.set_xscale('log'); ax.set_xlim(.008, .4); ax.set_ylim(0, 45)
    ax.set_xticks([.01, .02, .05, .1, .2], ['0.01', '0.02', '0.05', '0.1', '0.2']); ax.minorticks_off()
    ax.set_xlabel('Rotor inertia felt at the joint, kg m² (lower is better)', color=SOFT)
    ax.grid(color='#e6e6e6', lw=.7); ax.set_axisbelow(True); ax.tick_params(colors=SOFT, length=0)
    [s.set_visible(False) for s in ax.spines.values()]
axs[0].set_ylabel('Winding heat while standing, W (lower is better)', color=SOFT)
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, loc='upper left', bbox_to_anchor=(.06, .91), ncol=2, frameon=False, labelcolor=SOFT, fontsize=9)
fig.suptitle('Bought drives reach the leg joints a perfect stage reaches. The biggest motors need a big drive', x=.065, ha='left', color=INK, fontsize=13)
fig.tight_layout(rect=(0, 0, 1, .85))
fig.savefig(HERE/'fronts.svg', metadata={'Date': None})
if len(sys.argv) > 1:
    fig.savefig(sys.argv[1], dpi=110)
