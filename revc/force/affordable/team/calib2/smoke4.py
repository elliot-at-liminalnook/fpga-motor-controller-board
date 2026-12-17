"""Does the station self-test ripple predict the One-gram outcome? (train, ref successes)"""
import csv, glob, sys
from ... import jobs as J
from . import recipes as R
rows = []
for f in glob.glob("revc/out/affordable/team/calib2/rows_abl_train*_f3.csv"):
    rows += list(csv.DictReader(open(f)))
res = {(r["arm"], r["device"]): r["success"] for r in rows}
devs = sorted({int(r["device"]) for r in rows if r["arm"] == "reference" and r["success"] == "1"})
a, b = int(sys.argv[1]), int(sys.argv[2])
for d in devs[a:b]:
    case = J.sample(J.POP["train"], d)
    arms, _ = R.build(case, list(R.SETTINGS))
    out = []
    for k in R.SETTINGS:
        t = R.selftest(arms[k])
        out.append(f"{k}:{res.get((k, str(d)), '?')} rip={t['ripple_gf']:.2f} err={t['mean_err_N']*1e3:+.1f}mN")
    print(d, " | ".join(out), flush=True)
