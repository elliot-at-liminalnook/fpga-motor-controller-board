"""Calibration arms on the leading priced candidate (econ 17:15 n20_capstan_cell).

Nominal profile: econ.priced_sim.assembled(case) (read-only import): N20 10:1 +
10:1 capstan, motor-shaft encoder, 3 N dither, Phidgets-3132-like cell, linear
series spring, flexure pivot, declared free-air tare. On top, hidden per-unit
variation from truth.SPREAD (scoring only): sensor gain/zero/quadratic and
Coulomb/load friction, scaled relative to the candidate's own values.

Arms (all re-tare in free air with the declared procedure, own sensors):
  tare_only       nameplate gain, nameplate friction
  station_gain    + gain from ONE step-and-hold on the station (balance-like)
  gain_breakaway  + Coulomb from the own-sensor breakaway test
  oracle          true gain and friction
  reference
Development devices only.
  revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.calib.candidate START N
"""
from __future__ import annotations
import sys, time
import numpy as np
from .. import common as c
from ..econ import priced_sim as E
from ..adversary import attack as A
from . import truth as T, station as S, identify as I

OUT = c.OUT / "calib"
STEP_N = 3.0   # station step force at the tip, N


def true_plant(a, scale=1.0):
    q0 = E.assembled(a)
    w0 = q0.device.world | q0.world
    g = T._rng(a)
    z = {k: g.standard_normal() for k in ("beta", "bias", "nonlin", "dry", "per_load")}
    rig = dict(beta=q0.rig.get("beta", 1.) * (1 + scale * .10 * z["beta"]),
               bias=q0.rig.get("bias", 0.) + scale * .30 * z["bias"],
               nonlin=q0.rig.get("nonlin", 0.) + scale * .02 * z["nonlin"])
    world = dict(dry=w0["dry"] * float(np.exp(scale * .4 * z["dry"])),
                 per_load=w0["per_load"] * float(np.exp(scale * .4 * z["per_load"])))
    q = q0.modify(rig=rig, world=world)
    return q0, q, rig, world


def run(start, n, scale=1.0):
    rows = []
    t0 = time.time()
    for a in c.devices("development", n, start):
        q0, q, rig, world = true_plant(a, scale)
        rng = np.random.default_rng(a.index)
        na = q0.law["newton_A"]
        tare = A.free_air_tare(q)
        base = q.modify(law=dict(tare=tare))
        idle = I.tare(S.idle(q, rng=rng))
        st = S.stop_steps(q, levels=(STEP_N / na,), rng=rng)
        gs = I.sensor_steps(st, idle["tare"])
        ls = float(gs["load_scale"])
        step = q0.rig["resolution"] * q0.world["ratio"] * q0.law["mpr"]
        b = I.breakaway(S.breakaway(q, peak_A=min(q0.law["max_I"] * .95, 3 * world["dry"] / na), rng=rng),
                        na, step=step)
        true_ls = 1. / rig["beta"]
        arms = dict(tare_only=base,
                    station_gain=base.modify(law=dict(load_scale=ls)),
                    gain_breakaway=base.modify(law=dict(load_scale=ls, coulomb=float(b["static_N"]))),
                    oracle=base.modify(law=dict(load_scale=true_ls, coulomb=world["dry"], traction=world["per_load"])),
                    reference=c.reference(a))
        for name, prof in arms.items():
            sc, _ = c.scorecard(lambda _a: prof, [a])
            rows.append(dict(device=a.index, scale=scale, arm=name, beta=rig["beta"], ls_err=ls / true_ls - 1,
                             dry=world["dry"], est=b["static_N"],
                             **{f"f{k}": int(v[0]) for k, v in sc.items()}))
        print(a.index, round(ls / true_ls - 1, 4), {r["arm"]: sum(r[f"f{k}"] for k in c.FAMILIES) for r in rows[-5:]},
              round(time.time() - t0, 1), flush=True)
    c.save_csv(OUT / "candidate" / f"s{scale}_{start}_{n}.csv", rows)


if __name__ == "__main__":
    run(int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 1.0)
