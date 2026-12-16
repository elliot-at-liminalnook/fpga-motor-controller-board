"""Per-unit spread on the frozen primary P_priced: does the declared calibration recover it?

What this does (simulation only; nothing here is built or measured):
  * Builds the frozen primary P_priced exactly as team/final/candidates.py does
    (same drive, cell, spring, flexure pivot, free-air tare, relax=1, 'bench'
    condition, final snapshot 'sim'), but with calib's HIDDEN per-unit
    variation (team/calib/truth.py SPREAD, drawn from truth._rng(case), the
    salted generator) applied to the device plant BEFORE the tare.
    The spreads are applied RELATIVE to the candidate's own values (truth.draw
    uses the gm28 nominal, which is the wrong motor here).
  * Arms on the SAME transfer devices:
      oracle     frozen P_priced as-is (no unit variation)
      tare       variation + declared free-air tare only (nameplate constants)
      gain       + ONE station step-and-hold gain point (calib station.stop_steps)
      gain_bk    + power-up breakaway Coulomb ID with the review's fixes, feeding
                 law coulomb AND dither scaled to the identified band
      gain_bk3   like gain_bk but dither fixed at the frozen 3 N
      unit_oracle  varied plant with the TRUE drive and sensor constants (kt,
                 newton_A, coulomb, traction, drag, phase_R, load_scale) and the
                 dither scaled to the true band: what perfect identification of
                 these fields would give (scoring only; not a deployable arm)
  * Scores families 1,2,3,4,5,10 against lab.reference on lab.engine, candidates
    on the frozen snapshot engine (team/final/bench.engine), with
    team/final/evaluate._result. Exceptions are recorded, never as failures.
What it does not do: no hidden value reaches any law constant except through a
station/own-sensor record (identify.py style). Families 6-9 are not scored.
Usage (heavy: through team/q):
  revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.spread.arms 0 96 4
"""
from __future__ import annotations
import json, sys, time
from multiprocessing import get_context
import numpy as np
from ... import lab, jobs as J
from .... import finger
from ...spring import cable
from .. import common as c
from ..final import candidates as K, bench as B, evaluate as E
from ..calib import truth as T, station as S, identify as I

OUT = c.OUT / "spread"
POP = "transfer"
FAMILIES = (1, 2, 3, 4, 5, 10)
ARMS = ("oracle", "tare", "gain", "gain_bk", "gain_bk3", "unit_oracle")
STEP_N = 3.0            # station step force target at the tip (calib candidate.py)
STROKE_M = 8e-3         # finger driven travel limit (PROTOCOL.md via CALIB-REVIEW)
LOAD_BAND_N = 4.5       # motors' band = dry + per_load * 4.5 N
SETTLE_COUNTS_MS = 50   # standstill = encoder unchanged this long
LATENCY_S = .001        # firmware reaction from detection to current cut
# Breakaway = 3000 motor-encoder counts (90 um at the tip). Chosen on TRAIN 0-15
# (threshold_train16.log): the bench presliding length "pre" reaches 37 um there,
# so 3 counts (calib) fires during presliding at 0.2-0.6 x dry and 1000 counts
# still fires early on train 12. Transfer 0-5 were looked at once with 3-3e4
# counts before this choice (disclosed in SPREAD.md).
BK_COUNTS = 3000


# ---------------------------------------------------------------- plant ----------
def nominal(case):
    """P_priced before the tare and the snapshot wrap (mirrors candidates.P_priced)."""
    q = cable(K._leader_drive(case), K.SPRING_K, 0.)
    return q.modify(world=dict(guide_k=K.PIVOT_K, output_dry=0.), law=dict(guide=K.PIVOT_K))


# calib candidate.py's subset (sensor gain/zero/quadratic + Coulomb/load friction),
# for comparison with CALIB.md's 29 % / 84 % / 91 % on the earlier candidate.
SUBSET = ("beta", "bias", "nonlin", "dry", "per_load")
ONLY = None   # None = every truth.SPREAD field that exists on this drive


