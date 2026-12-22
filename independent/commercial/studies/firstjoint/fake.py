"""Made-up c1 recordings with known answers. OUR SIMULATION. SPDX-License-Identifier: MIT

truth() works the right answer out from the recipe alone, never from the samples. Noise that would exist on the bench but not in
a finger (hum, a loose wire) is left out of the truth: a firm answer that contradicts the clean board is then a wrong verdict."""
import math
import numpy as np
from . import noise as N
FS = 30000.


def make(seed, slow=0., fast=6., hz=100., shared=0., white_shared=0., uneven=(1., 1., 1.), hum=0., hum_hz=60., hum_shape=(1., -.5, -.5), heat=0., heat_s=300., loose=0., clip=None, dead=None, numb=None, tone=(), before=0., gains=(20, 40), runs=5, seconds=20., shunt=.002):
    """mA RMS per phase AT GAIN 40, except heat (mA the zero would move if warmed for ever), loose (mA of each jump) and tone ((Hz, mA), ...).
    slow: wander with a corner at hz. shared: slow noise common to all phases. before: share of the noise power that enters before the amplifier,
    which has the same mA at both gains. The rest has the same size in codes, so twice the mA at gain 20."""
    g = np.random.default_rng(seed); n = int(seconds * FS); t = np.arange(n) / FS; out = {}; start = 0.; way = g.normal(0, 1, 3)
    from scipy.signal import lfilter
    e = math.exp(-2 * math.pi * hz / FS)
    def wander(rms): return lfilter([math.sqrt(1 - e * e)], [1, -e], g.normal(0, 1, n), zi=[e * g.normal()])[0] * rms
    for gain in gains:
        k = N.ma_per_code(gain, shunt); up = math.sqrt(before + (1 - before) * (40 / gain)**2); out[gain] = []
        for _ in range(runs):
            x = np.array([(wander(slow) if slow else 0.) * u + g.normal(0, fast, n) * u for u in uneven]) * up
            if shared: x += wander(shared) * up
            if white_shared: x += g.normal(0, white_shared, n) * up
            if hum: x += hum * math.sqrt(2) * np.outer(hum_shape, np.sin(2 * np.pi * hum_hz * t + g.uniform(0, 6)))
            for f, a in tone: x += a * math.sqrt(2) * np.outer((1, -.5, -.5), np.sin(2 * np.pi * f * t))
            if heat: x += np.outer(way, heat * (1 - np.exp(-(start + t) / heat_s)))
            if loose:                                    # one phase jumps between two levels, about eight times in 20 s, and rattles while it moves
                edge = np.sort(g.uniform(0, seconds, g.poisson(.4 * seconds) + 2)); state = np.searchsorted(edge, t) % 2; x[1] += loose * (state - .5)
                for a in edge: i = int(a * FS); m = min(900, n - i); x[1, i:i + m] += loose * g.normal(0, 1, m)
            c = 2048 + g.uniform(-15, 15, 3)[:, None] * gain / 20 + x / k
            if clip: c = np.clip(c + clip, 0, 4095)
            c = np.clip(np.round(c), 0, 4095)
            if dead is not None: c[dead] = 2047.
            if numb is not None: c[numb] = np.round(2047.3 + g.normal(0, .7, n))        # the amplifier is dead, the converter still has its own 0.7 code
            out[gain].append(c.T); start += seconds + 5
    return out


def truth(job='mix', slow=0., fast=6., hz=100., uneven=(1., 1., 1.), gains=(20, 40), **_):
    """Right answer for gain 40, by hand. Rounding to whole codes adds 1/sqrt(12) code, new at each reading."""
    below = slow**2 * 2 / math.pi * math.atan(300 / hz); above = slow**2 - below + fast**2; q = (N.ma_per_code(40, .002)**2) / 12
    M = lambda p: N.CLARKE @ np.diag(np.array(uneven)**2 * p) @ N.CLARKE.T * 1.5
    e = {k: math.sqrt(np.linalg.eigvalsh(M(below) + w * w * (M(above) + np.eye(2) * q))[-1]) for k, w in N.WEIGHT.items()}; lo, hi = (N.SEEN * x for x in N.LIMITS[job])
    return ('FINE AS IS' if e['SHOWDOWN'] < lo else 'CHANGE RESISTORS' if e['SHAKE'] > hi else 'UNCLEAR'), e


def verdict(codes, job='mix', only=None):
    """only: score this gain alone. The verdict is that of the highest gain, so {40} gives the same answer in half the time."""
    h = dict(control_hz=FS); why = [w for runs in codes.values() for c in runs for w in N.bad(c, 0, h, len(c) / FS)]
    return dict(verdict='UNCLEAR', why=why, refused=True) if why else N.score({g: c for g, c in codes.items() if only in (None, g)}, job)
