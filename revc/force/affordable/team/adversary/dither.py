"""Attack the dither result (FIT0483 'micro', 115 mA at 239 Hz, family 3 only).

Original claim (docs/rev-c/force/affordable/HOLD.md): 4 of 5 development
devices (indices 2,3,4,5,7, chosen because they fit the travel budget) pass
the one-gram adjustments with phase i*0.53.

Run: python3 -B -m revc.force.affordable.team.adversary.dither <variant> [pop] [n]
"""
from __future__ import annotations
import json, sys
import numpy as np
from .. import common as c
from ... import prototype as p, jobs as J, lab
from .attack import multipliers, MOTOR, OUT


def base(case, phase):
    q = p.configuration(case, "micro")
    q = q.modify(law=p.shaped(q))
    return q.modify(law=dict(dither=.115, dither_hz=239., dither_rad=phase))


def variant(case, name, k):
    q = base(case, k * .53)
    if name == "original":
        return q
    if name == "phase0":
        return base(case, 0.)
    if name == "phase_pi":
        return base(case, np.pi)
    if name == "hot":
        return q.modify(world=dict(r=q.world["r"] * 1.30, kt=q.world["kt"] * .93))
    if name == "spread":
        m = multipliers(case)
        w = {key: q.world[key] * m[key] for key in MOTOR}
        w["sliding"] = min(w["sliding"], 1.)
        return q.modify(world=w)
    if name == "dry1.2":
        return q.modify(world=dict(dry=q.world["dry"] * 1.2))
    if name == "dry0.8":
        return q.modify(world=dict(dry=q.world["dry"] * .8))
    raise KeyError(name)


def run(name, pop="development", n=None):
    if pop == "development" and n is None:
        devs = [J.sample(J.POP[pop], i) for i in (2, 3, 4, 5, 7)]
    else:
        devs = c.devices(pop, int(n or 16))
    rows = []
    for k, d in enumerate(devs):
        r = J.adjustments({s: lab.engine(variant(d, name, d.index if pop == "development" else k), 3, s)
                           for s in (0, 1, -1)})
        row = dict(device=(d.index if pop != "transfer" else "T%02d" % k), success=r["success"],
                   relative_gf=round(r["relative_gf"], 3), ripple_gf=round(r["ripple_gf"], 3),
                   absolute_N=round(r["absolute_N"], 4), valid=r["valid"])
        if pop == "transfer":
            ref = J.adjustments({s: lab.engine(c.reference(d), 3, s) for s in (0, 1, -1)})
            row["ref_success"] = ref["success"]
        rows.append(row)
    c.save_csv(OUT / f"dither_{name}_{pop}.csv", rows)
    s = dict(exp="dither:" + name, pop=pop, n=len(devs), passes=sum(r["success"] for r in rows),
             valid=sum(r["valid"] for r in rows),
             median_rel_gf=float(np.median([r["relative_gf"] for r in rows])),
             median_ripple_gf=float(np.median([r["ripple_gf"] for r in rows])))
    if pop == "transfer":
        s["ref_passes"] = sum(r["ref_success"] for r in rows)
        s["both"] = sum(r["ref_success"] and r["success"] for r in rows)
    with open(OUT / "summary.jsonl", "a") as f:
        f.write(json.dumps(s) + "\n")
    print(json.dumps(s))


if __name__ == "__main__":
    run(sys.argv[1], *(sys.argv[2:3]), *(sys.argv[3:4]))
