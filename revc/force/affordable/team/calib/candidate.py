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


def _train_fit():
    import json
    p = OUT / "candidate" / "breakaway_train.json"
    return json.loads(p.read_text()) if p.exists() else None


def train_fit(n=16):
    """Population correction for the breakaway estimator, fitted on TRAIN devices
    only (est = slope*dry + intercept). Writes candidate/breakaway_train.json."""
    import json
    rs = []
    for a in c.devices("train", n):
        q0, q, rig, world = true_plant(a)
        na = q0.law["newton_A"]
        step = q0.rig["resolution"] * q0.world["ratio"] * q0.law["mpr"]
        b = I.breakaway(S.breakaway(q, peak_A=min(q0.law["max_I"] * .95, 6 * q0.law["coulomb"] / na),
                                    rng=np.random.default_rng(a.index)), na, step=step)
        rs.append((b["static_N"], world["dry"]))
    rs = np.array(rs)
    A, B = np.polyfit(rs[:, 1], rs[:, 0], 1)
    out = dict(ratio=float(np.median(rs[:, 0] / rs[:, 1])), slope=float(A), intercept=float(B), n=n)
    (OUT / "candidate").mkdir(parents=True, exist_ok=True)
    (OUT / "candidate" / "breakaway_train.json").write_text(json.dumps(out, indent=1))
    print(out)


def run(start, n, scale=1.0, extra=False):
    rows = []
    t0 = time.time()
    for a in c.devices("development", n, start):
        q0, q, rig, world = true_plant(a, scale)
        rng = np.random.default_rng(a.index)
        na = q0.law["newton_A"]
        tare = A.free_air_tare(q)
        base = q.modify(law=dict(tare=tare))
        idle = I.tare(S.idle(q, rng=rng))
        # Station operator retries at a higher current if the finger stalls on
        # friction before the stop (reference reads < 0.5 N); at most 3 tries.
        lvl = (STEP_N + 1.5 * q0.law["coulomb"]) / na
        for tries in range(3):
            st = S.stop_steps(q, levels=(min(lvl, .9 * q0.law["max_I"]),), rng=rng)
            if st["ref_N"][0] > .5:
                break
            lvl *= 1.6
        gs = I.sensor_steps(st, idle["tare"])
        ls = float(gs["load_scale"])
        step = q0.rig["resolution"] * q0.world["ratio"] * q0.law["mpr"]
        b = I.breakaway(S.breakaway(q, peak_A=min(q0.law["max_I"] * .95, 6 * q0.law["coulomb"] / na), rng=rng),
                        na, step=step)
        true_ls = 1. / rig["beta"]
        fit = _train_fit()
        if extra:
            arms = dict(breakaway_corr=base.modify(law=dict(
                            load_scale=ls, coulomb=float((b["static_N"] - fit["intercept"]) / fit["slope"]))),
                        oracle_coulomb=base.modify(law=dict(load_scale=true_ls, coulomb=world["dry"])),
                        oracle_traction=base.modify(law=dict(load_scale=true_ls, traction=world["per_load"])))
        else:
          arms = dict(tare_only=base,
                    station_gain=base.modify(law=dict(load_scale=ls)),
                    gain_breakaway=base.modify(law=dict(load_scale=ls, coulomb=float(b["static_N"]))),
                    oracle=base.modify(law=dict(load_scale=true_ls, coulomb=world["dry"], traction=world["per_load"])),
                    reference=c.reference(a))
        for name, prof in arms.items():
            sc, _ = c.scorecard(lambda _a: prof, [a])
            rows.append(dict(device=a.index, scale=scale, arm=name, tries=tries + 1, step_N=float(st["ref_N"][0]), beta=rig["beta"], ls_err=ls / true_ls - 1,
                             dry=world["dry"], est=b["static_N"],
                             **{f"f{k}": int(v[0]) for k, v in sc.items()}))
        print(a.index, round(ls / true_ls - 1, 4), {r["arm"]: sum(r[f"f{k}"] for k in c.FAMILIES) for r in rows[-len(arms):]},
              round(time.time() - t0, 1), flush=True)
    c.save_csv(OUT / "candidate" / f"{'x' if extra else ''}s{scale}_{start}_{n}.csv", rows)


if __name__ == "__main__":
    if sys.argv[1] == "train":
        train_fit()
    else:
        run(int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 1.0,
            extra=len(sys.argv) > 4 and sys.argv[4] == "extra")