def draw(case, q0, scale=1.0):
    """calib truth.SPREAD drawn in truth.draw's order from the salted generator,
    applied relative to THIS candidate's values. Returns (world, rig) changes."""
    base = q0.device.world | q0.world
    g = T._rng(case)
    world, rig = {}, {}
    for k, (kind, s) in T.SPREAD.items():
        z = g.standard_normal(); u = g.random()
        if ONLY is not None and k not in ONLY:
            continue
        if k in T.RIG_KEYS:
            v0 = {"beta": q0.rig.get("beta", 1.), "bias": q0.rig.get("bias", 0.),
                  "nonlin": q0.rig.get("nonlin", 0.)}[k]
        else:
            if k not in base:
                continue
            if k == "commutation" and base.get("poles", 0) == 0:
                continue          # brushed DC: no electrical commutation angle
            v0 = float(base[k])
        if kind == "mul_n":
            v = v0 * (1. + scale * s * z)
        elif kind == "mul_ln":
            v = v0 * float(np.exp(scale * s * z))
        elif kind == "add":
            v = v0 + scale * s * z
        else:                     # abs_u: extra take-up added to the nominal
            lo, hi = s
            v = v0 + scale * (lo + (hi - lo) * u)
        (rig if k in T.RIG_KEYS else world)[k] = float(v)
    return world, rig


def finish(q, law):
    """candidates._finish for condition 'bench': free-air tare on the plant as it
    is, wrap on snapshot 'sim', relax=1, then the arm's law constants."""
    q = q.modify(law=dict(tare=K.free_air_tare(q)))
    return B.wrap(q, "sim").modify(law=K.RELAX | law)


# ------------------------------------------------------------ procedures ---------
def station_gain(q, rng):
    """One step-and-hold against the station balance + own idle zero (calib
    candidate.py procedure). Returns (load_scale, ref_N, station seconds, tries)."""
    na, cn = q.law["newton_A"], q.law["coulomb"]   # nameplate (controller) values
    idle = I.tare(S.idle(q, rng=rng))
    lvl = (STEP_N + 1.5 * cn) / na
    secs = .10
    for tries in range(3):
        st = S.stop_steps(q, levels=(min(lvl, .9 * q.law["max_I"]),), rng=rng)
        secs += st["seconds"]
        if st["ref_N"][0] > .5:
            break
        lvl *= 1.6
    gs = I.sensor_steps(st, idle["tare"])
    return float(gs["load_scale"]), float(st["ref_N"][0]), secs, tries + 1


def _detect(pos, start, sign, step, counts=BK_COUNTS):
    k = np.flatnonzero(sign * (pos[start:] - pos[start]) > counts * step)
    return start + int(k[0]) if len(k) else None


def _standstill(pos, start, n):
    """First index >= start after which the encoder is unchanged for n samples."""
    d = np.r_[True, np.diff(pos[start:]) != 0]
    last = start
    for j in range(start, len(pos)):
        if d[j - start]:
            last = j
        elif j - last >= n:
            return j
    return None


