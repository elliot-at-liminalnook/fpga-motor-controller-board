"""Can the arm distinguish a touch from motion of its own tool?

Apply new estimators to Skrede's public wrist recordings. No contact load
labels exist for the manual push. The second file has taps on the robot
body but no intended tool contact. The calibrations and coefficients use
the static measurements and free (first) trial only.
"""
import argparse
from dataclasses import dataclass

import numpy as np

from . import EVIDENCE, GF
from ..baseline import save, tab
from ..held import need
from .reference import rms, rounded
from .wrist_source import load

R_FA = np.array([[0., 0., -1.], [-1., 0., 0.], [0., 1., 0.]])
LAG = 8416                       # microseconds. Record metadata
PRE_ROLL, STOP = 40000, 6150000
TARE_STOP, SCORE = 140000, 180000
TIP = np.array([0., 0., .1])     # assumed test location from sensor origin
NORMAL = np.array([1., 0., 0.])


def skew(v):
    x, y, z = v
    return np.array([[0., -z, y], [z, 0., -x], [-y, x, 0.]])


def contact(point):
    # External point force f produces moment point x f.
    return np.vstack([np.eye(3), skew(point)])


def affine(x, y):
    design = np.column_stack([x, np.ones(len(x))])
    coeff, _, rank, _ = np.linalg.lstsq(design, y, rcond=None)
    need(rank == design.shape[1], "degenerate calibration")
    return coeff


def apply(x, coeff):
    return x@coeff[:-1]+coeff[-1]


def mag(a):
    return np.linalg.norm(a, axis=1)


def centre(a):
    return a-a.mean(0)


def mass_and_balance(cal):
    force, torque, gravity = cal[:, :3], cal[:, 3:6], cal[:, 9:12]
    g = centre(gravity)
    m = np.sum(g*centre(force))/np.sum(g**2)
    # tau = (m*r) x g + constant
    p = -np.vstack([skew(v) for v in g])
    h, _, rank, _ = np.linalg.lstsq(p, centre(torque).ravel(), rcond=None)
    need(m > 0 and rank == 3, "bad mass or centre of mass")
    return m, h/m


def calibration(cal):
    """Compare coordinate conventions against independent static records."""
    F, A, G = cal[:, :3], cal[:, 6:9], cal[:, 9:12]
    m, r = mass_and_balance(cal)
    gravity = float(np.mean(mag(G)))
    need(np.max(abs(mag(G)-gravity)) < 1e-5 and
         np.max(abs(G+cal[:, -3:]*gravity)) < 1e-5, "wrong orientation or units")
    pred = []
    for i, pose in enumerate(cal):
        train = np.delete(cal, i, axis=0)
        pred.append(apply(pose[6:9], affine(train[:, 6:9], train[:, :3])))
    # Specific force has opposite sign from gravity. Test both row/column
    # readings of the matrix. A, G are row arrays in this implementation.
    rotation = [rms(mag(centre(G)+gravity*centre(A)@M)) for M in (R_FA, R_FA.T)]
    need(rotation[0] < .5 and rotation[1] > 5., "unresolved acceleration frame")
    return dict(mass_kg=m, cx_mm=r[0]*1e3, cy_mm=r[1]*1e3, cz_mm=r[2]*1e3,
                implied_gravity_m_s2=gravity, physical_rms_N=rms(mag(centre(F)-m*centre(G))),
                held_pose_rms_N=rms(mag(F-pred)), row_rms_m_s2=rotation[0],
                column_rms_m_s2=rotation[1])


def held(clock, stream):
    k = np.searchsorted(stream[:, 0], clock, side="right")-1
    need(k.min() >= 0, "missing earlier sample")
    return stream[k, 1:]


def linear(clock, stream):
    k = np.searchsorted(stream[:, 0], clock, side="left")
    need(k.min() >= 1 and k.max() < len(stream), "need both sample times")
    t1 = stream[k, 0]
    y0 = stream[k-1, 1:]
    fraction = (clock-stream[k-1, 0])/(t1-stream[k-1, 0])
    return y0+fraction[:, None]*(stream[k, 1:]-y0), t1


def average(x, n):
    need(0 < n <= len(x), "bad rolling window")
    # Output i is time stamped at the LAST sample of its window.
    if n == 1:
        return x.copy()
    s = np.vstack([np.zeros_like(x[:1]), np.cumsum(x, axis=0)])
    return (s[n:]-s[:-n])/n


