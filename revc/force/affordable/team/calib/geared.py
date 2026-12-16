"""Does per-unit FRICTION identification matter for a geared drive? (scoring code)

hpcb gearmotor model, cheap() mode 4 (optionally with the previous dither).
Hidden per-unit Coulomb and load friction (x e^(0.4 z) each, as truth.py),
sensor gain/zero perfect (isolates friction). Arms:
  nameplate   controller friction constants from the datasheet model
  breakaway   Coulomb from the own-sensor breakaway test (identify.breakaway),
              load friction left at nameplate (not observable in free air)
  oracle      true Coulomb and load friction
Development devices. Run:
  revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.calib.geared START N [dither]
"""
from __future__ import annotations
import sys, time
import numpy as np
from .. import common as c
from . import truth as T, station as S, identify as I

OUT = c.OUT / "calib"


def run(start, n, dither=False, motor="hpcb", wear=1.0):
    rows = []
    t0 = time.time()
    for a in c.devices("development", n, start):
        q0 = c.cheap(a, motor, dither=dither)
        g = T._rng(a)
        z1, z2 = g.standard_normal(2)
        dry = q0.world["dry"] * float(np.exp(.4 * z1)) * wear
        pl = q0.world["per_load"] * float(np.exp(.4 * z2)) * wear
        q = q0.modify(world=dict(dry=dry, per_load=pl))
        na = q0.law["newton_A"]
        step = q0.rig["resolution"] * q0.world["ratio"] * q0.law["mpr"]
        b = I.breakaway(S.breakaway(q, peak_A=min(q0.law["max_I"] * .95, 6 * q0.law["coulomb"] / na),
                                    rng=np.random.default_rng(a.index)), na, step=step)
        arms = dict(nameplate=q, breakaway=q.modify(law=dict(coulomb=float(b["static_N"]))),
                    oracle=q.modify(law=dict(coulomb=dry, traction=pl)), reference=c.reference(a))
        for name, prof in arms.items():
            sc, _ = c.scorecard(lambda _a: prof, [a])
            rows.append(dict(device=a.index, motor=motor, dither=int(dither), wear=wear, arm=name,
                             dry=dry, est=b["static_N"], **{f"f{k}": int(v[0]) for k, v in sc.items()}))
        print(a.index, {r["arm"]: sum(r[f"f{k}"] for k in c.FAMILIES) for r in rows[-4:]},
              round(time.time() - t0, 1), flush=True)
    c.save_csv(OUT / "geared" / f"{motor}_d{int(dither)}_w{wear}_{start}_{n}.csv", rows)


if __name__ == "__main__":
    run(int(sys.argv[1]), int(sys.argv[2]), len(sys.argv) > 3 and sys.argv[3] == "dither",
        wear=float(sys.argv[4]) if len(sys.argv) > 4 else 1.0)
