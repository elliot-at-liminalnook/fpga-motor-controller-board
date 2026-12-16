"""Closed-loop check: do estimation-only pass counts predict task success?

Runs the frozen bench (families 1-5,10) on development devices for:
  ref      the $805.02 reference hinge (lab.reference)
  gm28     cheap() GM2804 + plant spread, reference-quality bridge (control)
  raw      gm28 + E2 cheap sensor, nominal law (no calibration)
  static   gm28 + E2 cheap sensor, per-device linear station calibration
           deployed through the frozen law's load_scale and tare
           (F = alpha + beta s fitted on the 3.2 s station run -> load_scale = beta,
           tare = -alpha/beta). The frozen controller cannot run the memory bank.
Usage: python3 -B -m revc.force.affordable.team.learn.closed ARM START N
"""
import sys
import numpy as np
from .. import common as c
from . import gen, est as E


def static_law(dev, cals):
    cal = cals[dev]
    A = np.column_stack((np.ones_like(cal["sensed"]), cal["sensed"]))
    k = cal["force"] > -1.
    alpha, beta = np.linalg.lstsq(A[k], cal["force"][k], rcond=None)[0]
    return dict(load_scale=float(beta), tare=float(-alpha / beta))


def main(arm, start, n, motor="gm28s"):
    cases = c.devices("development", n, start)
    if arm == "ref":
        make = c.reference
    elif arm == "gm28":
        make = lambda cs: gen.profile(cs, "gm28")
    elif arm == "raw":
        make = lambda cs: gen.profile(cs, motor)
    elif arm == "static":
        cals = E.cal_of(E.load("development", "none", motor=motor))
        make = lambda cs: gen.profile(cs, motor).modify(law=static_law(cs.index, cals))
    else:
        raise ValueError(arm)
    out, rows = c.scorecard(make, cases)
    tag = arm if motor == "gm28s" or arm in ("ref", "gm28") else f"{arm}_{motor}"
    c.save_csv(E.RES / f"closed_{tag}_{start}_{n}.csv", rows)
    print(arm, motor, {k: int(sum(v)) for k, v in out.items()})


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], int(a[1]), int(a[2]), a[3] if len(a) > 3 else "gm28s")
