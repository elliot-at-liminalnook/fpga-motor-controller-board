"""Estimate angular torque harmonics from the manufacturer's GL30 graph.

Analysis of numerical observations only. The copyrighted graph is not
redistributed. Render the public original on a light background. This PNG
stores many unrelated colors behind fully transparent pixels.
"""
from io import BytesIO
import argparse
import hashlib
import subprocess

import numpy as np

from ..baseline import save, tab
from ..held import need
from . import EVIDENCE, ROOT, GF
from .reference import rms, rounded

GRAPH = ROOT/"docs/datasheets/revc/force/gl30-cog.png"
URL = "https://www.cubemars.com/images/202611/gl30-kv290-gimbal-motor-cogging-torque-curve-en.png"
SHA = "311fb92cd4c22518d4edb86358cc0041341d94db84d095aedb9d2fa612fa8f5d"
PERIOD = 4096
LAST = 84


def read_chart(fetch=False):
    from PIL import Image
    if fetch and not GRAPH.exists():
        raw = subprocess.run(["curl", "-q", "--proto", "=https", "--fail", "--silent",
                              "--show-error", "--max-time", "60", "--retry", "2",
                              "--max-filesize", "262144", URL], capture_output=True,
                             check=True).stdout
        need(hashlib.sha256(raw).hexdigest() == SHA, "new cogging plot, re-audit axes")
        GRAPH.parent.mkdir(parents=True, exist_ok=True)
        with GRAPH.open("xb") as f:
            f.write(raw)
    need(not GRAPH.is_symlink() and GRAPH.is_file(), "missing cogging plot. Use --fetch once")
    raw = GRAPH.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == SHA, "changed cogging plot")
    with Image.open(BytesIO(raw), formats=["PNG"]) as image:
        need(image.mode == "RGBA" and image.size == (840, 428), "unexpected plot dimensions")
        return np.asarray(image, dtype=float)


def spacings(weight, labels):
    centres = []
    for group in np.split(weight, np.flatnonzero(np.diff(weight > 0))+1):
        if group[0] > 0:
            centres.append(len(group))
    starts = np.flatnonzero(np.diff(np.r_[False, weight > 0].astype(int)) == 1)
    need(len(centres) == len(labels), "scale ticks missing")
    locations = [start+np.average(np.arange(n), weights=weight[start:start+n])
                 for start, n in zip(starts, centres, strict=True)]
    step, zero = np.polyfit(labels, locations, 1)
    need(np.max(abs(step*labels+zero-locations)) < .8, "irregular plot grid")
    return step, zero


def extract(pixels, threshold=16, method="weighted"):
    """Fit plot scale from interior lines. Estimate one turn, no DC load."""
    r, g, b, alpha = np.moveaxis(pixels, 2, 0)
    xv = np.sum(alpha[95:278, :580] > 4, axis=0)
    yv = np.sum(alpha[:270, 54:589] > 4, axis=1)
    xv[:70], yv[:105] = 0, 0
    xs, x0 = spacings(np.where(xv > 130, xv, 0), np.arange(20, 360, 20))
    ys, y0 = spacings(np.where(yv > 320, yv, 0), np.arange(2, -8, -1))
    need(53. < x0 < 54. and 588. < x0+360*xs < 591. and
         145. < y0 < 146. and -16.5 < ys < -16., "unrecognized angular scale")
    # One continuous light cyan trace. The two bottom graph axes are red.
    mask = (alpha > threshold) & (g-r > 70) & (b-r > 70)
    block = np.s_[93:277, 53:591]
    w = mask[block]*alpha[block]
    need(np.min(w.sum(0)) > 0., "missing angular samples")
    rows = np.arange(93, 277)[:, None]
    if method == "weighted":
        y = (w*rows).sum(0)/w.sum(0)
    else:
        need(method == "midline", "unknown trace sampling")
        y = .5*(np.where(w > 0, rows, 900).min(0)+np.where(w > 0, rows, -900).max(0))
    period = xs*360
    x = x0+np.arange(PERIOD)*period/PERIOD
    grid = np.arange(53, 591)
    need(x.min() >= grid[0] and x.max() <= grid[-1], "missing turn")
    f = (np.interp(x, grid, y)-y0)/ys
    scale = dict(px_at_zero=x0, px_per_turn=period, py_at_zero=y0,
                 py_per_mNm=ys, removed_mean_mNm=f.mean())
    return f-f.mean(), scale


