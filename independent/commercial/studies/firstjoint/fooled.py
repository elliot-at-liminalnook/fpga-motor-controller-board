"""Disturbances that the first published rule did not know. Made-up boards with known answers. OUR SIMULATION. SPDX-License-Identifier: MIT
  studies/firstjoint/fooled.sh           three workers side by side, repeated until done, then writes fooled.json

Two groups. `review`: the five recipes with which an independent reviewer fooled the first rule in 48 of 105 sessions. The rule was repaired against these, with other seeds.
`fresh`: recipes written after that repair. Their author had read the rule, so they are no blind test. They still found two holes in 264 sessions, a wide rumble and a lopsided chatter
(fooled_first_draw.json). Both were closed, on other seeds. `last`: recipes written after the second repair. fooled.json is a new draw of all three groups, made once.
The disturbance is not the board's own noise, so the right answer is that of the clean board. Every recipe is laid over a quiet and over a noisy board."""
import json, math, os, sys, time
from pathlib import Path
import numpy as np
from . import fake as K, noise as N, rates as R
HERE = Path(__file__).resolve().parent; W = HERE.parents[1] / 'build/firstjoint/fooled'; FS = K.FS; U, L = R.U, R.L; SHAPE = np.array([1, -.5, -.5])[:, None]; R2 = math.sqrt(2)


def path(g, n, every, kind='line'):                    # a random course: one new value each `every` samples
    v = g.normal(0, 1, n // every + 2); return np.interp(np.arange(n) / every, np.arange(len(v)), np.cumsum(v) if kind == 'walk' else v)
def sine(g, n, f, a): return a * R2 * SHAPE * np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, n)) / FS + U(g, 0, 6))
def wander(g, n, f, a, dev): m = path(g, n, 300, 'walk'); return sine(g, n, f + dev * (m - m.mean()) / m.std(), a)
def rattle(g, n, a, rate, phase=1, duty=.5):           # jumps between two levels; duty: share of time in the upper one
    x = np.zeros((3, n)); up, i, s = [], 0, 0
    while i < n: d = g.exponential(FS / rate * 2 * (duty if s else 1 - duty)); up.append((i, min(n, int(i + d) + 1), s)); i = up[-1][1]; s ^= 1
    for p, q, s in up: x[phase, p:q] = a * (s - .5)
    return x


REVIEW = {'steady tone, 0.3 to 4 Hz': lambda g, n: sine(g, n, L(g, .3, 4), L(g, 2, 30)), 'tone that wanders in pitch': lambda g, n: (lambda f: wander(g, n, f, L(g, 2, 30), f * L(g, .01, .05)))(U(g, 20, 290)),
          'tone of varying strength': lambda g, n: sine(g, n, U(g, 20, 290), L(g, 2, 30)) * path(g, n, 3000), 'contact that chatters all the time': lambda g, n: rattle(g, n, L(g, 5, 60), L(g, 10, 300)), 'steady tone, 0.31 to 14 kHz': lambda g, n: sine(g, n, L(g, 310, 14000), L(g, 2, 200))}
FRESH = {'fan that switches between two speeds': lambda g, n: (lambda f, a: sine(g, n, f * (1 + .15 * (rattle(g, n, 1, L(g, .2, 2))[1] > 0)), a))(U(g, 20, 250), L(g, 2, 30)),
         'square ripple, 0.15 to 20 Hz': lambda g, n: L(g, 2, 30) * SHAPE * np.sign(np.sin(2 * np.pi * L(g, .15, 20) * np.arange(n) / FS + U(g, 0, 6))),
         'lopsided chatter on one phase': lambda g, n: rattle(g, n, L(g, 10, 80), L(g, 10, 600), int(g.integers(3)), U(g, .05, .3)),
         'supply that switches in packets': lambda g, n: sine(g, n, L(g, 2000, 14000), L(g, 20, 300)) * (np.sin(2 * np.pi * L(g, 20, 250) * np.arange(n) / FS) > U(g, -.5, .8)),
         'rain of short spikes': lambda g, n: (lambda a, r: a * SHAPE * g.normal(0, 1, n) * (g.random(n) < r / FS))(L(g, 100, 2000), L(g, 30, 1000)),
         'rumble between 5 and 40 Hz': lambda g, n: (lambda f, w, a: a * SHAPE * hum(g, n, f, w))(U(g, 5, 40), U(g, .5, 5), L(g, 2, 30))}
LAST = {'pitch that slides through each run': lambda g, n: (lambda a, b, s: sine(g, n, a + (b - a) * np.arange(n) / n, s))(L(g, .5, 60), U(g, 80, 290), L(g, 2, 30)), 'three fans at once': lambda g, n: sum(wander(g, n, f, a, .02 * f) for f, a in [(U(g, 10, 290), L(g, 2, 20)) for _ in range(3)]),
        'four bad contacts on one phase': lambda g, n: sum(rattle(g, n, a, q, 2) for a, q in [(L(g, 5, 30), L(g, 5, 300)) for _ in range(4)])}
