"""Digitise two published mjbots torque-versus-position plots (blue "stop" trace, drive off).
The plots print their own standard deviation and peak-to-peak, which checks the digitising.
SPDX-License-Identifier: MIT"""
import numpy as np
from paths import RAW

# pixel of two labelled grid lines on each axis, legend box to skip, and the printed statistics
PLOTS = {
    "20200815-pre-fix-torque-ripple.png": dict(x=((169, 0), (829, 60000)), y=((118, .04), (417, -.04)),
                                               legend=(60, 195, 130, 220), sd=.006, pp=.026),
    "20200822-new-torque-ripple.png": dict(x=((205, 0), (854, 60000)), y=((78, .02), (391, -.03)),
                                           legend=(280, 405, 128, 222), sd=.007, pp=.035),
}


def axis(pair):
    (a, u), (b, v) = pair
    return lambda p: u + (np.asarray(p, float) - a) * (v - u) / (b - a)


def trace(image, plot):
    im = image.astype(int)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    blue = (b > 140) & (r < 90) & (g > 80) & (g < 160)
    l = plot["legend"]
    blue[l[0]:l[1], l[2]:l[3]] = False
    cols = np.flatnonzero(blue.any(0))
    rows = np.array([np.flatnonzero(blue[:, c]).mean() for c in cols])
    return axis(plot["x"])(cols) / 65536, axis(plot["y"])(rows)


def orders(turn, torque, top=60, ridge=1e-3):
    """Harmonics per mechanical turn by least squares, since hidden pixels leave gaps."""
    k = np.arange(1, top + 1)
    M = np.c_[np.ones(len(turn)), np.cos(2 * np.pi * np.outer(turn, k)), np.sin(2 * np.pi * np.outer(turn, k))]
    c = np.linalg.solve(M.T @ M + ridge * len(turn) * np.eye(M.shape[1]), M.T @ torque)
    return k, np.hypot(c[1:top + 1], c[top + 1:])


def run():
    from PIL import Image
    out = {}
    for name, p in PLOTS.items():
        x, y = trace(np.asarray(Image.open(RAW / "mjbots" / name).convert("RGB")), p)
        gap = float(np.diff(np.sort(x)).max() * 65536)
        k, a = orders(x, y, 90)
        o = np.argsort(-a)[:8]
        out[name] = dict(columns=len(x), sd_Nm=float(y.std()), pp_Nm=float(np.ptp(y)), printed_sd=p["sd"], printed_pp=p["pp"],
                         widest_gap_counts=gap,
                         # Only the first plot shows its blue trace nearly everywhere. Do not read orders from the second.
                         largest=[] if len(x) < 450 else [dict(order=int(k[j]), mNm=float(1e3 * a[j])) for j in o])
    return out
