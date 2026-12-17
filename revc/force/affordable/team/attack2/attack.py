"""Round-two adversarial attack on the FROZEN primary P_priced (simulation only).

What it does
  Rebuilds team/final candidates.P_priced(case, "bench") step by step (read-only
  imports of the frozen constants), inserting one IMPAIRMENT at the point where
  it physically acts:
    rig      sensor/encoder rig fields applied BEFORE the free-air tare, so the
             declared tare procedure sees the impaired sensor (as on hardware);
    world    plant changes, also before the tare;
    tare_in  constant input columns during the tare (e.g. the temperature or
             pose at which the tare was taken);
    use_in   constant input columns during every scored trial (temperature or
             pose at the time of use);
    fault0   constant sensor error in N present at the start of every trial
             (a stale tare: drift accumulated between tare and contact);
    rate     linear sensor drift in N/s continuing through the trial;
    creep    load-proportional creep: error(t) = creep * integral(target dt),
             with creep in (N of error per s) per (N of load) = 1/s.
  With an empty impairment the profile is identical to candidates.P_priced
  (test_attack2.PrimaryUnchanged proves it) and the engine is the frozen
  snapshot engine team/final/bench.engine with the device's own inputs.

What it does not do
  It does not change the C++ snapshot. Every impairment is expressed through
  existing rig/world fields or the frozen input columns (temperature, fault,
  base_accel). A creep driven by the commanded force instead of the true force
  is an approximation (the loop tracks the command within a few mN).
  Families 6-9 are not in this bench.

Information rule: the deployed controller sees nothing new. Impairments act on
the plant/sensor only; fixes use only the declared tare procedure, priced sensors
or declared calibration constants.

Usage (heavy; through the queue, one set at a time, each under ~5 min):
  revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.attack2.attack --set a
"""
from __future__ import annotations
import argparse, csv, json, time
from pathlib import Path
import numpy as np
from ... import jobs as J, lab
from .... import finger
from ...spring import cable
from .. import common as c
from ..final import bench as B, candidates as K, evaluate as E

OUT = c.OUT / "attack2"
GF = 0.00980665
G = 9.80665
FAMILIES = (1, 2, 3, 4, 5, 10)
START, N = 160, 96          # transfer indices 160..255 (0-159 already used)
NAMES = list(finger.INPUT)

# ---- published values (phidgets.com/?prodid=223, 3132_0 product page, read
# 2026-12-16 18:50 EST via web fetch; NOT in docs/datasheets, a web page) -------
CAP_N = .780 * G            # Weight Capacity Max 780 g -> 7.649 N (calc)
OVERLOAD_N = .936 * G       # Maximum Overload 936 g -> 9.179 N (calc)
TC_ZERO = .039e-3 * G       # Temperature Effect on Zero 39 mg/degC -> 3.825e-4 N/K
TC_SPAN = .039e-3 * G       # Temperature Effect on Span 39 mg/degC -> N/K at full scale
CREEP_FS = 1.6e-3 * G / 3600. / CAP_N   # Creep 1.6 g/hr, taken AT FULL SCALE -> 1/s per N/N
LSB_DEG = 360. / 16384.     # MT6701 14-bit count in motor degrees (Rev 1.9 p.1: 14-bit core)
HYST_HALF = .00195          # Cell Hysteresis Max 390 mg -> half width 0.195 gf (as frozen CELL)


def device(i):
    return J.sample(J.POP["transfer"], i)


