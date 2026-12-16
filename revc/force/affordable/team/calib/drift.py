"""What drifts after calibration? Stale-tare and gain-tempco screen (scoring code).

The unit is calibrated (station gain + idle tare) at temperature 0; the task
then runs dT degrees C warmer. Bench rig fields:
  temp0  zero shift, N per degC      (raw += temp0*T)
  temp1  span term, N per degC at full scale (raw += temp1*T*F/range)
Cases:
  zero_tal220   temp0 = 0.20 % FS/10 C of a 7.649 N bridge = 1.53 mN/C
                (TAL220F datasheet 'Temp Effect on Zero'), worst-case sign
  gain_hall     span -0.12 %/C (NdFeB remanence figure quoted by adversary
                16:44; a magnet-and-Hall sensor), no temperature compensation
Run: revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.calib.drift zero_tal220|gain_hall [n]
"""
from __future__ import annotations
import sys, time
import numpy as np
from .. import common as c
from ... import lab, jobs as J
from .... import finger
from . import truth as T, run_id as R

OUT = c.OUT / "calib"
RANGE = 7.649
CASES = {"zero_tal220": dict(field="temp0", per_C=.002 * RANGE / 10, dT=(.5, 1., 2., 5.)),
         "gain_hall": dict(field="temp1", per_C=-.0012 * RANGE, dT=(2., 5., 10., 20.))}
TCOL = list(finger.INPUT).index("temperature")


def family(q, k, dT):
    def eng(change=0):
        u = q.device.inputs(k, change).copy()
        u[:, TCOL] = dT
        return lab.run(q, u)
    if k == 3:
        return J.adjustments({s: eng(s) for s in (0, 1, -1)})
    return J.grade(k, eng(), q.device.gap)


def main(case, n=8):
    cfg = CASES[case]
    rows = []
    t0 = time.time()
    for a in c.devices("development", n):
        q = T.plant(a, T.draw(a))
        d, _ = R.calibrate(q, ramp_s=.5, seed=a.index, motor=False)
        q = q.modify(law=R.law_from(d, {"gain"}) | R.law_from(d, {"tare"}))
        for dT in (0.,) + cfg["dT"]:
            qq = q.modify(rig={cfg["field"]: cfg["per_C"]})
            r = dict(case=case, device=a.index, dT=dT)
            for k in c.FAMILIES:
                r[f"f{k}"] = int(family(qq, k, dT)["success"])
            rows.append(r)
        print(a.index, round(time.time() - t0, 1), flush=True)
    c.save_csv(OUT / f"drift_{case}_n{n}.csv", rows)
    for dT in (0.,) + cfg["dT"]:
        s = [r for r in rows if r["dT"] == dT]
        print(case, dT, {k: sum(r[f"f{k}"] for r in s) for k in c.FAMILIES})


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 8)
