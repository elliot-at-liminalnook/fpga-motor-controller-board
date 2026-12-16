"""Hand calculations for manip2 (calculation, not simulation).

1. dither_ripple: steady 2-mass response of motor (m_r) - series spring (k_s) -
   fingertip (m_f) - contact (k_c, grounded) to a sinusoidal motor force Fd at f.
   Friction ignored (upper bound when the motor is fully unstuck).
2. slide_from_N: object slide during a slip, from the true contact-force history:
   m z'' = sum(mu_k) N(t) - m g while sliding (both pads equal), i.e.
   a = g (1 - N(t)/N_k), N_k = m g / sum(mu_k), integrated until the slip
   velocity returns to zero.  Elastic shear and tilt coupling are ignored.
3. ramp_needed: the squeeze slew R (N/s) after a detection latency t_d that
   keeps the slide below s_max, for a linear rise from N0 to N_max.
4. tilt: see tilt15.py (ratio_stick, ratio_slide, slide_mm).
"""
from __future__ import annotations
import numpy as np

G = 9.80665


def contact_k(N, pad=.00157, power=.40, kobj=4400.):
    """Tangent stiffness of face (world.def pad/power) in series with a linear object."""
    return 1. / (power * pad * N ** (power - 1.) + 1. / kobj)


def dither_ripple(Fd, f, k_s, m_r, m_f, k_c):
    w = 2 * np.pi * f
    A = np.array([[k_s - m_r * w * w, -k_s], [-k_s, k_s + k_c - m_f * w * w]])
    xm, xf = np.linalg.solve(A, [Fd, 0.])
    return dict(xm=abs(xm), spring=abs(k_s * (xm - xf)), N=abs(k_c * xf))


def slide_from_N(t, N, Nk, i0=0):
    """Integrate a = g(1 - N/Nk) from index i0 with v = 0 while sliding; stop when v >= 0
    after it went negative (slip arrested). Returns slide (m, positive down)."""
    v = 0.; s = 0.; moving = False
    for i in range(i0, len(t) - 1):
        dt = t[i + 1] - t[i]
        a = -G * (1. - N[i] / Nk)
        if not moving and a >= 0: continue
        moving = True
        v += a * dt
        if v >= 0: break
        s += -v * dt
    return s


def slide_ramp(N0, Nk, t_d, R, N_max=7.5, T=.5, dt=1e-4):
    t = np.arange(0., T, dt)
    N = np.minimum(N0 + R * np.maximum(t - t_d, 0.), N_max)
    return slide_from_N(t, N, Nk)


def ramp_needed(N0, Nk, t_d, s_max=.002, N_max=7.5):
    lo, hi = 1., 1e5
    if slide_ramp(N0, Nk, t_d, hi, N_max) > s_max: return np.inf
    for _ in range(50):
        mid = np.sqrt(lo * hi)
        if slide_ramp(N0, Nk, t_d, mid, N_max) > s_max: lo = mid
        else: hi = mid
    return hi


if __name__ == "__main__":
    from ..manip.model import drive_params
    from .fingers2 import V
    for name in ("pp_tilt", "lead_tilt", "ref"):
        f = V[name]; P = drive_params(f)
        kc = contact_k(5.)
        r = dither_ripple(3., 239., f.k_series, P["mr"], f.tip_mass, kc)
        print(name, "k_s", f.k_series, "m_r", round(P["mr"], 3), "k_c(5N)", round(kc),
              "ripple spring mN", round(r["spring"] * 1e3, 2), "N mN", round(r["N"] * 1e3, 2))
    for Nk in (5.5, 6.0, 6.5, 7.0):
        print("N0 5, Nk", Nk, "R needed (N/s) for 2 mm at t_d 5/20/50 ms:",
              [float(np.round(ramp_needed(5., Nk, td))) for td in (.005, .02, .05)])
