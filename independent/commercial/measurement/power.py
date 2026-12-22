"""Sample sizes and error rates of the planned tests. OUR SIMULATION on synthetic recordings. SPDX-License-Identifier: MIT

    bin/light python3 -B -m measurement.power noise       (one test at a time, each under a minute; rewrites its part of power.json)
"""
from pathlib import Path
import json, math, sys
import numpy as np
from scipy import stats
from scipy.optimize import brentq
from . import synth, score as S

HERE = Path(__file__).resolve().parent; A = S.A
EDGE_N1 = .010 / math.sqrt(2 / 3 * 90 / 10000)                   # phase noise that puts exactly 10 mA in the band at 20 kHz
EDGE_FR = 3.12 * .4 * .02                                        # friction left over that sits exactly on the limit, N.m
EDGE_P = .0022 * (12**2 - 5.4**2) / 2 / (S.LIMITS['cut']['stop_s'] - .0005)       # load that needs just the time allowed, W. 0.5 ms is the synthetic current's own fall
# test: (verdict judged, size keyword, sizes tried, {case: (generator settings, verdict wanted or None at the limit)})
CASES = {
    'noise': ('noise', 'enables', (6, 10), {'good: 0.6 converter steps': ({}, 'PASS'), 'at the limit': (dict(phase_a=EDGE_N1), None), 'bad: 0.36 A per phase': (dict(phase_a=.36), 'FAIL'), 'bad: quiet but 15 mA of mains hum': (dict(hum_a=.015), 'FAIL')}),
    'friction': ('hidden', 'cycles', (3, 6), {'good: 0.10 N.m left': ({}, 'PASS'), 'at the limit': (dict(left_nm=EDGE_FR), None), 'bad: 0.008 N.m left': (dict(left_nm=.008), 'FAIL')}),
    'torque': ('linear', 'sweeps', (3, 5, 8), {'good: 1% lost': (dict(loss=.01), 'PASS'), 'at the limit': (dict(loss=.036), None), 'bad: 10% lost': (dict(loss=.10), 'FAIL'), 'bad: 10% lost, other curve': (dict(loss=.10, shape=2.), 'FAIL')}),
    'steps': ('drive_ok', 'hold', (1., 2.), {'good: 50 mA arrives': ({}, 'PASS'), 'gears hide it': (dict(gear_gain=.3), 'PASS'), 'at the limit': (dict(drive_gain=.8), None), 'bad: drive gives 55%': (dict(drive_gain=.55), 'FAIL')}),
    'touch': ('works', 'trials', (40, 80), {'good: 95% succeed': ({}, 'PASS'), 'at the limit': (dict(good=.75), None), 'bad: 50% succeed': (dict(good=.5), 'FAIL')}),
    'touch, worse on purpose': ('insensitive', 'trials', (40, 80), {'no effect': (dict(good=.98), 'PASS'), 'at the limit': (dict(good=.98, extra=.005), None), 'clear effect, 15 mN': (dict(good=.98, extra=.015), 'FAIL'), 'shakes by 0.1 N': (dict(good=.98, shake=.1), 'FAIL')}),
    'latency': ('fast', 'blocks', (6, 12), {'good: 0.1% late': ({}, 'PASS'), 'at the limit': (dict(late=.01), None), 'bad: 3% late': (dict(late=.03), 'FAIL'), 'bad: 1.8 s stall once a minute': (dict(stalls=1 / 60, stall_s=1.8), 'FAIL')}),
    'latency, from a touch': ('reaction', 'touches', (100, 200), {'good: always in time': ({}, 'PASS'), 'at the limit': (dict(slow_touch=.05), None), 'bad: 20% too slow': (dict(slow_touch=.2), 'FAIL')}),
    'cut': ('stops', 'each', (3, 6), {'good: 12 W load': ({}, 'PASS'), 'at the limit': (dict(P=EDGE_P), None), 'bad: 6 W load': (dict(P=6.), 'FAIL')}),
    'cut, returned energy': ('contained', 'each', (3, 6), {'good: 5% returned': ({}, 'PASS'), 'at the limit': (dict(back=.10), None), 'bad: 40% returned': (dict(back=.4), 'FAIL')}),
    'freeze': ('frozen', 'each', (3, 10), {'good: 20 us': ({}, 'PASS'), 'bad: keeps driving': (dict(frozen_delay=1.), 'FAIL')}),
    'heat': ('cool', 'runs', (3, 4), {'good: ends at 45 C': ({}, 'PASS'), 'at the limit': (dict(final=50.), None), 'bad: ends at 60 C': (dict(final=60.), 'FAIL')}),
}
SESSIONS = {'noise': 40, 'latency': 40, 'latency, from a touch': 40, 'touch': 50, 'touch, worse on purpose': 40}      # these make large recordings. The rest use 100
PLANNED = {k: c[2][-1] for k, c in CASES.items()} | {'touch': 40, 'touch, worse on purpose': 40}      # 80 is touch after its one extension


