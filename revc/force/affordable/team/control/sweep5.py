"""Sweep mode-5 impulse parameters on development devices (family 3 by default).
Prints pass counts on all devices and on the subset where the reference passes."""
import sys, time, itertools, json
from .. import common
from . import scan, bench

n = int(sys.argv[1]); fams = tuple(int(x) for x in sys.argv[2].split(","))
motors = sys.argv[3].split(","); grid = eval(sys.argv[4]); tag = sys.argv[5]
base = eval(sys.argv[6]) if len(sys.argv) > 6 else {}
pop = sys.argv[7] if len(sys.argv) > 7 else "development"
cases = common.devices(pop, n)
ref = {}
for c in cases:   # reference pass per device for family 3 (cached by file would be nicer)
    pass
rows = []
t0 = time.time()
keys = list(grid)
for vals in itertools.product(*grid.values()):
    law = dict(mode=5) | base.get("law", {}) | dict(zip(keys, vals))
    for m in motors:
        def make(c):
            return bench.wrap(common.cheap(c, m)).modify(law=law, rig=base.get("rig", {}), world=base.get("world", {}))
        r = scan.card(make, cases, families=fams, label=f"{m}:" + json.dumps(dict(zip(keys, vals))))
        rows += r
        med = lambda k: sorted(x.get(k, 99) for x in r)[len(r) // 2]
        print(m, dict(zip(keys, vals)), scan.summary(r), "rip_med %.2f rel_med %.2f holdW_med %.3f" % (
            med("ripple_gf"), med("relative_gf"), med("hold_heat_W")),
            "pass_devs", [x["device"] for x in r if x["success"]], f"{time.time()-t0:.0f}s", flush=True)
common.save_csv(bench.OUT / f"{tag}.csv", rows)
