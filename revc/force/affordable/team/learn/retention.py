"""Protocol retention of the closed-loop arms against the reference (closed_*.csv).
Usage: python3 -B -m revc.force.affordable.team.learn.retention"""
import csv, json
import numpy as np
from .. import common as c
from . import est as E


def load(arm):
    rows = []
    for st in (0, 12):
        rows += list(csv.DictReader(open(E.RES / f"closed_{arm}_{st}_12.csv")))
    d = {k: [0] * 24 for k in c.FAMILIES}
    for r in rows:
        d[int(r["family"])][int(r["device"])] = int(r["success"])
    return d


ref = load("ref")
out = {}
for arm in ("gm28", "raw", "static", "bank", "banknn", "banknnrel", "banknnon"):
    alt = load(arm)
    fam, mean = c.retention(ref, alt)
    lo, hi = c.bootstrap(ref, alt)
    out[arm] = dict(mean=mean, ci95=[lo, hi], **{str(k): f"{v['alt_successes']}/{v['cases']} kept {v['retained']:.2f} of {v['ref_successes']}"
                                              + ("" if v["supported"] else " (unresolved)") for k, v in fam.items()})
    print(arm, json.dumps(out[arm]))
# Paired difference of retention, learned (on-policy) minus bank, resampling devices.
A, Bk = load("banknnon"), load("bank")
rng = np.random.default_rng(2)
diff = []
for _ in range(2000):
    ix = rng.integers(0, 24, 24)
    sub = lambda d: {k: np.asarray(v)[ix] for k, v in d.items()}
    diff.append(c.retention(sub(ref), sub(A))[1] - c.retention(sub(ref), sub(Bk))[1])
out["onpolicy_minus_bank"] = dict(point=out["banknnon"]["mean"] - out["bank"]["mean"],
                                  ci95=[float(x) for x in np.nanpercentile(diff, [2.5, 97.5])])
print(out["onpolicy_minus_bank"])
tune = {}
for st in ("ref", "bank", "banknn", "banknnrel", "banknnon"):
    r = list(csv.DictReader(open(E.RES / f"closed_{st}_tune_0_8.csv")))
    tune[st] = {k: sum(int(x["success"]) for x in r if int(x["family"]) == k) for k in c.FAMILIES}
out["tune_counts_8_devices"] = tune
print(tune)
(E.RES / "closed_retention.json").write_text(json.dumps(out, indent=1))
