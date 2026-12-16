"""Paired comparison of creep_ki=0 vs chosen value on result csvs: per-family
retention, gains/losses on reference successes, sign test, and a whole-device
bootstrap of the six-family mean retention (common.retention/bootstrap)."""
import sys, csv, math
from collections import defaultdict
import numpy as np
from .. import common
from . import bench, ret

files = sys.argv[1].split(","); kb = float(sys.argv[2]); fams = common.FAMILIES
refd = ret.refset()
res = defaultdict(dict)
for f in files:
    for r in csv.DictReader(open(bench.OUT / f)):
        res[float(r["creep_ki"])][int(r["device"]), int(r["family"])] = int(float(r["success"]))
devs = sorted({d for d, _ in res[0.0]})
R = {k: [refd[d, k] for d in devs] for k in fams}
for ki in (0.0, kb):
    A = {k: [res[ki][d, k] for d in devs] for k in fams}
    fam, mean = common.retention(R, A)
    lo, hi = common.bootstrap(R, A)
    print(f"creep {ki}: mean retention {mean:.3f} [{lo:.3f},{hi:.3f}]",
          {k: f"{v['retained']:.3f} ({v['alt_successes']} abs, ref {v['ref_successes']})" for k, v in fam.items()})
g = [d for d in devs if refd[d, 3] and res[kb][d, 3] and not res[0.0][d, 3]]
l = [d for d in devs if refd[d, 3] and res[0.0][d, 3] and not res[kb][d, 3]]
n = len(g) + len(l)
p = min(1., 2 * sum(math.comb(n, k) for k in range(0, min(len(g), len(l)) + 1)) / 2 ** n) if n else 1.
print("one-gram gains", g, "losses", l, "sign test two-sided p=%.4f" % p)
