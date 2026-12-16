"""Check the optional cogging feedforward (law wave/wave_order/wave_phase) on the
GM2804 model: plant cogging scaled by K (rig harmonic), controller map given the
plant's own harmonic/detent/cog_phase (an oracle stand-in for a station map),
or scaled/phase-shifted maps to show sensitivity. Family 3 (and others if asked)."""
import sys, time
from .. import common
from . import scan, bench
n, start = int(sys.argv[1]), int(sys.argv[2]); fams = tuple(int(x) for x in sys.argv[3].split(","))
K = float(sys.argv[4]); tag = sys.argv[5]
cases = common.devices("development", n, start)
t0 = time.time(); rows = []
for name, scale, dphi in (("off", 0., 0.), ("map", 1., 0.), ("map_x0.8", .8, 0.), ("map_phase+0.3rad", 1., .3)):
    def make(c):
        q = bench.wrap(common.cheap(c, "gm28"))
        h = q.rig["harmonic"] * K
        law = dict(wave=h * scale, wave_order=q.rig["detent"], wave_phase=q.rig["cog_phase"] + dphi) if scale else {}
        return q.modify(rig=dict(harmonic=h), law=law)
    r = scan.card(make, cases, families=fams, label=f"K{K}:{name}")
    rows += r
    print(K, name, scan.summary(r), f"{time.time()-t0:.0f}s", flush=True)
common.save_csv(bench.OUT / f"{tag}.csv", rows)
