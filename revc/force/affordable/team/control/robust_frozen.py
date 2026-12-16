"""Frozen-bench counterpart of robust.py: mode 4 with/without the previous dither,
one plant/sensor change at a time, family 3 (or chosen families)."""
import sys, time
from .. import common
from . import scan, robust
from .... import finger as f

scan.frozen()
n, start = int(sys.argv[1]), int(sys.argv[2])
motors = sys.argv[3].split(","); fams = tuple(int(x) for x in sys.argv[4].split(",")); tag = sys.argv[5]
names = sys.argv[6].split(",") if len(sys.argv) > 6 else list(robust.VARIANTS)
cases = common.devices("development", n, start)
rows = []; t0 = time.time()
for name in names:
    var = robust.VARIANTS[name]
    for m in motors:
        for d in (False, True):
            def make(c):
                q = common.cheap(c, m, dither=d)
                w = dict(var.get("world", {}))
                for k, s in var.get("world_scale", {}).items():
                    base = q.world.get(k, c.world.get(k)); base = f.WORLD[k] if base is None else base
                    w[k] = base * s
                return q.modify(world=w, rig=var.get("rig", {}))
            r = scan.card(make, cases, families=fams, label=f"{name}:{m}:dither{int(d)}")
            for x in r: x.update(variant=name, motor=m, dither=int(d))
            rows += r
            print(name, m, d, scan.summary(r), "pass", [x["device"] for x in r if x["success"]], f"{time.time()-t0:.0f}s", flush=True)
common.save_csv(scan.bench.OUT / f"{tag}.csv", rows)