def breakaway(q, peak_A=None, ramp_s=1.2, settle_s=.15):  # ramp chosen on TRAIN (ramp_train16.log)
    """Free-air power-up breakaway, fixed per CALIB-REVIEW:
      * forward ramp; the firmware cuts current LATENCY_S after the encoder moves
        3 counts (emulated by re-running the causal simulation with the cut);
      * waits for standstill (encoder unchanged SETTLE_COUNTS_MS) before the
        reverse ramp, which is cut the same way;
      * travel is measured and must stay within STROKE_M;
      * a missing leg returns NaN here; the caller falls back to nameplate.
    Own sensors only (encoder, own commanded current). Returns a dict."""
    na, max_I = q.law["newton_A"], q.law["max_I"]
    peak_A = peak_A or min(.95 * max_I, 3 * q.law["coulomb"] / na)
    n = int(ramp_s * J.HZ); lat = int(LATENCY_S * J.HZ)
    ns = int(SETTLE_COUNTS_MS * J.HZ / 1000)
    up = np.linspace(0., peak_A, n)
    pre = np.zeros(int(.02 * J.HZ))
    step = q.rig["resolution"] * q.world["ratio"] * q.law["mpr"]
    qi = q.modify(law=S.INERT)

    def sim(cur):
        u = finger.schedule(len(cur) / J.HZ, surface=.05)
        u[:, list(finger.INPUT).index("current")] = cur
        return lab.run(qi, u)

    out = dict(i_fwd=np.nan, i_rev=np.nan, travel_m=np.nan, seconds=np.nan, settled=False)
    cur = np.r_[pre, up, np.zeros(int(settle_s * J.HZ) + ns)]
    y = sim(cur)
    pos = np.asarray(y.encoder)
    k1 = _detect(pos, len(pre), +1, step)
    if k1 is None:
        out.update(travel_m=float(np.ptp(pos)), seconds=len(cur) / J.HZ)
        return out
    out["i_fwd"] = float(cur[k1])
    cut = k1 + lat
    cur = np.r_[cur[:cut], np.zeros(int(settle_s * J.HZ) + ns)]
    y = sim(cur); pos = np.asarray(y.encoder)
    ks = _standstill(pos, cut, ns)
    if ks is None:
        out.update(travel_m=float(np.ptp(pos)), seconds=len(cur) / J.HZ)
        return out
    out["settled"] = True
    cur2 = np.r_[cur[:ks], -up, np.zeros(int(settle_s * J.HZ))]
    y = sim(cur2); pos = np.asarray(y.encoder)
    k2 = _detect(pos, ks, -1, step)
    if k2 is None:
        out.update(travel_m=float(np.ptp(pos)), seconds=len(cur2) / J.HZ)
        return out
    out["i_rev"] = float(cur2[k2])
    cur2 = np.r_[cur2[:k2 + lat], np.zeros(int(settle_s * J.HZ))]
    y = sim(cur2); pos = np.asarray(y.encoder)
    out.update(travel_m=float(np.ptp(pos)), seconds=len(cur2) / J.HZ,
               speed_at_rev=float(np.gradient(pos)[ks] * J.HZ))
    return out


def coulomb_from(bk, q):
    """Half the settled forward-minus-reverse breakaway, in N (nameplate N/A).
    Any NaN, travel beyond the stroke, or an estimate outside 0.25-4 x nameplate
    -> nameplate, flagged. Never writes NaN."""
    na, cn = q.law["newton_A"], q.law["coulomb"]
    est = na * (bk["i_fwd"] - bk["i_rev"]) / 2
    ok = (np.isfinite(est) and np.isfinite(bk["travel_m"]) and bk["travel_m"] <= STROKE_M
          and .25 * cn <= est <= 4 * cn)
    return (float(est) if ok else float(cn)), (not ok), float(est) if np.isfinite(est) else float("nan")


