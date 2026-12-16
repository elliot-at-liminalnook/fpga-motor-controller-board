"""Quick mode-5 (impulse hold) screen on brushed drives, families chosen on the command line."""
import sys, time
from .. import common
from . import scan, bench

n = int(sys.argv[1]) if len(sys.argv) > 1 else 8
fams = tuple(int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "3").split(","))
motors = (sys.argv[3] if len(sys.argv) > 3 else "micro,hpcb").split(",")
extra = eval(sys.argv[4]) if len(sys.argv) > 4 else {}
tag = sys.argv[5] if len(sys.argv) > 5 else "try5"
cases = common.devices("development", n)
rows = []
t0 = time.time()
for m in motors:
    def make(c):
        return bench.wrap(common.cheap(c, m)).modify(law=dict(mode=5) | extra.get("law", {}),
                                                    rig=extra.get("rig", {}), world=extra.get("world", {}))
    r = scan.card(make, cases, families=fams, label=f"{m}:mode5")
    rows += r
    print(m, scan.summary(r), f"{time.time()-t0:.0f}s", flush=True)
    for x in r:
        if x["family"] == 3:
            print("  dev", x["device"], "ok", int(x["success"]), "rel %.3f rip %.3f abs %.4f trav %.2f holdW %.3f holdrot %.2f" % (
                x.get("relative_gf", -1), x.get("ripple_gf", -1), x.get("absolute_N", -1), x.get("travel_mm", -1),
                x.get("hold_heat_W", -1), x.get("hold_rotor_rad_s", -1)), x.get("error", ""))
common.save_csv(bench.OUT / f"{tag}.csv", rows)
