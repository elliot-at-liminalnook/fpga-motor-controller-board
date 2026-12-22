"""Torque kept at high current for fitted motors, and a measured flux map.
SPDX-License-Identifier: MIT"""
import numpy as np
from paths import RAW
from u8 import logform

# moteus docs/mpat.html at dfd74db6, lines 2767-2864. Fitted by the maker from its dynamometer.
# kt = 8.3 / Kv is mpat.html line 1796.
MPAT = {"mj5208": (304, 22.5, .02494, .6638), "mad8318": (120, 31.07, .004214, 12.087),
        "be8108": (135, 20.50, .04212, 1.0255)}


def kept(name, amps):
    kv, cut, scale, gain = MPAT[name]
    return float(logform(np.array([float(amps)]), 8.3 / kv, cut, scale, gain)[0] / (8.3 / kv * amps))


def bench_form(I, T):
    """Best torque constant and flux_half_a for bench/plant.hpp:107, T = kt I / (1 + (I / h)^2)."""
    from scipy.optimize import least_squares
    f = lambda p: p[0] * I / (1 + (I / p[1]) ** 2)
    s = least_squares(lambda p: f(p) / T - 1, [T[0] / I[0], 80.], x_scale=[.01, 10]).x
    return dict(kt=float(s[0]), flux_half_a=float(s[1]), worst_pct=float(100 * abs(f(s) / T - 1).max()))


def bench():
    import u8
    s = u8.saturation()
    out = {"u8lite": bench_form(np.array(s["I"]), np.array(s["T"]))}
    I = np.arange(2., 61., 2.)
    for n, (kv, *rest) in MPAT.items():
        if n != "mad8318":                       # no loss to fit
            out[n] = bench_form(I, logform(I, 8.3 / kv, *rest))
    return out


def baldor():
    """5.6 kW Baldor PM synchronous reluctance motor, constant-speed test at 400 rpm (Aalto)."""
    m = np.load(RAW / "motulator" / "baldor_400rpm_map.npz")
    i, p = m["i_s_dq"], m["psi_s_dq"]
    r0 = int(np.argmin(abs(i.real[:, 0])))          # i_d = 0 row
    q, f = i.imag[r0], p.imag[r0]
    o = np.argsort(q)
    q, f = q[o], f[o]
    slope = np.gradient(f, q)
    at = lambda a: float(np.interp(a, q, slope))
    c0 = int(np.argmin(abs(i.imag[0])))
    hot = int(np.argmax(i.imag[0]))
    return dict(grid=list(i.shape), rated_A_peak=8.8 * 2 ** .5,
                Lq_diff_mH=dict(zero=1e3 * at(0), rated=1e3 * at(8.8 * 2 ** .5), max=1e3 * at(q[-1])),
                psi_d_at_id0=dict(iq0=float(p.real[r0, c0]), iq_max=float(p.real[r0, hot]), iq_max_A=float(i.imag[r0, hot])))


def run():
    return dict(kept={n: {str(a): kept(n, a) for a in (20, 30, 40, 50, 57.83, 60)} for n in MPAT}, bench=bench(), baldor=baldor())