KINDS = {**{k: ('review', v) for k, v in REVIEW.items()}, **{k: ('fresh', v) for k, v in FRESH.items()}, **{k: ('last', v) for k, v in LAST.items()}}; EACH = 16                     # sessions of each kind; every other board is a noisy one


def hum(g, n, f, w):                                   # noise through a narrow filter: a room or a machine that shakes
    from scipy.signal import lfilter
    r = math.exp(-math.pi * w / FS); x = lfilter([1.], [1, -2 * r * math.cos(2 * math.pi * f / FS), r * r], g.normal(0, 1, n)); return x / x.std()


def make(seed, disturb, slow=2., fast=8., gains=(20, 40), runs=5, seconds=20.):
    """As fake.make, with one more thing laid over it. disturb(g, n) -> (3, n) mA, the same size at both gains."""
    out = K.make(seed, slow=slow, fast=fast, gains=gains, runs=runs, seconds=seconds)
    for gain, z in out.items():
        k = N.ma_per_code(gain, .002); g = np.random.default_rng([seed, gain])
        for r, c in enumerate(z): z[r] = np.clip(np.round(c + g.uniform(-.5, .5, c.shape) + disturb(np.random.default_rng([seed, gain, r]), len(c)).T / k), 0, 4095)
    return out


def fixed(seed, name):
    """The recipe's size, pitch and place are drawn once for the session, its random course anew in every run."""
    f = KINDS[name][1]
    class One:                                         # the first few uniform draws come from the session, everything long from the run
        def __init__(s, g): s.g, s.h = g, np.random.default_rng([seed, 3])
        def uniform(s, *a): return s.h.uniform(*a)
        def integers(s, *a): return s.h.integers(*a)
        def __getattr__(s, k): return getattr(s.g, k)
    return lambda g, n: f(One(g), n)


def one(name, i, stream=2027):
    g = np.random.default_rng([list(KINDS).index(name), i, stream]); kw = (R.quiet if i % 2 == 0 else R.noisy)(g); seed = int(g.integers(2**31)); r = K.verdict(make(seed, fixed(seed, name), **kw), only=40); t, e = K.truth(**kw)
    b = r['by_gain'][40] if 'by_gain' in r else None
    return dict(case=name, i=i, board='quiet' if i % 2 == 0 else 'noisy', made=kw, truth=t, said=r['verdict'], why=r['why'], found=[b['equal_low_ma'], b['equal_high_ma']] if b else None, shape=b and b['shape'], refused=bool(r.get('refused')))


def work(limit=45, stream=2027):
    d = W / str(stream); d.mkdir(parents=True, exist_ok=True); t0 = time.time()
    for i in range(EACH):
        for c, name in enumerate(KINDS):
            if time.time() - t0 > limit: return 3
            p = d / f'{c}-{i}.json'
            try: os.close(os.open(p, os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
            p.write_text(json.dumps(one(name, i, stream), default=float))
    return 0


def table(stream=2027):
    rows = [json.loads(p.read_text()) for p in (W / str(stream)).glob('*.json')]; out = {}
    if len(rows) != EACH * len(KINDS): raise SystemExit(f'{len(rows)} of {EACH * len(KINDS)} done')
    for k in KINDS: q = [r for r in rows if r['case'] == k]; out[k] = dict(group=KINDS[k][0], **{b: {a: sum(R.kind(r) == a for r in q if r['board'] == b) for a in ('right', 'unclear though the board is clear', 'WRONG')} for b in ('quiet', 'noisy')})
    keep = [{k: r[k] for k in ('case', 'i', 'board', 'made', 'truth', 'said', 'found', 'shape')} for r in rows if R.kind(r) == 'WRONG']; return dict(label='our simulation: made-up recordings, five runs of 20 s at each gain, job mix. Not a measurement', command='studies/firstjoint/fooled.sh', stream=stream, sessions=len(rows), wrong=len(keep), cases=out, misses=keep)


if __name__ == '__main__':
    s = int(sys.argv[2]) if len(sys.argv) > 2 else 2027
    if sys.argv[1:2] == ['work']: sys.exit(work(stream=s))
    t = table(s)
    if s == 2027: (HERE / 'fooled.json').write_text(json.dumps(t, indent=1, default=float) + '\n')
    for k, v in t['cases'].items(): print(f"{v['group']:7s}{k:40s}", *[f'{b}: {list(v[b].values())}' for b in ('quiet', 'noisy')], sep='  ')
    print('right, unclear, WRONG.', t['wrong'], 'wrong of', t['sessions'])
