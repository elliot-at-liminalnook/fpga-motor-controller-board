"""How often is the verdict wrong? Made-up boards with known answers, each with its own random size of every effect. OUR SIMULATION.
SPDX-License-Identifier: MIT
  studies/firstjoint/rates.sh            three workers of under a minute each, repeated until done (about 10 min), then writes rates.json"""
import json, os, sys, time
from pathlib import Path
import numpy as np
from scipy.stats import beta
from . import fake as K, noise as N
HERE = Path(__file__).resolve().parent; W = HERE.parents[1] / 'build/firstjoint/rates-2'      # -2: the rule as repaired on 2026-12-22. The same made-up boards
U = lambda g, a, b: float(g.uniform(a, b)); L = lambda g, a, b: float(np.exp(g.uniform(np.log(a), np.log(b))))
quiet = lambda g: dict(slow=U(g, .5, 4), fast=U(g, 4, 18)); noisy = lambda g: dict(slow=U(g, 10, 25), fast=U(g, 10, 40))
mains = lambda g: dict(hum=L(g, 2, 30), hum_hz=float(g.choice([50, 60])) + U(g, -.03, .03), hum_shape=tuple(g.normal(0, 1, 3)))
wire = lambda g: dict(loose=L(g, 5, 60)); warm = lambda g: dict(heat=L(g, 20, 200), heat_s=U(g, 100, 600))
common = lambda g: dict(shared=U(g, 5, 40), white_shared=U(g, 5, 40))
CASES = {
    'quiet board': (quiet, 25), 'noisy board': (noisy, 25), 'any board': (lambda g: dict(slow=L(g, .5, 30), fast=L(g, 5, 60)), 40),
    'near the lower limit': (lambda g: dict(slow=U(g, 4.5, 6.5), fast=U(g, 4, 15)), 25), 'near the upper limit': (lambda g: dict(slow=U(g, 8, 10), fast=U(g, 4, 15)), 25),
    'only fast noise': (lambda g: dict(fast=L(g, 14, 95)), 25), 'wander below 10 Hz': (lambda g: dict(slow=L(g, 1, 25), fast=U(g, 4, 18), hz=10.), 25),
    'one phase 2.6 times noisier': (lambda g: dict(slow=L(g, .5, 12), fast=L(g, 5, 30), uneven=(1., 2.6, 1.)), 25),
    'quiet, plus noise shared by all phases': (lambda g: quiet(g) | common(g), 25), 'noisy, plus shared noise': (lambda g: noisy(g) | common(g), 25),
    'quiet, plus mains hum': (lambda g: quiet(g) | mains(g), 25), 'noisy, plus mains hum': (lambda g: noisy(g) | mains(g), 25),
    'quiet, plus a tone that is not mains': (lambda g: quiet(g) | dict(tone=((U(g, 5, 290), L(g, 2, 30)),)), 25), 'noisy, plus such a tone': (lambda g: noisy(g) | dict(tone=((U(g, 5, 290), L(g, 2, 30)),)), 25),
    'quiet, one amplifier dead, converter alive': (lambda g: quiet(g) | dict(numb=int(g.integers(3))), 25), 'noisy, one amplifier dead': (lambda g: noisy(g) | dict(numb=int(g.integers(3))), 25),
    'quiet, plus a loose wire': (lambda g: quiet(g) | wire(g), 25), 'noisy, plus a loose wire': (lambda g: noisy(g) | wire(g), 25),
    'quiet, warming up': (lambda g: quiet(g) | warm(g), 25), 'noisy, warming up': (lambda g: noisy(g) | warm(g), 25),
    'clipped': (lambda g: noisy(g) | dict(clip=float(g.choice([-1, 1])) * U(g, 2020, 2060)), 12), 'dead channel': (lambda g: quiet(g) | dict(dead=int(g.integers(3))), 12)}
BROKEN = ('clipped', 'dead channel')


