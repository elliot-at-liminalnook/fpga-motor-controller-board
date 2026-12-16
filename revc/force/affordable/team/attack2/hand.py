"""Hand calculations for attack2 (calculation only; every input is cited in attack.py).

A constant sensor error e (N) that the tare does not remove makes the force loop
hold the TRUE force at (request - e). The bench's light-force gates are:
  Touch    |tail error| <= 0.5 gf, peak <= 2 gf           (jobs.grade job 1)
  Squeeze  first-touch worst <= 0.5 gf, final <= 0.5 gf    (job 5)
  Fragile  |tail error| <= 0.01 N = 1.02 gf, peak < 0.15 N (job 2)
  Hold     |mean error| <= 0.02 N = 2.04 gf                (job 4)
  One gram absolute <= 0.10 N, relative <= 0.25 gf         (job 3; a constant
           offset cancels in the relative test)
So the first families to fail under a constant error are Touch and Squeeze, at
|e| between 0.5 gf - (baseline residual) and 0.5 gf + (baseline residual).

Run: python3 -B -m revc.force.affordable.team.attack2.hand
"""
from __future__ import annotations
import numpy as np
from ... import jobs as J
from .... import finger
from .attack import GF, G, TC_ZERO, TC_SPAN, CREEP_FS, CAP_N, OVERLOAD_N, HYST_HALF

TOL_GF = .5            # Touch / Squeeze tail gate (jobs.grade)


def temp_offset_gf(dT):
    """Zero drift since tare: 39 mg/K x dT."""
    return TC_ZERO * dT / GF


def span_error_gf(dT, force_N):
    """Span drift since gain calibration: 39 mg/K at full scale 780 g."""
    return TC_SPAN * dT * force_N / CAP_N / GF


def pose_offset_gf(mass_kg, deg_change):
    """Sensing-side mass m read as force when its gravity component along the
    closing axis changes by g*sin(angle) between tare and contact."""
    return mass_kg * G * np.sin(np.radians(deg_change)) / GF


def creep_offset_gf(mult, job, change=0):
    """Linear creep: error = mult * (1.6 g/h at FS) * integral(load dt) at job end."""
    r, _ = J.schedule(job, change)
    return mult * CREEP_FS * float(np.sum(r)) / finger.FS / GF


def critical(f, target_gf=TOL_GF):
    """Smallest x with |f(x)| >= target, by bisection on [0, 1e6]."""
    lo, hi = 0., 1e6
    for _ in range(200):
        mid = .5 * (lo + hi)
        lo, hi = (lo, mid) if abs(f(mid)) >= target_gf else (mid, hi)
    return hi


def table():
    rows = [
        ("zero drift, +10 K stale tare", temp_offset_gf(10)),
        ("zero drift, +20 K stale tare", temp_offset_gf(20)),
        ("span drift +20 K at 4.5 N (One gram level)", span_error_gf(20, 4.5)),
        ("span drift +20 K at 1 gf (Touch)", span_error_gf(20, GF)),
        ("pose 22 deg, 2 g sensing-side mass", pose_offset_gf(.002, 22)),
        ("pose 90 deg, 2 g", pose_offset_gf(.002, 90)),
        ("pose 22 deg, 5 g", pose_offset_gf(.005, 22)),
        ("creep 1x at end of Squeeze", creep_offset_gf(1, 5)),
        ("creep 10x at end of Squeeze", creep_offset_gf(10, 5)),
        ("creep 1000x at end of Squeeze", creep_offset_gf(1000, 5)),
        ("hysteresis half width (tare after a grip)", HYST_HALF / GF),
        ("0.5 K/s heating, 2 s stale + 2 s trial", TC_ZERO * .5 * 4. / GF),
    ]
    crit = dict(
        dT_K=critical(temp_offset_gf),
        tilt_deg_2g=critical(lambda a: pose_offset_gf(.002, min(a, 90.))),
        creep_mult_squeeze=critical(lambda m: creep_offset_gf(m, 5)),
    )
    return rows, crit


def saturation():
    """Capacity margins (calculation): published 780 g capacity, 936 g overload."""
    return dict(capacity_N=CAP_N, overload_N=OVERLOAD_N,
                squeeze_limit_margin=CAP_N / 4.4, one_gram_margin=CAP_N / (4.5 + GF),
                lift_6N_margin=CAP_N / 6., lift_7_5N_margin=CAP_N / 7.5,
                lift_7_5N_overload_margin=OVERLOAD_N / 7.5)


if __name__ == "__main__":
    rows, crit = table()
    for k, v in rows:
        print(f"{k:48s} {v:8.4f} gf")
    print("critical values for a 0.5 gf error:", {k: round(v, 3) for k, v in crit.items()})
    print({k: round(v, 3) for k, v in saturation().items()})