def point_map(training, point, fraction=.03):
    """Minimum training variance subject to W H = I, incl all directions.

    H is the point-force to six-axis wrench matrix. Mix only simultaneous
    force and moment components. No contact observation enters the fit.
    """
    need(0. < fraction < 1. and training.shape[1] == 6, "bad regularization or axes")
    noise = np.cov(training, rowvar=False)
    need(np.min(np.diag(noise)) > 0, "dead force or moment channel")
    inv_h = np.linalg.solve(noise+fraction*np.diag(noise.diagonal()), contact(point))
    w = np.linalg.solve(contact(point).T@inv_h, inv_h.T)
    need(np.max(abs(w@contact(point)-np.eye(3))) < 1.e-10, "contact gain changed")
    return w


def lag_scan(cal, trial):
    """Fit relative time on the free trial only. Includes spatial dynamics."""
    fit = affine(cal[:, 6:9], cal[:, :3])
    w = trial.wrench
    t = w[:, 0]
    ok = (t >= t[0]+SCORE) & (t <= t[0]+STOP)
    pairs = {}
    for lag in sorted(set(range(-5000, 18001, 100)) | {LAG}):
        a, _ = linear(t[ok]+lag, trial.accel)
        pairs[lag] = rms(mag(centre(w[ok, 1:4]-apply(a, fit))))
    return pairs


@dataclass
class Residual:
    t: np.ndarray
    ready: np.ndarray
    six: np.ndarray

    def box(self, n):
        f = average(self.six, n)
        t = self.t[n-1:]
        r = self.ready[n-1:]
        need(np.all(r >= t) and np.all(np.diff(r) >= 0), "noncausal wrist signal")
        before, scoring = t < TARE_STOP, t >= SCORE
        need(before.sum() >= 25 and np.max(r[before]) < SCORE, "not enough time to tare")
        # Assume the first 100 ms after pre-roll is known free.
        return Residual(t[scoring], r[scoring], (f-f[before].mean(0))[scoring])


def samples(cal, trial, best):
    origin = trial.wrench[0, 0]
    w = trial.wrench[(trial.wrench[:, 0] >= origin+PRE_ROLL) &
                     (trial.wrench[:, 0] <= origin+STOP)]
    t = w[:, 0]
    f = w[:, 1:]
    gravity = np.mean(mag(cal[:, 9:12]))
    gain = affine(cal[:, 6:9], cal[:, :6])
    g = affine(cal[:, 9:12], cal[:, :6])
    pose = held(t, trial.orientations)
    reference = apply(-gravity*pose[:, -3:], g)
    def series(base, ready=t):
        return Residual(t-origin, ready-origin, f-base)
    yield "pose", series(reference)
    yield "latest", series(apply(held(t, trial.accel), gain))
    for name, lag in (("metadata", LAG), ("aligned", best)):
        a, release = linear(t+lag, trial.accel)
        yield name, series(apply(a, gain), np.maximum(t, release))


DIRECT = np.eye(6)[:3]
ZONES = tuple(np.array([x, y, z]) for x in (-.005, .005)
              for y in (-.005, .005) for z in (.040, .120))


def mapper(training):
    """Train on no-touch baseline. Preserve the expected contact at the tip."""
    w = point_map(training, TIP)
    # Worst change in force vector for a unit input at any vertex of
    # a proposed region. The operator norm is convex in point location.
    risk = max(np.linalg.norm(w@contact(v)-np.eye(3), ord=2) for v in ZONES)
    alpha = min(1., .20/max(risk, 1.e-12))
    yield "force", DIRECT, 0.
    yield "point", w, 1.
    yield "region", alpha*w + (1.-alpha)*DIRECT, alpha


def tap_audit(res, method, n, m, w, alpha, com):
    x = res.six@w.T
    k = mag(x)
    score = {"path": method, "samples": n, "method": m, "weight": alpha,
             "rms_N": rms(k), "p95_N": np.percentile(k, 95), "peak_N": max(k),
             "x_rms_N": rms(x[:, 0]), "y_rms_N": rms(x[:, 1]), "z_rms_N": rms(x[:, 2]),
             "newest_age_max_ms": max(res.ready-res.t)*.001,
             "mid_age_mean_ms": (np.mean(res.ready-res.t)+(n-1)*.5*np.mean(np.diff(res.t)))*.001,
             "x_gain_at_COM": (w@contact(com))[0, 0],
             "x_rms_gf": rms(x[:, 0])/GF,
             "max_error_region_pct": 100*max(np.linalg.norm(w@contact(v)-np.eye(3), 2)
                                             for v in ZONES)}
    return score