def tare(q, tare_in=None, ms=60):
    """Copy of candidates.free_air_tare with optional constant input columns."""
    n = int(ms * finger.FS / 1000)
    u = np.array(q.device.inputs(1)[:n])
    u[:, NAMES.index("target")] = 0.
    u[:, NAMES.index("withdraw")] = 1.
    for k, v in (tare_in or {}).items():
        u[:, NAMES.index(k)] = v
    y = lab.run(q, u)
    return float(np.mean(y.sensed[-n // 2:]))


def pre_tare(case, imp=None):
    """Frozen P_priced construction up to (not including) the tare, impaired."""
    imp = imp or {}
    q = cable(K._leader_drive(case), K.SPRING_K, 0.)
    q = q.modify(world=dict(guide_k=K.PIVOT_K, output_dry=0.), law=dict(guide=K.PIVOT_K))
    q = q.modify(world=K.condition_world(q, "bench", "candidate"))
    if imp.get("rig") or imp.get("world"):
        q = q.modify(rig=imp.get("rig"), world=imp.get("world"))
    return q


def make(case, imp=None):
    """P_priced(case, 'bench') with an impairment dict (see module doc)."""
    imp = imp or {}
    q = pre_tare(case, imp)
    if imp.get("tare", True):
        q = q.modify(law=dict(tare=tare(q, imp.get("tare_in"))))
    p = B.wrap(q, "sim").modify(law=K.RELAX | imp.get("law", {}))
    if imp.get("snap_rig"):          # rig changes that the tare does not see
        p = p.modify(rig=imp["snap_rig"])
    return p


def transform(u, imp):
    """Apply use-time input impairments to a trial input array (copy)."""
    keys = ("use_in", "fault0", "rate", "creep")
    if not any(imp.get(k) for k in keys):
        return u
    u = np.array(u)
    for k, v in (imp.get("use_in") or {}).items():
        u[:, NAMES.index(k)] = v
    t = np.arange(len(u)) / finger.FS
    err = imp.get("fault0", 0.) + imp.get("rate", 0.) * t
    if imp.get("creep"):
        err = err + imp["creep"] * np.cumsum(u[:, NAMES.index("target")]) / finger.FS
    u[:, NAMES.index("fault")] += err
    return u


def engine_for(imp):
    def engine(p, job, change=0):
        return B.run(p, transform(p.device.inputs(job, change), imp))
    return engine


def result(q, k, engine):
    if k == 3:
        return J.adjustments({s: engine(q, 3, s) for s in (0, 1, -1)})
    return J.grade(k, engine(q, k), q.device.gap)


def score(label, imp, start=START, n=N, extra=None):
    """Six families on n transfer devices. Returns rows (evaluate.table format)."""
    rows = []
    eng = engine_for(imp or {})
    for j, i in enumerate(range(start, start + n)):
        case = device(i)
        try:
            q, err = make(case, imp), ""
        except Exception as e:
            q, err = None, "build: " + str(e)[:100]
        for k in FAMILIES:
            r, e2 = {}, err
            if not e2:
                try:
                    r = result(q, k, eng)
                except Exception as e:
                    e2 = str(e)[:120]
            row = dict(design=label, condition="bench", device=j, index=i, material=case.material,
                       family=k, success=int(r.get("success", 0)) if not e2 else 0, exception=e2,
                       trip=r.get("trip", ""), peak_N=r.get("peak_N", ""))
            if extra:
                row.update(extra(q, k, r))
            rows.append(row)
    return rows


def reference_rows(start=START, n=N):
    path = OUT / f"ref_{start}_{n}.csv"
    if path.is_file():
        return read(path)
    rows = []
    for j, i in enumerate(range(start, start + n)):
        case = device(i)
        q, eng = K.reference(case, "bench")
        for k in FAMILIES:
            r = result(q, k, eng)
            rows.append(dict(design="reference", condition="bench", device=j, index=i,
                             material=case.material, family=k, success=int(r["success"]),
                             exception="", trip=r.get("trip", ""), peak_N=r.get("peak_N", "")))
    c.save_csv(path, rows)
    return rows


def read(path):
    out = []
    with open(path) as f:
        for r in csv.DictReader(f):
            r["device"] = int(r["device"]); r["family"] = int(r["family"])
            r["success"] = int(r["success"])
            out.append(r)
    return out


def summary(ref, rows, label, n=N):
    d = E.compare(ref + rows, label, "bench", n)
    fam = d["families"]
    sup = {k: v["retained"] for k, v in fam.items() if v["supported"]}
    d["first_to_fail"] = min(sup, key=sup.get) if sup else None
    return d


# ---- impairment sets ----------------------------------------------------------
TEMP = dict(temp0=TC_ZERO, temp1=TC_SPAN)


def sets():
    S = {}
    # (a) temperature. Tare is taken at calibration temperature (dT=0) unless noted.
    S["a"] = {
        "a_same10": dict(rig=TEMP, tare_in=dict(temperature=10.), use_in=dict(temperature=10.)),
        "a_same20": dict(rig=TEMP, tare_in=dict(temperature=20.), use_in=dict(temperature=20.)),
        "a_stale+10": dict(rig=TEMP, use_in=dict(temperature=10.)),
        "a_stale+20": dict(rig=TEMP, use_in=dict(temperature=20.)),
        "a_stale-10": dict(rig=TEMP, use_in=dict(temperature=-10.)),
    }
    S["a2"] = {
        "a_stale+5": dict(rig=TEMP, use_in=dict(temperature=5.)),
        "a_stale+7.5": dict(rig=TEMP, use_in=dict(temperature=7.5)),
        "a_stale-5": dict(rig=TEMP, use_in=dict(temperature=-5.)),
    }
    # (b) creep, linear in time, proportional to load (published 1.6 g/h at FS)
    S["b"] = {
        "b_creep1x": dict(creep=CREEP_FS),
        "b_creep10x": dict(creep=10 * CREEP_FS),
        "b_creep1000x": dict(creep=1000 * CREEP_FS),
    }
    # creep sign is not given by the listing; negative = reading falls under load
    S["b3"] = {"b_creepneg1000x": dict(creep=-1000 * CREEP_FS),
               "b_creepneg3000x": dict(creep=-3000 * CREEP_FS),
               "c_m5g_0deg": dict(rig=dict(sensor_mass=.005))}
    # direct zero-error sweep (constant reading offset in gf) to locate the band edges
    S["z"] = {f"z_{e:+.2f}gf": dict(fault0=e * GF) for e in (-.10, -.15, .50, .60)}
    S["b2"] = {"b_creep300x": dict(creep=300 * CREEP_FS),
               "b_creep3000x": dict(creep=3000 * CREEP_FS)}
    # (c) gravity / pose. base_accel = support accel minus gravity along closing.
    # Tare in pose A (0), contact in pose B. sensor_mass 2 g is the frozen drive value.
    a22 = G * np.sin(np.radians(22.))
    S["c"] = {
        "c_m2g_22deg+": dict(use_in=dict(base_accel=a22)),
        "c_m2g_22deg-": dict(use_in=dict(base_accel=-a22)),
        "c_m2g_90deg+": dict(use_in=dict(base_accel=G)),
        "c_m5g_22deg+": dict(rig=dict(sensor_mass=.005), use_in=dict(base_accel=a22)),
        "c_m5g_22deg_fix": dict(rig=dict(sensor_mass=.005), tare_in=dict(base_accel=a22),
                                use_in=dict(base_accel=a22)),
    }
    S["c3"] = {
        "c_m2g_5deg+": dict(use_in=dict(base_accel=G * np.sin(np.radians(5.)))),
        "c_m2g_5deg-": dict(use_in=dict(base_accel=-G * np.sin(np.radians(5.)))),
    }
    S["c2"] = {
        "c_m2g_10deg+": dict(use_in=dict(base_accel=G * np.sin(np.radians(10.)))),
        "c_m2g_10deg-": dict(use_in=dict(base_accel=-G * np.sin(np.radians(10.)))),
        "c_m2g_90deg_fix": dict(tare_in=dict(base_accel=G), use_in=dict(base_accel=G)),
    }
    # (d) saturation: nominal run records max |bridge|; range sweep finds the cliff.
    S["base"] = {"baseline": dict()}
    S["d"] = {
        "d_range4.6": dict(rig=dict(sensor_range=4.6)),
        "d_range5.0": dict(rig=dict(sensor_range=5.0)),
    }
    # (e) stale tare: drift rate r (N/s) for a delay d before the trial and through it.
    # 0.5 K/s motor-adjacent heating bound (calc) x 3.825e-4 N/K = 1.9e-4 N/s.
    rT = .5 * TC_ZERO
    S["e"] = {
        "e_heat0.5Ks_d0.5": dict(fault0=rT * .5, rate=rT),
        "e_heat0.5Ks_d2": dict(fault0=rT * 2., rate=rT),
        "e_hyst_after_grip+": dict(fault0=HYST_HALF),
        "e_hyst_after_grip-": dict(fault0=-HYST_HALF),
        "e_drift1gfps_d2": dict(fault0=GF * 2., rate=GF),
    }
    # (f) encoder: MT6701 noise (sigma in MOTOR degrees, world sigma_deg) and a stuck
    # LSB (== 2-count quantizer up to a constant offset; see test_attack2.StuckLSB).
    res14 = 2 * np.pi / (16384. * 100.)    # frozen drive resolution, output rad/count
    # MT6701 Rev 1.9 (2024.05) section 5 p.7: TN transient noise 0.01 deg rms typ (25 C,
    # ABZ mode), INL +-1.0 typ / +-1.5 max deg, DNL +-0.02 deg, hysteresis 0.088 deg.
    # INL modelled as the frozen first-harmonic shape term (world shape_deg, motor deg).
    S["f"] = {
        "f_noise0.02deg": dict(world=dict(sigma_deg=.02)),
        "f_inl1.5deg": dict(world=dict(shape_deg=1.5)),
        "f_noise0.1deg": dict(world=dict(sigma_deg=.1)),
        # stuck LSB == 2-count quantizer on a grid shifted by half a count plus a
        # constant 1-count offset (test_attack2.StuckLSB); angle_bias reproduces the shift.
        "f_stuckLSB": dict(rig=dict(resolution=2 * res14), world=dict(angle_bias=-.5 * LSB_DEG)),
        "f_stuck2LSB": dict(rig=dict(resolution=4 * res14), world=dict(angle_bias=-1.5 * LSB_DEG)),
    }
    # (g) 1 kSPS (force_period 20 frames of 50 us) + 2 ms latency (40 frames),
    # alone and with every other impairment at a mild level.
    lean = dict(force_period=20, latency=40)
    mild = dict(rig=lean | TEMP | dict(resolution=2 * res14), world=dict(sigma_deg=.02, shape_deg=1.),
                use_in=dict(temperature=5., base_accel=G * np.sin(np.radians(5.))),
                tare_in=dict(temperature=0.), creep=10 * CREEP_FS,
                fault0=rT * 1., rate=rT)
    S["g"] = {
        "g_lean": dict(rig=lean),
        "g_lean_mild_all": mild,
        # mild set WITHOUT the 1 kSPS/2 ms converter (frozen 4 kSPS, no latency)
        "g_mild_all_4ksps": mild | dict(rig=TEMP | dict(resolution=2 * res14)),
        # mild set with the cheapest procedural fix: tare at the temperature and pose of use
        "g_lean_mild_fixed": mild | dict(tare_in=dict(mild["use_in"])),
        "g_1ksps": dict(rig=dict(force_period=20)),
        "g_lat2ms": dict(rig=dict(latency=40)),
        # a converter run 4x slower integrates 4x longer: per-sample noise x0.5 (calc, white)
        "g_lean_rmshalf": dict(rig=lean | dict(force_rms=.00052)),
        "g_lean_mild_all_rmshalf": mild | dict(rig=mild["rig"] | dict(force_rms=.00052)),
        "g_lean_mild_all_neg": mild | dict(use_in=dict(temperature=-5.,
                                                       base_accel=-G * np.sin(np.radians(5.)))),
    }
    # ---- candidate fixes (all priced or procedural; see ATTACK2.md) ----
    S["fix"] = {
        # thermometer next to the cell (priced NTC) + declared zero coefficient = listing value
        "fix_a_stale+20_ntc": dict(rig=TEMP, use_in=dict(temperature=20., thermometer=20.),
                                   law=dict(temp_gain=TC_ZERO)),
        # same, but this unit's true zero coefficient is half the listing value
        "fix_a_stale+20_ntc_unit0.5": dict(rig=dict(temp0=.5 * TC_ZERO, temp1=TC_SPAN),
                                           use_in=dict(temperature=20., thermometer=20.),
                                           law=dict(temp_gain=TC_ZERO)),
        # accelerometer reading of the pose change; law tip = declared sensing-side mass
        "fix_c_m5g_22deg_imu": dict(rig=dict(sensor_mass=.005), law=dict(tip=.005),
                                    use_in=dict(base_accel=a22, reference_a=a22)),
        "fix_c_m2g_90deg_imu": dict(use_in=dict(base_accel=G, reference_a=G)),
    }
    return S


def find(label):
    for S in sets().values():
        if label in S:
            return S[label]
    raise KeyError(label)


def one(label, start, n):
    path = OUT / f"{label}_{start}_{n}.csv"
    if not path.is_file():
        c.save_csv(path, score(label, find(label), start, n))
    return path


def merge(label, parts, start=START, n=N):
    """Concatenate part files (start_i, n_i) into label_start_n with device renumbered."""
    rows, off = [], 0
    for s0, n0 in parts:
        part = read(OUT / f"{label}_{s0}_{n0}.csv")
        for r in part:
            r["device"] += off
        rows += part
        off += n0
    assert off == n
    c.save_csv(OUT / f"{label}_{start}_{n}.csv", rows)


def bridge_max(start=START, n=N):
    """Nominal P_priced: largest |bridge| (true sensed-element force) per family and
    device, to compare with the published 7.649 N capacity and 9.18 N overload."""
    rows = []
    eng = engine_for({})
    for j, i in enumerate(range(start, start + n)):
        q = make(device(i), {})
        for k in FAMILIES:
            ys = [eng(q, 3, s) for s in (0, 1, -1)] if k == 3 else [eng(q, k)]
            rows.append(dict(index=i, family=k, bridge_max_N=max(float(np.max(np.abs(y.bridge))) for y in ys),
                             peak_max_N=max(float(np.max(y.peak)) for y in ys)))
    c.save_csv(OUT / f"bridge_{start}_{n}.csv", rows)
    for k in FAMILIES:
        b = [r["bridge_max_N"] for r in rows if r["family"] == k]
        print(f"family {k}: max|bridge| {max(b):.3f} N  median {np.median(b):.3f} N  "
              f"margin to 7.649 N {7.649/max(b):.2f}x", flush=True)
    return rows


def run_set(name, start=START, n=N, only=None):
    OUT.mkdir(parents=True, exist_ok=True)
    ref = reference_rows(start, n)
    res = {}
    for label, imp in sets()[name].items():
        if only and label not in only:
            continue
        path = OUT / f"{label}_{start}_{n}.csv"
        t0 = time.time()
        if path.is_file():
            rows = read(path)
        else:
            rows = score(label, imp, start, n)
            c.save_csv(path, rows)
        d = summary(ref, rows, label, n)
        res[label] = d
        f = d["families"]
        print(f"{label:24s} {d['mean']:.3f} [{d['ci95'][0]:.3f},{d['ci95'][1]:.3f}] {d['verdict'][:12]:12s}"
              f" first={d['first_to_fail']} " +
              " ".join(f"{k}:{f[str(k)]['retained']:.2f}({f[str(k)]['alt_successes']}/{f[str(k)]['ref_successes']})"
                       for k in FAMILIES) + f" exc={d['exceptions']} trips={d['trips']} {time.time()-t0:.0f}s",
              flush=True)
    (OUT / f"summary_{name}_{start}_{n}.json").write_text(json.dumps(res, indent=1, default=str))
    return res


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--set", required=True)
    a.add_argument("--start", type=int, default=START)
    a.add_argument("--n", type=int, default=N)
    a.add_argument("--only", nargs="*")
    x = a.parse_args()
    if x.set == "one":
        for lbl in x.only:
            if lbl == "ref":
                reference_rows(x.start, x.n)
            else:
                one(lbl, x.start, x.n)
    elif x.set == "merge":
        for lbl in x.only:
            merge(lbl, [(160, 48), (208, 48)])
    elif x.set == "report":
        ref = read(OUT / f"ref_{START}_{N}.csv")
        res = {}
        for name, S in sets().items():
            for lbl in S:
                path = OUT / f"{lbl}_{START}_{N}.csv"
                if not path.is_file():
                    continue
                rows = read(path)
                d = summary(ref, rows, lbl)
                f = d["families"]
                res[lbl] = d
                print(f"{lbl:28s} {d['mean']:.3f} [{d['ci95'][0]:.3f},{d['ci95'][1]:.3f}] {d['verdict'][:5]:5s}"
                      f" first={d['first_to_fail']} " + " ".join(
                          f"{k}:{f[str(k)]['retained']:.2f}({f[str(k)]['alt_successes']}/{f[str(k)]['ref_successes']})"
                          for k in FAMILIES) + f" exc={d['exceptions']} trips={d['trips']} haz={d['new_peak_hazards']}")
        (OUT / "summary_all.json").write_text(json.dumps(res, indent=1, default=str))
    elif x.set == "bridge":
        bridge_max(x.start, x.n)
    else:
        for s in x.set.split(","):
            run_set(s, x.start, x.n, x.only)
