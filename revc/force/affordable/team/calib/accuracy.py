"""Identification accuracy versus powered station time (scoring code: uses truth).

For each development device draw hidden variation, run the station on the
true plant at several ramp durations, and compare identified constants with
the effective truth:
  load_scale -> 1/beta, tare -> bias (bridge zero, N)
  newton_A   -> kt/mpr/adc_gain*cos(commutation)  (per commanded ampere,
                with the nameplate commutation offset used during the test)
  coulomb    -> dry, traction -> per_load, drag -> viscous, guide -> 50
Run: revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.calib.accuracy start n
"""
from __future__ import annotations
import sys, time
import numpy as np
from .. import common as c
from . import truth as T, run_id as R

OUT = c.OUT / "calib"
RAMPS = (.1, .25, .5, 1., 2.)


def effective(q0, tr):
    w = q0.device.world | q0.world
    return dict(load_scale=1. / tr["beta"], tare=tr["bias"],
                newton_A=tr["kt"] / q0.law["mpr"] / tr["adc_gain"] * np.cos(tr["commutation"]),
                coulomb=tr["dry"], traction=tr["per_load"], drag=tr["viscous"],
                guide=w.get("guide_k", 50.))


def main(start=0, n=4):
    rows = []
    t0 = time.time()
    for a in c.devices("development", n, start):
        q0 = T.nominal(a)
        tr = T.draw(a)
        q = T.plant(a, tr)
        eff = effective(q0, tr)
        for rs in RAMPS:
            for rep in range(2):
                d, secs = R.calibrate(q, ramp_s=rs, seed=1000 * a.index + rep)
                got = dict(load_scale=d["sensor"]["load_scale"], tare=d["sensor"]["tare"],
                           idle_tare=d["idle"]["tare"], newton_A=d["motor"]["newton_A"],
                           coulomb=d["motor"]["coulomb"], traction=d["motor"]["traction"],
                           drag=d["free"]["drag"], guide=d["free"]["guide"], mass=d["free"]["mass"])
                r = dict(device=a.index, ramp_s=rs, rep=rep, station_s=round(secs, 3))
                for k, v in got.items():
                    tv = eff["tare"] if k == "idle_tare" else eff.get(k)
                    r[k] = v
                    if tv is not None:
                        r[k + "_true"] = tv
                        r[k + "_err"] = v - tv
                rows.append(r)
        print(a.index, round(time.time() - t0, 1), flush=True)
    c.save_csv(OUT / "accuracy" / f"acc_{start}_{n}.csv", rows)


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
