"""Calibration-recipe variants for the frozen primary P_priced under unit spread.

Simulation only. Builds on team/spread/arms.py (imported read-only): the same
hidden per-unit variation (calib truth.SPREAD, salted generator, applied
relative to P_priced), the same declared free-air tare, the same one-point
station gain and the same fixed power-up breakaway. Arm 'e' below is
spread/arms.py arm (e) gain_bk3 bit for bit.

New station step proposed here ('loop'): with the finger against the station's
stiff stop carrying the reference load cell, ramp the commanded current up and
back down (triangle, calib station.stop_ramp) to about 6 N. Fit
  i = (F + g x + s (c + tr F)) / NA + k0           (calib identify.motor)
on both legs: NA (newton_A), c (coulomb) and tr (traction, load friction) come
from the station reference force against the unit's own commanded current and
encoder. That is the only way here to see load-proportional friction: it is
invisible in free air.

Recipes (law constants written per unit; hardware unchanged):
  e      arm (e): station gain point + breakaway coulomb, dither 3 N
  L_tr   e + traction from the loop
  L_all  e but newton_A, coulomb, traction from the loop (breakaway unused)
  L_trD  L_tr + dither = DM x identified band (band = coulomb + traction x 4.5 N)
  L_allD L_all + dither = DM x identified band
  e_D4   e + fixed 4.05 N dither (no new station step; adversary's 1.35 x band)
  oracle-type rows (NOT deployable, diagnosis only):
  e_trT  e + TRUE traction
  uo     spread/arms.py unit_oracle
Deployed constants come only from station reference cell, own commanded current,
own encoder and own bridge. No hidden value reaches the law except in e_trT/uo.
"""
from __future__ import annotations
import numpy as np
from ... import lab
from ..final import candidates as K
from ..calib import station as S, identify as I
from ..spread import arms as A

LOOP_F_N = 6.0          # loop peak force target at the tip (above One gram's 4.5 N)
LOOP_RAMP_S = 1.0       # each leg
DM = 1.35               # dither / band multiplier (adversary 17:46 / motors 17:48)
LOAD_BAND_N = A.LOAD_BAND_N


def loop(q, rng):
    """Station triangle against the reference stop; returns (fit, seconds)."""
    na, cn = q.law["newton_A"], q.law["coulomb"]
    peak = min((LOOP_F_N + 1.5 * cn) / na, .9 * q.law["max_I"])
    rec = S.stop_ramp(q, peak_A=peak, ramp_s=LOOP_RAMP_S, rng=rng)
    fit = I.motor(rec, guide=K.PIVOT_K)
    secs = .15 + 2 * LOOP_RAMP_S + .02
    return fit, secs, float(np.max(rec["ref_N"]))


def plausible(fit, q):
    """Reject a loop fit outside physical ranges -> caller falls back, unit flagged."""
    na, cn, tr = q.law["newton_A"], q.law["coulomb"], q.law["traction"]
    return (np.isfinite([fit["newton_A"], fit["coulomb"], fit["traction"]]).all()
            and .6 * na <= fit["newton_A"] <= 1.6 * na
            and .2 * cn <= fit["coulomb"] <= 5 * cn
            and 0. <= fit["traction"] <= 6 * max(tr, 1e-3))