# ------------------------------------------------------------------ arms ---------
def build_arms(case):
    """Return ({arm: profile}, info). Exceptions propagate to the caller."""
    q0 = nominal(case)
    world, rig = draw(case, q0)
    q = q0.modify(world=world, rig=rig)
    rng = np.random.default_rng(case.index)
    ls, ref_N, st_s, tries = station_gain(q, rng)
    bk = breakaway(q)
    cou, fallback, raw = coulomb_from(bk, q)
    na = q.law["newton_A"]
    band_nom = q0.law["coulomb"] + q0.law["traction"] * LOAD_BAND_N
    band_id = cou + q0.law["traction"] * LOAD_BAND_N
    dith_N = K.LEADER_DITHER_N * band_id / band_nom
    dith_A = min(dith_N / na, .95 * q.law["max_I"])
    arms = dict(oracle=K.P_priced(case, "bench")[0],
                tare=finish(q, {}),
                gain=finish(q, dict(load_scale=ls)),
                gain_bk=finish(q, dict(load_scale=ls, coulomb=cou, dither=dith_A)),
                gain_bk3=finish(q, dict(load_scale=ls, coulomb=cou)))
    w = q.device.world | q.world
    na_t = w["kt"] / q.law["mpr"]
    band_t = w["dry"] + w["per_load"] * LOAD_BAND_N
    arms["unit_oracle"] = finish(q, dict(
        load_scale=1. / (rig["beta"] + rig["nonlin"] / I.RANGE_N ** 2), kt=w["kt"], newton_A=na_t,
        coulomb=w["dry"], traction=w["per_load"], drag=w["viscous"], phase_R=w["r"] + w["feed"],
        dither=min(K.LEADER_DITHER_N * band_t / band_nom / na_t, .95 * q.law["max_I"])))
    # the gain the controller should store: 1/(true slope at 1 N incl. quadratic)
    beta, nl = rig["beta"], rig["nonlin"]
    slope1 = beta + nl / I.RANGE_N ** 2      # d(raw)/dF averaged 0..1 N
    info = dict(device=case.index, beta=beta, bias=rig["bias"], nonlin=nl,
                ls=ls, ls_err=ls * slope1 - 1, step_ref_N=ref_N, station_s=st_s, tries=tries,
                dry=w["dry"], per_load=w["per_load"], kt_ratio=w["kt"] / (q0.device.world | q0.world)["kt"],
                bk_est=raw, bk_used=cou, bk_fallback=int(fallback), bk_ratio=raw / w["dry"],
                # controller-referred truth: friction current x NAMEPLATE N/A
                bk_ratio_ctrl=raw / (w["dry"] * (q0.device.world | q0.world)["kt"] / w["kt"]),
                bk_travel_mm=bk["travel_m"] * 1e3, bk_s=bk["seconds"], bk_settled=int(bk["settled"]),
                dither_N=dith_A * na, band_true=w["dry"] + w["per_load"] * LOAD_BAND_N, band_id=band_id)
    return arms, info


def score_device(task):
    seed, i = task
    case = J.sample(seed, i)
    rows = []
    try:
        qr, eng_r = K.reference(case, "bench")
        ref_err = ""
    except Exception as e:
        qr, ref_err = None, "build: " + str(e)[:100]
    try:
        arms, info = build_arms(case)
        err0 = ""
    except Exception as e:
        arms, info, err0 = {}, dict(device=i), "build: " + str(e)[:100]
    todo = [("reference", qr, lab.engine, ref_err)] + \
           [(a, arms.get(a), B.engine, err0) for a in ARMS]
    for name, q, eng, err in todo:
        for k in FAMILIES:
            r, e = {}, err
            if not e:
                try:
                    r = E._result(q, k, eng)
                except Exception as x:
                    e = str(x)[:120]
            rows.append(dict(arm=name, device=i, family=k,
                             success=int(r.get("success", 0)) if not e else 0,
                             exception=e, trip=r.get("trip", ""), peak_N=r.get("peak_N", "")))
    return rows, info


def tables(rows, arm, idx):
    pos = {d: j for j, d in enumerate(idx)}
    s = {k: np.zeros(len(idx), int) for k in FAMILIES}
    x = {k: np.zeros(len(idx), bool) for k in FAMILIES}
    for r in rows:
        if r["arm"] == arm and r["device"] in pos:
            s[r["family"]][pos[r["device"]]] = r["success"]
            x[r["family"]][pos[r["device"]]] = bool(r["exception"])
    return s, x