def detections(series, n, w, point, level, threshold=.5):
    """Inject a point load on the recorded body-tap trial.

    Synthetic tests are additional signals at the instrument, not
    mechanically coupled collisions. Require 3 consecutive indications.
    Use signed x. A response before the impulse cannot count as a hit.
    Overlap with real vibration is charged as an ambiguous result.
    """
    # Use only test samples after tare and roll the injected signal
    # through the same n-sample causal moving average.
    h = w@contact(point)@NORMAL
    u = (series.six@w.T)[:, 0]
    mask = u > threshold
    valid = np.convolve(mask.astype(int), np.ones(3), "valid") == 3
    false_runs = np.count_nonzero(np.diff(np.r_[False, valid].astype(int)) > 0)
    clock = series.t
    schedule = np.arange(300000, 6000000, 50000)
    hits, ambiguous, missed, lags, reversals = 0, 0, 0, [], 0
    peaks = []
    for t0 in schedule:
        # Separate trials superimposed on the same source record.
        r = clock.searchsorted(t0)
        end = clock.searchsorted(t0+50000)
        # Overlapping natural event or a signal already elevated when
        # the injection starts gets no credit for detection.
        if np.any(valid[r-4:end-2]) or mask[r-1]:
            ambiguous += 1
            continue
        y = np.zeros(end-r+n-1)
        a = np.clip((clock[r:end]-t0)/5000., 0., 1.)
        # A 5 ms raised-cosine ramp into a hold through the deadline.
        y[n-1:] = level*(1.-np.cos(np.pi*a))*.5
        v = u[r:end]+h[0]*average(y[:, None], n)[:, 0]
        peaks.append(max(v))
        ok = (np.convolve((v > threshold).astype(int), np.ones(3), "valid") == 3)
        idx = np.flatnonzero(ok)+2
        if len(idx) and series.ready[r+idx[0]]-t0 <= 50000:
            hits += 1
            lags.append(.001*(series.ready[r+idx[0]]-t0))
        else:
            missed += 1
            reversals += int(min(v) < -threshold)
    need(len(schedule) == hits+missed+ambiguous and len(peaks), "injection accounting")
    return dict(input_N=level, intended_gain=h[0], reported_perp_N=level*mag(h[1:][None])[0],
                trip_N=threshold, starts=len(schedule), hits=hits, ambiguous=ambiguous,
                misses=missed, negative_on_miss=reversals, false_runs=false_runs,
                median_ms=np.median(lags) if lags else None,
                p95_ms=np.percentile(lags, 95) if lags else None, indicated_median_N=np.median(peaks))


def run(record=False, fetch=False):
    cal, takes = load(fetch)
    fit = calibration(cal)
    _, com = mass_and_balance(cal)
    scan = lag_scan(cal, takes[0])
    best = min(scan, key=scan.get)
    fit.update(lag_fit_us=best, metadata_N=scan[LAG], fit_N=scan[best])
    results = [dict(samples(cal, trial, best)) for trial in takes]
    out, pulses, weights = [], [], []
    for path in results[0]:
        for n in (1, 7, 28):
            a = [r[path].box(n) for r in results]
            for m, w, alpha in mapper(a[0].six):
                for axis, coeff in zip("xyz", w, strict=True):
                    weights.append(rounded(dict(path=path, samples=n, method=m, axis=axis,
                        **dict(zip("fx fy fz mx my mz".split(), coeff, strict=True)))))
                for trial, s in zip(takes, a, strict=True):
                    row = tap_audit(s, path, n, m, w, alpha, com)
                    out.append(rounded(dict(trial=trial.title, **row)))
                    if path in ("pose", "aligned") and trial.title == "vibrations" and n == 7:
                        print(path, n, m, *(round(row[k], 4) for k in
                              ("rms_N", "x_rms_N", "x_gain_at_COM", "max_error_region_pct")))
                if path in ("pose", "aligned"):
                    for p, v in (("tip", TIP), ("COM", com), ("near", ZONES[0])):
                        for load_N in (1., 5.):
                            pulses.append(rounded(dict(path=path, samples=n, method=m, location=p,
                                **detections(a[1], n, w, v, load_N))))
    print(rounded(fit))
    for label, rows in (("estimates", out), ("injections", pulses), ("weights", weights),
                        ("calibration", [rounded(fit)]),
                        ("lag", [rounded(dict(offset_us=k, centred_rms_N=v)) for k, v in scan.items()])):
        save(EVIDENCE/f"wrist_{label}.csv", tab(rows), record)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--fetch", action="store_true", help="Retrieve pinned public research data")
    args = ap.parse_args()
    run(args.record, args.fetch)