def one(name, i):
    g = np.random.default_rng([list(CASES).index(name), i, 20261223]); kw = CASES[name][0](g); r = K.verdict(K.make(int(g.integers(2**31)), **kw), only=40); t, e = K.truth(**kw)
    return dict(case=name, i=i, made=kw, truth='UNCLEAR' if name in BROKEN else t, true_ma=e, said=r['verdict'], why=r['why'], found=[r['by_gain'][40]['equal_low_ma'], r['by_gain'][40]['equal_high_ma']] if 'by_gain' in r else None)


def work(limit=45):
    W.mkdir(parents=True, exist_ok=True); t0 = time.time()
    for i in range(60):
        for c, name in enumerate(CASES):
            if i >= CASES[name][1]: continue
            if time.time() - t0 > limit: return 3
            p = W / f'{c}-{i}.json'
            try: os.close(os.open(p, os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
            p.write_text(json.dumps(one(name, i), default=float))
    return 0


def kind(r):
    if r['said'] == r['truth']: return 'right'
    if r['said'] == 'UNCLEAR': return 'unclear though the board is clear'
    return 'too firm' if r['truth'] == 'UNCLEAR' and r['case'] not in BROKEN else 'WRONG'


def table():
    rows = [json.loads(p.read_text()) for p in W.glob('*.json')]; want = sum(n for _, n in CASES.values()); out = {}
    if len(rows) != want: raise SystemExit(f'{len(rows)} of {want} done')
    for name in CASES:
        q = [r for r in rows if r['case'] == name]; out[name] = dict(sessions=len(q), **{k: sum(kind(r) == k for r in q) for k in ('right', 'unclear though the board is clear', 'too firm', 'WRONG')})
    err = [abs(np.log(r['found'][0][0] / r['true_ma']['SHAKE'])) for r in rows if r['found'] and r['case'] in ('quiet board', 'noisy board', 'any board', 'near the lower limit', 'near the upper limit')]
    # A session can only be WRONG if its board has a clear answer. Those are counted apart by direction, and those with a disturbance once more.
    top = lambda q: dict(sessions=len(q), wrong=sum(kind(r) == 'WRONG' for r in q), wrong_at_most_95=float(beta.ppf(.95, sum(kind(r) == 'WRONG' for r in q) + 1, len(q) - sum(kind(r) == 'WRONG' for r in q))) if q else None)
    firm = [r for r in rows if r['truth'] != 'UNCLEAR']; hurt = [r for r in firm if not set(r['made']) <= {'slow', 'fast', 'hz', 'uneven'}]
    bounds = {'clear boards': top(firm), 'quiet board called noisy': top([r for r in firm if r['truth'] == 'FINE AS IS']), 'noisy board called quiet': top([r for r in firm if r['truth'] == 'CHANGE RESISTORS']), 'clear boards with a disturbance': top(hurt),
              'disturbed quiet board called noisy': top([r for r in hurt if r['truth'] == 'FINE AS IS']), 'one kind of disturbance, 25 sessions': 1 - .05**(1 / 25)}
    n, wrong = want, sum(v['WRONG'] for v in out.values()); keep = [{k: r[k] for k in ('case', 'i', 'made', 'truth', 'said', 'true_ma')} for r in rows if kind(r) in ('WRONG', 'too firm')]
    return dict(label='our simulation: made-up recordings, five runs of 20 s at each gain, job mix. Not a measurement', command='studies/firstjoint/rates.sh', sessions=n, wrong=wrong, bounds_95=bounds, middle_size_error=float(np.median(err)), worst_size_error=float(max(err)), cases=out, misses=keep)


if __name__ == '__main__':
    if sys.argv[1:] == ['work']: sys.exit(work())
    t = table(); (HERE / 'rates.json').write_text(json.dumps(t, indent=1, default=float) + '\n'); [print(f"{k:42s}", *[f'{a}: {b}' for a, b in v.items()], sep='  ') for k, v in t['cases'].items()]; print({k: t[k] for k in ('sessions', 'wrong', 'bounds_95', 'middle_size_error', 'worst_size_error')})