def summarize(rows, infos):
    idx = sorted({r["device"] for r in rows})
    ref, rexc = tables(rows, "reference", idx)
    out = dict(devices=len(idx), population=POP, families=FAMILIES, arms={})
    for a in ARMS:
        alt, aexc = tables(rows, a, idx)
        fam, mean = c.retention(ref, alt)
        lo, hi = c.bootstrap(ref, alt, reps=2000, seed=1)
        out["arms"][a] = dict(mean=mean, ci95=[float(lo), float(hi)],
                              families={str(k): dict(v, exceptions=int(aexc[k].sum())) for k, v in fam.items()},
                              unconditioned={str(k): int(alt[k].sum()) for k in FAMILIES},
                              exceptions=int(sum(v.sum() for v in aexc.values())))
    out["reference"] = dict(unconditioned={str(k): int(ref[k].sum()) for k in FAMILIES},
                            exceptions=int(sum(v.sum() for v in rexc.values())))
    inf = [x for x in infos if "ls" in x]
    if inf:
        arr = lambda k: np.array([x[k] for x in inf], float)
        out["calibration"] = dict(
            station_s_mean=float(arr("station_s").mean()), station_s_max=float(arr("station_s").max()),
            retries=int((arr("tries") > 1).sum()),
            gain_err_abs_max=float(np.abs(arr("ls_err")).max()), gain_err_sd=float(arr("ls_err").std()),
            bk_fallbacks=int(arr("bk_fallback").sum()),
            bk_ratio_median=float(np.nanmedian(arr("bk_ratio"))),
            bk_ratio_p5_p95=[float(v) for v in np.nanpercentile(arr("bk_ratio"), [5, 95])],
            bk_ratio_ctrl_median=float(np.nanmedian(arr("bk_ratio_ctrl"))),
            bk_ratio_ctrl_p5_p95=[float(v) for v in np.nanpercentile(arr("bk_ratio_ctrl"), [5, 95])],
            bk_travel_mm_max=float(np.nanmax(arr("bk_travel_mm"))),
            bk_s_mean=float(np.nanmean(arr("bk_s"))),
            dither_N_range=[float(arr("dither_N").min()), float(arr("dither_N").max())],
            build_failures=len(infos) - len(inf))
    return out


def main(start, n, workers, subset=False):
    global ONLY
    ONLY = SUBSET if subset else None
    seed = J.POP[POP]
    tasks = [(seed, i) for i in range(start, start + n)]
    t0 = time.time()
    if workers <= 1:
        res = [score_device(t) for t in tasks]
    else:
        with get_context("fork").Pool(workers) as pool:
            res = pool.map(score_device, tasks, chunksize=1)
    rows = [r for rr, _ in res for r in rr]
    infos = [inf for _, inf in res]
    OUT.mkdir(parents=True, exist_ok=True)
    tag = f"{start}_{n}" + ("_subset" if subset else "")
    c.save_csv(OUT / f"rows_{tag}.csv", rows)
    c.save_csv(OUT / f"calib_{tag}.csv", infos)
    s = summarize(rows, infos)
    s["seconds"] = round(time.time() - t0, 1)
    s["build"] = B.build_hash("sim")
    s["spread_fields"] = list(SUBSET) if subset else "all truth.SPREAD fields present (commutation skipped)"
    (OUT / f"summary_{tag}.json").write_text(json.dumps(s, indent=1, default=float))
    for a, v in s["arms"].items():
        print(f"{a:9s} {v['mean']:.3f} [{v['ci95'][0]:.3f},{v['ci95'][1]:.3f}] exc={v['exceptions']} " +
              " ".join(f"F{k}:{f['retained']:.2f}({f['alt_successes']}/{f['ref_successes']})"
                       for k, f in v["families"].items()), flush=True)
    print(json.dumps(s.get("calibration", {}), default=float))
    print("seconds", s["seconds"])
    return s


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1,
         subset=len(sys.argv) > 4 and sys.argv[4] == "subset")
