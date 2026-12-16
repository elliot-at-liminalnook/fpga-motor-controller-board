"""Extra arms for compare.py (scoring code). Same devices, same controller.

  station_step  run-time tare + gain from ONE 1 s step-and-hold against a
                balance-like reference (the procedure the cost model charges)
  swapped       run-time tare + the station gain of a DIFFERENT unit
                (calibration file mix-up), to size a wrong-calibration hazard
Run: revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.calib.compare2 START N
"""
from __future__ import annotations
import sys, time
import numpy as np
from .. import common as c
from . import truth as T, run_id as R, identify as I, station as S

OUT = c.OUT / "calib"


def step_gain(q, seed):
    rng = np.random.default_rng(seed)
    idle = I.tare(S.idle(q, rng=rng))
    st = S.stop_steps(q, levels=(.3,), rng=rng)
    g = I.sensor_steps(st, idle["tare"])
    return g["load_scale"], idle["tare"]


def run(start, n):
    rows = []
    t0 = time.time()
    for a in c.devices("development", n, start):
        q = T.plant(a, T.draw(a))
        other = c.devices("development", 1, a.index + 1000)[0]   # a unit outside the scored set
        q_other = T.plant(other, T.draw(other))
        ls, tare = step_gain(q, 11 + a.index)
        ls_o, _ = step_gain(q_other, 13 + a.index)
        arms = dict(station_step=q.modify(law=dict(load_scale=ls, tare=tare)),
                    swapped=q.modify(law=dict(load_scale=ls_o, tare=tare)))
        for name, prof in arms.items():
            sc, _ = c.scorecard(lambda _a: prof, [a])
            rows.append(dict(device=a.index, scale=1.0, arm=name, station_s=1.2,
                             **{f"f{k}": int(v[0]) for k, v in sc.items()}))
        print(a.index, round(time.time() - t0, 1), flush=True)
    c.save_csv(OUT / "compare" / f"x_s1.0_{start}_{n}.csv", rows)


if __name__ == "__main__":
    run(int(sys.argv[1]), int(sys.argv[2]))