def build(case, which=None):
    """Return ({recipe: profile}, info) for one device."""
    q0 = A.nominal(case)
    world, rig = A.draw(case, q0)
    q = q0.modify(world=world, rig=rig)
    rng = np.random.default_rng(case.index)
    ls, ref_N, st_s, tries = A.station_gain(q, rng)
    bk = A.breakaway(q)
    cou, fallback, raw = A.coulomb_from(bk, q)
    need_loop = which is None or any(k.startswith("L") for k in which)
    if need_loop:
        fit, loop_s, loop_peak = loop(q, np.random.default_rng(10_000 + case.index))
        ok = plausible(fit, q)
    else:
        fit, loop_s, loop_peak, ok = dict(newton_A=np.nan, coulomb=np.nan, traction=np.nan,
                                          _fit_rms_A=np.nan), 0., np.nan, False
    na = q.law["newton_A"]
    tr0 = q0.law["traction"]
    tr_l = fit["traction"] if ok else tr0
    na_l = fit["newton_A"] if ok else na
    c_l = max(0., fit["coulomb"]) if ok else cou
    w = q.device.world | q.world
    band_nom = q0.law["coulomb"] + tr0 * LOAD_BAND_N
    band_t = w["dry"] + w["per_load"] * LOAD_BAND_N
    maxI = .95 * q.law["max_I"]
    base = dict(load_scale=ls, coulomb=cou)
    band_tr = cou + tr_l * LOAD_BAND_N
    band_all = c_l + tr_l * LOAD_BAND_N
    R = dict(
        e=base,
        L_tr=base | dict(traction=tr_l),
        L_all=dict(load_scale=ls, newton_A=na_l, coulomb=c_l, traction=tr_l),
        L_trD=base | dict(traction=tr_l, dither=min(DM * band_tr / na, maxI)),
        L_allD=dict(load_scale=ls, newton_A=na_l, coulomb=c_l, traction=tr_l,
                    dither=min(DM * band_all / na_l, maxI)),
        e_D4=base | dict(dither=min(4.05 / na, maxI)),
        e_trT=base | dict(traction=w["per_load"]),
        e_c90=dict(load_scale=ls, coulomb=.9 * cou),
        e_c80=dict(load_scale=ls, coulomb=.8 * cou),
        e_cT=dict(load_scale=ls, coulomb=w["dry"]),
        e_dT=base | dict(dither=min(K.LEADER_DITHER_N * band_t / band_nom / na, maxI)),
        e_trTdT=base | dict(traction=w["per_load"],
                            dither=min(K.LEADER_DITHER_N * band_t / band_nom / na, maxI)),
        e_d2=base | dict(dither=min(2. / na, maxI)),
        e_tr0=base | dict(traction=0.),
        e_tr50=base | dict(traction=.5 * tr0),
        e_naT=base | dict(kt=w["kt"], newton_A=w["kt"] / q.law["mpr"]),
        e_RT=base | dict(phase_R=w["r"] + w["feed"]),
        e_dragT=base | dict(drag=w["viscous"]),
        e_kp80=base | dict(kp=.8 * (lab.LAW | q.law)["kp"]),
        e_ki50=base | dict(ki=.5 * (lab.LAW | q.law)["ki"]),
    )
    want = set(which or R) | (set(SETTINGS) if which is not None and "sel" in which else set())
    out = {k: A.finish(q, v) for k, v in R.items() if k in want}
    if which is None or "uo" in which:
        out["uo"] = _uo(q, q0, rig)
    na_t = w["kt"] / q.law["mpr"]
    sel = {}
    if which is not None and "sel" in which:
        k, tests, secs = pick(out, np.random.default_rng(20_000 + case.index))
        out["sel"] = out[k]
        sel = dict(sel_pick=k, sel_station_s=secs,
                   **{f"self_{n}_ripple_gf": t["ripple_gf"] for n, t in tests.items()},
                   **{f"self_{n}_err_mN": t["mean_err_N"] * 1e3 for n, t in tests.items()})
    info = dict(**sel, device=case.index, ls=ls, station_gain_s=st_s, loop_s=loop_s, loop_peak_N=loop_peak,
                loop_ok=int(ok), bk_fallback=int(fallback), bk_est=raw, bk_used=cou,
                dry=w["dry"], per_load=w["per_load"], per_load_nom=tr0,
                kt_ratio=w["kt"] / (q0.device.world | q0.world)["kt"],
                na_nom=na, na_true=na_t, na_loop=fit["newton_A"], c_loop=fit["coulomb"],
                tr_loop=fit["traction"], loop_rms_A=fit["_fit_rms_A"],
                dither_trD_N=min(DM * band_tr / na, maxI) * na,
                band_true=w["dry"] + w["per_load"] * LOAD_BAND_N, band_loop=band_all)
    return out, info


def _uo(q, q0, rig):
    """spread/arms.py unit_oracle, rebuilt from the same plant (scoring only)."""
    w = q.device.world | q.world
    na_t = w["kt"] / q.law["mpr"]
    band_nom = q0.law["coulomb"] + q0.law["traction"] * LOAD_BAND_N
    band_t = w["dry"] + w["per_load"] * LOAD_BAND_N
    return A.finish(q, dict(
        load_scale=1. / (rig["beta"] + rig["nonlin"] / I.RANGE_N ** 2), kt=w["kt"], newton_A=na_t,
        coulomb=w["dry"], traction=w["per_load"], drag=w["viscous"], phase_R=w["r"] + w["feed"],
        dither=min(K.LEADER_DITHER_N * band_t / band_nom / na_t, .95 * q.law["max_I"])))


# ------------------------------------------------------------- station self-test ---
# A short closed-loop hold on the station: the unit runs its OWN finished law with
# the protocol's public One-gram target schedule (jobs.schedule(3): rise, hold 4.5 N),
# pressing the station's stop (fixed position STOP_M) with the station's own
# fixed load (pad/load_mass set to station constants, not the device's test
# object). The station reference cell reads the true contact force; we keep its
# peak-to-peak over the last SELF_WIN_S, decimated to 1 kHz as the station records.
STOP_M = 5e-4
STATION_WORLD = dict(pad=2e-4, load_mass=.015)
SELF_WIN_S = .30
GF = .00980665


def selftest(p, rng=None):
    from ..final import bench as B
    from .... import finger
    from ...jobs import HZ
    rng = rng or np.random.default_rng(0)
    u = np.array(p.device.inputs(3, 0))
    u[:, list(finger.INPUT).index("surface")] = STOP_M
    y = B.run(p.modify(world=STATION_WORLD), u)
    f = S._dec(np.asarray(y.actual) + S.STATION_RMS_N * rng.standard_normal(len(y)))
    w = f[-int(SELF_WIN_S * 1000):]
    return dict(ripple_gf=float(np.ptp(w) / GF), mean_err_N=float(w.mean() - 4.5),
                seconds=len(u) / HZ)


SETTINGS = ("e", "e_tr0", "e_tr50")


def pick(arms, rng=None, ok_gf=5.0):
    """Self-test the settings in order; keep the first with station ripple <= ok_gf,
    else the one with the smallest ripple. ok_gf = 5 gf was chosen on TRAIN
    (selftest_v1_train.log): the arm-(e) station ripple has a gap between
    4.6 and 5.4 gf; above it the unit is in a traction-driven limit cycle. Returns (name, tests, station seconds)."""
    tests, secs = {}, 0.
    for k in SETTINGS:
        t = selftest(arms[k], rng); tests[k] = t; secs += t["seconds"]
        if t["ripple_gf"] <= ok_gf:
            return k, tests, secs
    return min(tests, key=lambda k: tests[k]["ripple_gf"]), tests, secs