def rates(name, size, settings, n, seed=10_000):
    q, key, _, _ = CASES[name]; make = synth.MAKE[name.split(',')[0]]; got = []
    for k in range(n): got.append(S.score(make(seed=seed + k, **{key: size}, **settings))['verdicts'][q])
    return {v: got.count(v) / n for v in ('PASS', 'FAIL', 'UNCLEAR', 'INVALID')}


def two_looks(n, p, looks):
    """Exact chance that a true share p passes 'at least 75%', with at most one extension from n to 2n trials taken only when unclear."""
    x = np.arange(n + 1); q = stats.binom.pmf(x, n, p); v = np.array([S.above(*S.share(int(k), n), .75) for k in x]); hit = q[v == 'PASS'].sum()
    if looks == 2:
        need = min(k for k in range(2 * n + 1) if S.share(k, 2 * n)[0] >= .75); hit += sum(q[k] * stats.binom.sf(need - k - 1, n, p) for k in x[v == 'UNCLEAR'])
    return float(hit)


def hand():
    """Closed-form checks that do not use the simulation."""
    q = lambda phase, ctl: phase * math.sqrt(2 / 3) * math.sqrt(90 / (ctl / 2))
    right = brentq(lambda p: stats.binom.sf(28, 30, p) - .9, .5, 1 - 1e-9)                      # chance each sign must have so that 29 of 30 is met 90% of the time
    spread = .005 / stats.norm.ppf(right)                                                       # allowed scatter of one 5 mA difference between two 0.1 s means
    sig = lambda ctl: spread / math.sqrt(2) * math.sqrt(ctl * .1) / math.sqrt(2 / 3)            # back to one phase reading
    pairs = lambda n: int(min(k for k in range(n + 1) if S.share(k, n)[0] >= .75)); t = {'n1': (20000, .0806, .010), 'x1': (15000, .0806, .010), 'c1': (30000, .0201, .001)}
    return {
        'band noise from 0.36 A per phase, mA': {k: 1000 * q(.36, v[0]) for k, v in t.items()},
        'phase noise that just passes the band limit, converter steps': {k: v[2] / q(1, v[0]) / v[1] for k, v in t.items()},
        'phase noise at which 29 of 30 signs of a 5 mA step are right 90% of the time, converter steps': {k: sig(v[0]) / v[1] for k, v in t.items()},
        'latency: hours watched, and longest average gap between stalls that this rules out at 97.5%': [1, -1 / math.log(A)],
        'latency from a touch: most late answers allowed in 200': int(max(k for k in range(50) if S.share(k, 200)[1] <= .05)),
        'touch: fewest successes that pass, first look of 40 and extension to 80': [pairs(40), pairs(80)],
        'touch: chance to pass with 40 when 95% succeed': float(stats.binom.sf(pairs(40) - 1, 40, .95)),
        'touch: chance of a wrong pass exactly on the limit, one look and both looks': [two_looks(40, .75, 1), two_looks(40, .75, 2)],
        'touch: gear friction of 0.37 N.m at a 0.3 m arm, N': .37 / .3,
        'cut: lightest load that stops within the limit, 2.2 mF from 12 V to 5.4 V, W': .0022 * (12**2 - 5.4**2) / 2 / S.LIMITS['cut']['stop_s'],
        'cut: run-on at 1, 6 and 12 W, ms': [1000 * .0022 * (12**2 - 5.4**2) / 2 / p for p in (1, 6, 12)],
        'energy room of 2.2 mF up to 30 V, from 12 and 24 V, J': [.5 * .0022 * (900 - v * v) for v in (12, 24)],
        'units: share of all units that could still be bad after 1, 2, 5 good ones': [1 - .05**(1 / n) for n in (1, 2, 5)],
    }


if __name__ == '__main__':
    f = HERE / 'power.json'; old = json.loads(f.read_text()) if f.exists() else {}
    for name in sys.argv[1:] or ['hand']:
        if name == 'hand': old['hand'] = hand(); continue
        n = SESSIONS.get(name, 100); old[name] = {'trials_per_cell': n, 'size_is': CASES[name][1], 'cells': {c: {str(z): rates(name, z, s, n) for z in CASES[name][2]} for c, (s, _) in CASES[name][3].items()}}
        for c, r in old[name]['cells'].items(): print(name, '|', c, {z: {k: v for k, v in x.items() if v} for z, x in r.items()})
    old['_about'] = 'OUR SIMULATION on synthetic recordings, not measurements. Share of the synthetic sessions that got each verdict. Made by measurement/power.py.'
    f.write_text(json.dumps(old, indent=1, sort_keys=True) + '\n')
    if sys.argv[1:] in ([], ['hand']): print(json.dumps(old['hand'], indent=1))
