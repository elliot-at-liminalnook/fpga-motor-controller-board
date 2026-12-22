"""Drive voltage error against current, from controller voltage requests at near standstill.
Data: Kozovsky, Zenodo 13889418, healthy runs. SPDX-License-Identifier: MIT"""
import numpy as np
from paths import RAW

LOADS = (0, 5, 10, 15, 20, 25, 30)
FIT, HELD = (0, 5, 15, 25), (10, 20, 30)
PSI = .0117          # V s/rad, accepted paper table I
VDC, RATE = 200., 1e4  # V, table I. Hz, record rate. Carrier rate equal to it is OUR ASSUMPTION
SHAPES = {
    "sign": lambda i, k: np.sign(i),
    "clamp": lambda i, k: np.clip(i / k, -1, 1),
    "tanh": lambda i, k: np.tanh(i / k),
    "atan": lambda i, k: 2 / np.pi * np.arctan(i / k),
}


def star(alpha, beta):
    h = np.sqrt(3) / 2 * beta
    return np.stack([alpha, -alpha / 2 + h, -alpha / 2 - h], -1)


def load(nm, lo=8., hi=30.):
    import scipy.io
    d = scipy.io.loadmat(RAW / "dual3ph-13889418" / f"spd10-5000rpm_flt0z_{nm}NM.mat", squeeze_me=True)
    w = d["Speed_rad_el"].astype(float)
    m = (w > lo) & (w < hi) & (d["Time"] > .5)
    g = lambda k: d[k][m].astype(float)[::7]
    c, s, w = g("SinCos_Electrical_Cos"), g("SinCos_Electrical_Sin"), w[m][::7]
    vd, vq = g("Voltage_SubSys1_d"), g("Voltage_SubSys1_q")
    i = np.stack([g("Currents_SubSys1_" + k) for k in "ABC"], -1)
    return i, star(vd * c - vq * s, vd * s + vq * c), star(-w * s, w * c), g("Currents_SubSys1_q").mean(), vq.mean()


def model(p, shape, i, e):
    """Isolated neutral: only differences between phase errors reach the winding."""
    dv, k, r = p
    q = dv * shape(i, k) if shape else 0 * i
    return q - q.mean(-1, keepdims=True) + r * (i - i.mean(-1, keepdims=True)) + PSI * e


def fit(sets, shape):
    from scipy.optimize import least_squares
    res = lambda p: np.concatenate([(model(p, shape, i, e) - v).ravel() for i, v, e in sets])
    s = least_squares(res, [3., 8., .015], bounds=([0, .05, .0065], [20, 80, .2]))
    return s.x


def rms(p, shape, sets):
    r = np.concatenate([(model(p, shape, i, e) - v).ravel() for i, v, e in sets])
    return float(np.sqrt((r ** 2).mean()))


def run():
    D = {n: load(n) for n in LOADS}
    tr, te = [D[n][:3] for n in FIT], [D[n][:3] for n in HELD]
    out = dict(curve=[dict(load_Nm=n, iq_A=float(D[n][3]), vq_V=float(D[n][4])) for n in LOADS], shapes={})
    for name, f in [("none", None), *SHAPES.items()]:
        p = fit(tr, f)
        out["shapes"][name] = dict(dv_V=p[0] if f else 0., knee_A=p[1] if f else None, R_ohm=p[2],
                                   held_rms_V=rms(p, f, te))
    t = out["shapes"]["tanh"]
    out["equivalent_time_us"] = t["dv_V"] / VDC / RATE * 1e6
    out["slope_at_zero_ohm"] = t["dv_V"] / t["knee_A"]
    out["slope_over_winding_R"] = out["slope_at_zero_ohm"] / .0065
    return out
