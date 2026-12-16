"""One-at-a-time sensitivity: which device constants must be calibrated?

For each manufacturing parameter, shift the TRUE plant by about two standard
deviations of the assumed spread and run the cheap gm28 mode-4 finger with
(a) nameplate controller constants and (b) oracle constants for that one
parameter. A parameter whose mismatch costs successes, and whose oracle
recovers them, is worth calibrating. Development population only.

Run: revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.calib.sensitivity [n]
"""
from __future__ import annotations
import json, sys, time
import numpy as np
from .. import common as c
from . import truth as T

OUT = c.OUT / "calib"


def level(q, k, sign):
    kind, s = T.SPREAD[k]
    base = q.device.world | q.world
    v0 = {"beta": 1., "bias": 0., "nonlin": 0.}.get(k, float(base.get(k, 0.)))
    if kind == "mul_n":
        return v0 * (1 + 2 * sign * s)
    if kind == "mul_ln":
        return v0 * float(np.exp(2 * sign * s))
    if kind == "add":
        return v0 + 2 * sign * s
    return v0 + s[1] if sign > 0 else v0


def main(n=8, params=None):
    """params: list of SPREAD keys, or ['none'] for the baseline alone.

    Split into light (<60 s) pieces so it can run through team/run while the
    heavy queue is congested; each piece writes its own CSV.
    """
    cases = c.devices("development", n)
    rows = []
    t0 = time.time()
    params = params or ["none"] + list(T.SPREAD)
    if "none" in params:
        base, _ = c.scorecard(lambda a: T.nominal(a), cases)
        r = dict(param="none", sign=0, law="nameplate", **{f"f{k}": int(sum(v)) for k, v in base.items()})
        r["total"] = sum(r[f"f{f}"] for f in c.FAMILIES)
        rows.append(r)
        print(r, round(time.time() - t0, 1), flush=True)
    for k in [p for p in params if p != "none"]:
        for sign in ((+1,) if k == "gap" else (-1, +1)):
            def mk(a, oracle):
                q0 = T.nominal(a)
                tr = {k: level(q0, k, sign)}
                q = T.plant(a, tr)
                if oracle:
                    q = q.modify(law=T.oracle_constants(q0, tr))
                return q
            for oracle in (False, True):
                sc, _ = c.scorecard(lambda a: mk(a, oracle), cases)
                r = dict(param=k, sign=sign, law="oracle" if oracle else "nameplate",
                         **{f"f{f}": int(sum(v)) for f, v in sc.items()})
                r["total"] = sum(r[f"f{f}"] for f in c.FAMILIES)
                rows.append(r)
                print(r, round(time.time() - t0, 1), flush=True)
    c.save_csv(OUT / "sens" / f"n{n}_{'_'.join(params)}.csv", rows)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8, sys.argv[2:] or None)