def coefficients(f, last=LAST):
    """Real signal at theta is the real part of sum c[k] exp(j k theta)."""
    need(0 < last < len(f)//2 and np.isfinite(f).all(), "spectral fit")
    c = (np.fft.rfft(f)*2./len(f))[:last+1]
    c[0] = 0
    return c


def torque(c, n=PERIOD, d=0):
    """Uniform rotor angles, derivative order d with respect to radians."""
    need(len(c) < n//2, "insufficient angular grid")
    return np.fft.irfft(c*(1j*np.arange(len(c)))**d*n/2, n=n)


def bars(pixels, order):
    r, g, b, alpha = np.moveaxis(pixels, 2, 0)
    x = round(64.7+7.48*order)
    red = (r-g > 120) & (r-b > 120) & (alpha > 26)
    h = np.flatnonzero(red[310:397, x-1:x+2].any(1))
    need(len(h) > 0, "missing harmonic bar")
    return (395.3-310.-h.min())/32.5


def estimate(pixels):
    for method, level in (("weighted", 16), ("weighted", 96), ("midline", 8), ("midline", 96)):
        f, grid = extract(pixels, level, method)
        c = coefficients(f)
        need(np.array_equal(np.argsort(abs(c))[-2:], [28, 14]), "unexpected harmonics")
        error = max(abs(bars(pixels, i)-abs(c[i])) for i in (12, 14, 28, 56))
        if method == "weighted" and level == 16:
            need(error < .11, "primary spectrum not corroborated")
        # The tabulated 8.98 mN m has no explicit peak convention. Check
        # only consistency with a full excursion to within plot resolution.
        need(abs(np.ptp(f)-8.98) < .9, "inspect units before using scale")
        yield rounded(dict(method=method, alpha_above=level, **grid,
                           bar_max_error_mNm=error,
                           bar_check="agrees" if error < .11 else "disagrees",
                           rms_mNm=rms(f),
                           pp_mNm=np.ptp(f), fit_rms_error_mNm=rms(f-torque(c)),
                           fit_pp_mNm=np.ptp(torque(c)), order14_mNm=abs(c[14]),
                           order28_mNm=abs(c[28]), order84_mNm=abs(c[84]),
                           slope_min_mNm_rad=min(torque(c, d=1)),
                           slope_max_mNm_rad=max(torque(c, d=1))))


def simulation_map():
    """Read the small derived spectrum. Units of N m. No chart required."""
    values = np.loadtxt(EVIDENCE/"harmonics.csv", skiprows=1, delimiter=",", usecols=(0, 1, 2, 3))
    need(values.shape == (LAST, 4) and np.array_equal(values[:, 0], np.arange(1, LAST+1)),
         "invalid cogging harmonics")
    c = np.r_[0j, values[:, 1]+1j*values[:, 2]]
    need(np.max(abs(np.abs(c[1:])-values[:, 3])) < 2.e-8 and
         8. < np.ptp(torque(c)) < 10., "cogging coefficients changed")
    return c*1.e-3


def run(record=False, fetch=False):
    pixels = read_chart(fetch)
    f, grid = extract(pixels)
    c = coefficients(f)
    rows = [rounded(dict(order=i, real_mNm=v.real, imag_mNm=v.imag, amplitude_mNm=abs(v),
                         graph_bar_mNm=bars(pixels, i) if i in (12, 14, 28, 56) else None))
            for i, v in enumerate(c) if i]
    stats = list(estimate(pixels))
    save(EVIDENCE/"harmonics.csv", tab(rows), record)
    save(EVIDENCE/"digitization.csv", tab(stats), record)
    need(np.max(abs(simulation_map()*1.e3-c)) < 1.e-8, "torque scale")
    print(stats[0])
    print("35 mm lever, direct peak-to-peak gf", np.ptp(torque(c))/.035e3/GF)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true")
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    run(args.record, args.fetch)
