"""Does per-device calibration beat population-average constants? (scoring code)

Same mode-4 controller, same hidden-variation devices, different stored
constants:
  nameplate      ships with datasheet values, no tare
  runtime_tare   own bridge zeroed while idle before each task (no station)
  pop_mean       runtime tare + mean station gain of the TRAIN population
                 (equal information: a population study, no per-unit visit)
  station_gain   runtime tare + this unit's station gain (0.5 s ramp)
  station_full   station_gain + identified newton_A, Coulomb, load friction,
                 viscous drag and guide spring
  oracle         true constants for every mapped field (upper bound)
  reference      the $805.02 reference hinge on the same case
Development population only. Truth is used ONLY to build the plant and the
oracle arm.

Run: revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.calib.compare popmean
     revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.calib.compare run START N [scale]
"""
from __future__ import annotations
import json, sys, time
import numpy as np
from .. import common as c
from . import truth as T, run_id as R, identify as I, station as S

OUT = c.OUT / "calib"
RAMP = .5
ARMS = ("nameplate", "runtime_tare", "pop_mean", "station_gain", "station_full", "oracle", "reference")


def popmean(n=16):
    v = []
    for a in c.devices("train", n):
        q = T.plant(a, T.draw(a))
        d, _ = R.calibrate(q, ramp_s=RAMP, seed=a.index, motor=False)
        v.append(d["sensor"]["load_scale"])
    res = dict(load_scale=float(np.mean(v)), sd=float(np.std(v)), n=n, pop="train")
    (OUT / "popmean.json").write_text(json.dumps(res, indent=1))
    print(res)


def laws(a, tr, scale_pop):
    q0 = T.nominal(a)
    q = T.plant(a, tr)
    d, secs = R.calibrate(q, ramp_s=RAMP, seed=7000 + a.index)
    tare = R.law_from(d, {"tare"})
    out = dict(nameplate=q, runtime_tare=q.modify(law=tare),
               pop_mean=q.modify(law=tare | {"load_scale": scale_pop}),
               station_gain=q.modify(law=R.law_from(d, {"gain"}) | tare),
               station_full=q.modify(law=R.law_from(d, {"gain", "motor", "free"}) | tare),
               oracle=q.modify(law=T.oracle_constants(q0, tr)),
               reference=c.reference(a))
    return out, d, secs


def run(start, n, scale=1.0):
    pm = json.loads((OUT / "popmean.json").read_text())["load_scale"]
    rows = []
    t0 = time.time()
    for a in c.devices("development", n, start):
        tr = T.draw(a, scale=scale)
        arms, d, secs = laws(a, tr, pm)
        for name in ARMS:
            sc, _ = c.scorecard(lambda _a: arms[name], [a])
            r = dict(device=a.index, scale=scale, arm=name, station_s=round(secs, 3),
                     **{f"f{k}": int(v[0]) for k, v in sc.items()})
            rows.append(r)
        print(a.index, {r["arm"]: sum(r[f"f{k}"] for k in c.FAMILIES) for r in rows[-len(ARMS):]},
              round(time.time() - t0, 1), flush=True)
    c.save_csv(OUT / "compare" / f"s{scale}_{start}_{n}.csv", rows)


if __name__ == "__main__":
    if sys.argv[1] == "popmean":
        popmean()
    else:
        run(int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]) if len(sys.argv) > 4 else 1.0)
