"""Diagnosis: print each train unit's drawn spread (relative to nominal) beside its One-gram outcome."""
import csv, sys
from ... import jobs as J
from ..spread import arms as A
tags = sys.argv[1].split(",")
rows = []
for t in tags:
    rows += list(csv.DictReader(open(f"revc/out/affordable/team/calib2/rows_{t}.csv")))
ref = {r["device"]: r["success"] for r in rows if r["arm"] == "reference"}
e = {r["device"]: (r["success"], r["ripple_gf"][:5]) for r in rows if r["arm"] == "e"}
keys = None
for d in sorted(ref, key=int):
    if ref[d] != "1":
        continue
    case = J.sample(J.POP[sys.argv[2]], int(d))
    q0 = A.nominal(case); w, rg = A.draw(case, q0)
    base = q0.device.world | q0.world
    rel = {k: (v / base[k] if k in base and base[k] else v) for k, v in w.items()}
    rel.update({k: v for k, v in rg.items()})
    keys = keys or list(rel)
    print(f"{d:>4} e={e[d][0]} rip={e[d][1]:>6} " + " ".join(f"{k}={rel[k]:.3g}" for k in keys))
