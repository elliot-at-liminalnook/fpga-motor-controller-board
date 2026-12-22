#!/usr/bin/env python3
"""Read the vendor's published noise plot back into numbers. SPDX-License-Identifier: MIT

    bin/light python3 -I external/drives/digitize.py        # writes external/drives/noise.json

Source: J. Pieper, "STM32G4 ADC performance part 2", mjbots blog, 2023-07-24.
Plot: standard deviation of each current converter channel against its mean
code, 30 kHz sampling, one moteus r4.11 and one moteus n1. The plot is a
1024 x 396 picture, so one pixel is 0.1 code: trust +/-0.15 code, not more.
Class: published measurement (vendor instrumented, one board of each type).
"""
import hashlib, json, math
from pathlib import Path
import numpy as np
from PIL import Image

TOP = Path(__file__).resolve().parents[2]
IMG = TOP / 'data/raw/drives/mjbots/img/adc2-2023-06-06-135611_1822x705.png'
INK = {'ch0': (31, 119, 180), 'ch1': (255, 127, 14), 'ch2': (44, 160, 44)}   # matplotlib default cycle
# panel: y ticks (rough row: value), x ticks (rough column: value), plotting box, legend box, marker columns
PANELS = {
    'r4.11': dict(yx=59, y={297: 6, 317: 4, 337.5: 2, 358: 0}, x={135: 2000, 258: 2040, 318: 2060, 380: 2080, 440: 2100}, box=(64, 294, 461, 360), legend=(385, 296, 460, 334), mark=(203,)),
    'n1': dict(yx=580, y={317: 4, 337.5: 2, 357: 0}, x={608: 1980, 658: 2000, 708: 2020, 757: 2040, 807: 2060, 857: 2080, 906: 2100, 956: 2120}, box=(585, 294, 995, 360), legend=(586, 296, 659, 334), mark=(712, 713)),
}
A_PER_CODE = 3.3 / 4096 / (.0005 * 20)   # 0.5 mohm shunt, gain 20 (adapters/moteus/characterise.py:19)


def centroid(dark, at, half=2):
    i = np.arange(int(round(at)) - half, int(round(at)) + half + 1)
    w = np.clip(dark[i] - dark[i].min(), 0, None)
    return float((w * i).sum() / w.sum())


def axes(a, p):
    dark = 765 - a.sum(2)
    cols = dark[:, p['yx'] - 1:p['yx'] + 1].sum(1).astype(float)
    y = np.array([[centroid(cols, r), v] for r, v in p['y'].items()])
    rows = dark[363:365, :].sum(0).astype(float)
    x = np.array([[centroid(rows, c), v] for c, v in p['x'].items()])
    fy, fx = np.polyfit(y[:, 0], y[:, 1], 1), np.polyfit(x[:, 0], x[:, 1], 1)
    return fx, fy, float(abs(np.polyval(fy, y[:, 0]) - y[:, 1]).max()), float(abs(np.polyval(fx, x[:, 0]) - x[:, 1]).max())


def trace(a, p, ink, fx, fy):
    """Ink-weighted centre of one colour in each pixel column; hidden or crossed columns drop out."""
    x0, y0, x1, y1 = p['box']; out = []
    ink = np.array(ink, float); d = 255 - ink
    for c in range(x0, x1):
        if any(abs(c - m) <= 1 for m in p['mark']):
            continue
        px = 255. - a[y0:y1, c].astype(float)
        amount = px @ d / (d @ d)                       # how much of this ink explains the pixel
        off = np.linalg.norm(px - amount[:, None] * d, axis=1)
        w = np.where((amount > .25) & (off < 45), amount, 0)
        if p['legend'][0] <= c <= p['legend'][2]:
            w[:p['legend'][3] - y0 + 1] = 0
        if w.sum() > .4:
            r = y0 + float((w * np.arange(y1 - y0)).sum() / w.sum())
            out.append((float(np.polyval(fx, c)), float(np.polyval(fy, r))))
    return np.array(out)


def project(s):
    """Three phase deviations (codes) -> q-axis deviation averaged over angle, and the equal-phase equivalent."""
    ms = sum(x * x for x in s) / 3
    q = math.sqrt(2 / 3 * ms)
    # band_ma: 10-100 Hz share at 20 kHz control IF the noise is white (estimate; the plot shows it is not flat)
    return dict(q_codes=q, equal_phase_codes=math.sqrt(ms), band_ma_if_white=1e3 * A_PER_CODE * q * math.sqrt(90 / 1e4))


def main():
    raw = IMG.read_bytes(); a = np.asarray(Image.open(IMG).convert('RGB')).astype(int)
    out = {'class': 'published measurement (vendor instrumented); digitized by us', 'source': 'https://blog.mjbots.com/2023/07/24/stm32g4-adc-performance-part-2/',
           'image_sha256': hashlib.sha256(raw).hexdigest(), 'resolution_codes': .15, 'amps_per_code_gain20_0m5': A_PER_CODE, 'boards': {}}
    # codes at which each channel sits with zero motor current: centre of each cross in the plot
    zero = {'r4.11': {'ch0': 2025.5, 'ch1': 2038.5, 'ch2': 2058.5}, 'n1': {'ch0': 2036.7, 'ch1': 2037.3, 'ch2': 2070.5}}
    for b, p in PANELS.items():
        fx, fy, ey, ex = axes(a, p); d = {'axis_fit_worst_codes': ey, 'axis_fit_worst_counts': ex}
        for ch, ink in INK.items():
            t = trace(a, p, ink, fx, fy); quiet = t[(t[:, 0] < 2028)]
            z = zero[b][ch]; near = t[abs(t[:, 0] - z) < 6]      # the cross itself hides the line, so take the neighbourhood
            hump = t[(t[:, 0] > 2030) & (t[:, 0] < 2062)]
            d[ch] = dict(columns=len(t), quiet=float(np.median(quiet[:, 1])), hump=float(np.percentile(hump[:, 1], 97)), zero_code=z, at_zero=float(np.median(near[:, 1])))
        for k in ('quiet', 'at_zero'):
            s = project([d[c][k] for c in INK]); d[k] = {**s, 'q_ma': 1e3 * A_PER_CODE * s['q_codes'], 'equal_phase_ma': 1e3 * A_PER_CODE * s['equal_phase_codes']}
        out['boards'][b] = d
    (TOP / 'external/drives/noise.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
