"""Retention of the relaxation-predictor arms (closed.py gm28*) against the
reference, development and tune, nominal and friction wear x1.35 (w135).
One-gram is also reported as 'kept of reference successes' on the same devices.
Usage: python3 -B -m revc.force.affordable.team.learn.relax_ret"""
import csv, json
import numpy as np
from .. import common as c
from . import est as E


def index(tag):
    """device index -> position (tune devices are not numbered 0..23)."""
    devs = []
    for st in (0, 12):
        for r in csv.DictReader(open(E.RES / f"closed_{tag}_{st}_12.csv")):
            if int(r["device"]) not in devs:
                devs.append(int(r["device"]))
    return devs


def load2(tag):
    devs = index(tag)
    d = {k: [0] * len(devs) for k in c.FAMILIES}
    for st in (0, 12):
        for r in csv.DictReader(open(E.RES / f"closed_{tag}_{st}_12.csv")):
            d[int(r["family"])][devs.index(int(r["device"]))] = int(r["success"])
    return devs, d


out = {}
for pop, sfx in (("development", ""), ("tune", "_tune")):
    rdev, ref = load2("ref" + sfx)
    for arm in ("gm28", "gm28relax", "gm28creep", "gm28shift_w135", "gm28relax_w135", "gm28creep_w135",
                "cand", "candrelax", "candcreep", "cand_wear1.2", "candrelax_wear1.2", "candcreep_wear1.2",
                "cand_wear1.35", "candrelax_wear1.35", "candcreep_wear1.35",
                "cand_hinge0.004", "candrelax_hinge0.004", "candcreep_hinge0.004",
                "cand_lat5ms", "candrelax_lat5ms", "candcreep_lat5ms"):
        if pop == "tune" and "_" in arm:
            continue
        base, _, sh = arm.partition("_")
        try:
            devs, alt = load2(base + sfx + ("_" + sh if sh else ""))
        except FileNotFoundError:
            continue
        assert devs == rdev, (arm, pop)
        fam, mean = c.retention(ref, alt)
        lo, hi = c.bootstrap(ref, alt)
        kept = sum(a and r for a, r in zip(alt[3], ref[3]))
        out[f"{pop}:{arm}"] = dict(mean=mean, ci95=[lo, hi], one_gram=f"{sum(alt[3])}/24 alt, kept {kept} of {sum(ref[3])} ref",
                                   squeeze=f"{sum(alt[5])}/24")
        print(pop, arm, json.dumps(out[f"{pop}:{arm}"]))
(E.RES / "relax_retention.json").write_text(json.dumps(out, indent=1))
