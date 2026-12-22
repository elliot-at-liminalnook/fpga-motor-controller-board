"""What the c1 estimates of topics/QUIETFW.md would give, here and in measurement/score.py, and what the first version of the rule said about a tone.
OUR SIMULATION. SPDX-License-Identifier: MIT
  bin/light python3 -B -m studies.firstjoint.expect        about 30 s, writes expect.json
  bin/light python3 -B -m studies.firstjoint.expect slow   about 50 s, adds what a slow part would change"""
import json, math, sys, tempfile
from pathlib import Path
import numpy as np
from measurement import fmt, score
from . import fake as K, noise as N
H = dict(made_utc='2026-12-22T00:00Z', made_by='simulation', unit_id='x', bus_v=12., control_hz=30000, shunt_ohm=.002)


def main():
    out = {}
    for name, mA in (('QUIETFW low', 14), ('QUIETFW middle', 26), ('QUIETFW high', 48), ('just past the change limit', 85)):
        c = K.make(7, fast=mA); r = N.score(c); b = r['by_gain'][40]
        with tempfile.TemporaryDirectory() as t: p = Path(t) / 'm.csv'; N.csv(H, c, p); m = score.score(fmt.read(p))
        out[name] = dict(fast_ma=mA, equal_ma=[b['equal_low_ma'][0], b['equal_high_ma'][0]], here={j: N.score(c, j)['verdict'] for j in N.LIMITS}, measure_test_4='over' if m['numbers']['band_least_a'] > m['numbers']['limit_a'] else 'not clearly over', measure_target_ma=1e3 * m['numbers']['limit_a'], measure_band_ma=1e3 * m['numbers']['band_a'])
    c = K.make(11, slow=2, fast=6, tone=((137.3, 15.),)); now = N.score(c)['verdict']; real = N.lines
    def first(X, f, P):                                # as in the first version: 50 and 60 Hz families only
        H = np.zeros((2, 2))
        for a in {50. * m for m in range(1, 6)} | {60. * m for m in range(1, 5)}: H += P(X[:, abs(f - a) <= .5]) - (P(X[:, (f >= a - 1.5) & (f < a - .5)]) + P(X[:, (f > a + .5) & (f <= a + 1.5)])) / 2
        return H, 60.
    try: N.lines = first; old = N.score(c)['verdict']
    finally: N.lines = real
    f = Path(__file__).with_name('expect.json'); kept = {k: v for k, v in (json.loads(f.read_text()) if f.exists() else {}).items() if k == 'with_slow_noise'}
    r = dict(label='our simulation', command='bin/light python3 -B -m studies.firstjoint.expect', boards=out, tone_137_hz=dict(first_version=old, now=now), only_fast_noise=dict(fine_below_ma=5 * N.SEEN * N.LIMITS['mix'][0], change_above_ma=9.7 * N.SEEN * N.LIMITS['mix'][1])) | kept; f.write_text(json.dumps(r, indent=1) + '\n'); print(json.dumps(r, indent=1))


def most_slow(fast, job='mix'):
    """By hand: the largest slow noise, in mA per phase, that still gives FINE. (0.89 slow)^2 + (fast^2 + rounding) / 25 = limit^2."""
    q = N.ma_per_code(40, .002)**2 / 12; room = (N.SEEN * N.LIMITS[job][0])**2 - (fast**2 + q) / 25; return math.sqrt(room) / N.SEEN if room > 0 else 0.


def slow(seeds=(21, 22, 23)):
    f = Path(__file__).with_name('expect.json'); r = json.loads(f.read_text()); out = {}
    for fast in (14, 26):
        for s in (0, 1, 2, 3, 4, 6): q = [N.score(K.make(7000 + i, slow=s, fast=fast, gains=(40,), seconds=10.)) for i in seeds]; out[f'{fast} fast, {s} slow'] = dict(said=[x['verdict'] for x in q], equal_high_ma=[x['by_gain'][40]['equal_high_ma'][0] for x in q])
    r['with_slow_noise'] = dict(command='bin/light python3 -B -m studies.firstjoint.expect slow', note='five runs of 10 s at gain 40, three made-up boards each', fine_if_slow_below_ma={str(m): most_slow(m) for m in (14, 20, 26, 27)}, boards=out); f.write_text(json.dumps(r, indent=1) + '\n'); print(json.dumps(r['with_slow_noise'], indent=1))


if __name__ == '__main__': slow() if sys.argv[1:] == ['slow'] else main()
