"""Runs added after an independent review: new units, other kinds of slow noise, new settings for each, late commands, and a
force loop on the custom board. SPDX-License-Identifier: MIT. From the repository root, PYTHONPATH=. :
  studies/showdown/workers.sh N independent.commercial.studies.showdown.extra work [seconds]     until "nothing left"
  bin/light python3 -B -m independent.commercial.studies.showdown.extra save                     writes extra.json
Settings are searched on units of the stream `retune` and reported once on 45 units per finger of the stream `check`. No earlier run used
either. Every search has the same steps: all published settings for that finger and job, 60 random settings of the FINGERS law and 90 of the
TASKS law on 2 units, the best 30 on 8 more, 30 small changes of the best 5 on the same 8, and the best 5 of all on 15 more."""
import hashlib, json, sys
import numpy as np
from independent.commercial.studies.showdown import show as S, tune as U

DIR = S.OUT / 'extra'; OUT = S.HERE / 'extra.json'; UNITS = 45; CHUNK = 15; HZ = (10, 100, 1000); LEVELS = (.6, 1., 1.5)
MIXED = list(S.JOBS); BARE = [j + '@bare' for j in U.BARE]; FINE = ['gram@bare', 'stair@bare']      # the wave passes nearly always, so it keeps its published settings, except with late commands, which hurt it most
LAGS = S.HERE / 'delays.json'; ONBOARD = .1


def pub(d, kind, code): return ['published', d, [kind, code] if kind else None]
def runs():
    """name: (drive, jobs, loop in ms, noise, other parameters, where the settings come from)"""
    out = {}
    def add(name, d, jobs, noise, law, loop=.25, **o): out[name] = (d, jobs, loop, noise, o, law)
    for b, J in (('five', MIXED), ('bare', BARE)):
        for c in LEVELS: add(f'{b} moteus slow {c:g}', 'moteus', J, dict(slow=c), pub('moteus', 'slow', c)); add(f'{b} moteus slow {c:g} half shared', 'moteus', J, dict(slow=c, common=.5), pub('moteus', 'slow', c))
        for c in (1., 2.1): add(f'{b} moteus slow {c:g} all shared', 'moteus', J, dict(slow=c, common=1), pub('moteus', 'slow', c))
        for c in (.6, 2.1): add(f'{b} reve slow {c:g}', 'reve', J, dict(slow=c), pub('reve', 'slow', c))
        for c in (.6, 2.1, 4.7): add(f'{b} moteus fast {c:g}', 'moteus', J, dict(fast=c), pub('moteus', 'fast', c))
        add(f'{b} reve fast 0.6', 'reve', J, dict(fast=.6), pub('reve', 'fast', .6))
        add(f'{b} moteus fast 9.4 new settings', 'moteus', J, dict(fast=9.4), ['searched', 'moteus', dict(fast=9.4), .25])
        # Why does moteus lead a little at equal milliamps? One set of settings for both, then the damping of the TASKS law moved.
        L = pub('moteus', 'slow', 1.)
        for n in (0, 1): add(f'{b} same settings moteus damping {"in drive" if n else "in helper"}', 'moteus', J, dict(slow=1.), L, native=n); add(f'{b} same settings reve damping {"in drive" if n else "in helper"}', 'reve', J, dict(slow=S.APC["moteus"] / S.APC["reve"]), L, native=n)
        if LAGS.exists():
            for k in json.loads(LAGS.read_text())['lists']: add(f'{b} moteus late {k}', 'moteus', J, dict(fast=.6), pub('moteus', 'fast', .6), lags=k)
            for k, n in (('fast 0.6', dict(fast=.6)), ('slow 1', dict(slow=1.))): add(f'{b} moteus at 20 kHz {k}', 'moteus', J, n, pub('moteus', *next(iter(n.items()))), pwm=20000)
            for k in ('stock, 20 kHz', 'full image, 20 kHz'): add(f'{b} moteus at 20 kHz late {k}', 'moteus', J, dict(fast=.6), pub('moteus', 'fast', .6), lags=k, pwm=20000)
            if b == 'bare':
                for k in ('stock, 30 kHz', 'stock, 20 kHz', 'full image, 25 kHz', 'full image, 20 kHz'):
                    law = ['searched', 'moteus', dict(fast=.6), .25, k]; add(f'bare moteus late {k} new settings', 'moteus', BARE, dict(fast=.6), law, lags=k)
                    if '20 kHz' in k: add(f'bare moteus at 20 kHz late {k} new settings', 'moteus', BARE, dict(fast=.6), [*law, 20000], lags=k, pwm=20000)
                add('bare moteus at 20 kHz slow 1 new settings', 'moteus', BARE, dict(slow=1.), ['searched', 'moteus', dict(slow=1.), .25, None, 20000], pwm=20000)
        for l in (.25, ONBOARD):
            law = ['searched', 'perfect', {}, l]; add(f'{b} perfect loop {l:g}', 'perfect', J, {}, law, l); add(f'{b} reve loop {l:g}', 'reve', J, dict(fast=.6), law, l)
        add(f'{b} moteus loop 0.25', 'moteus', J, dict(fast=.6), ['searched', 'perfect', {}, .25])
    for hz in HZ:
        for c in LEVELS:
            n = dict(slow=c, slow_hz=hz); add(f'bare moteus slow {c:g} at {hz} Hz new settings', 'moteus', BARE, n, ['searched', 'moteus', n, .25])
            if hz != 100: add(f'bare moteus slow {c:g} at {hz} Hz', 'moteus', BARE, n, pub('moteus', 'slow', c))
        if hz != 100: add(f'bare reve slow 0.6 at {hz} Hz', 'reve', BARE, dict(slow=.6, slow_hz=hz), pub('reve', 'slow', .6))
    for c in LEVELS[:2]: add(f'bare moteus pink {c:g} new settings', 'moteus', BARE, dict(pink=c), ['searched', 'moteus', dict(pink=c), .25]); add(f'bare moteus pink {c:g}', 'moteus', BARE, dict(pink=c), pub('moteus', 'slow', c))
    add('bare reve pink 0.6', 'reve', BARE, dict(pink=.6), pub('reve', 'slow', .6)); return out


def set_rate(hz):
    """0 is moteus c1's own 30 kHz. At 20 kHz stock firmware may put a voltage out half a period early (25 us); this simulator always waits the whole period, 50 us, as the full image must."""
    l = S.L('moteus'); assert l.set_opt(b'pwm_hz', float(hz)) == 0 and l.set_opt(b'latch_halves', 2. if hz else 0.) == 0
def lists(k): return json.loads(LAGS.read_text())['lists'][k] if k else []
def grade(drive, finger, job, law, units, loop, noise): r = [S.trial(drive, finger, 'retune', k, j, law, loop, noise) for i in units for j, k in [U.bare(job, i)]]; return -sum(a for a, _ in r), float(np.mean([min(b, 5) for _, b in r]))
def published(finger, job): return list({json.dumps(r['law'], sort_keys=True): r['law'] for r in PUB.values() if r['cell'][3] == finger and r['cell'][4] == job}.values())
def search(c):
    drive, noise, loop, finger, job = c[:5]; S.L(drive); S.set_lags(lists(c[5] if len(c) > 5 else None)); drive == 'moteus' and set_rate(c[6] if len(c) > 6 else 0); r = np.random.default_rng(int(hashlib.sha256(json.dumps([loop, finger, job, 'extra']).encode()).hexdigest()[:8], 16)); g = lambda x, u: grade(drive, finger, job, x, u, loop, noise)
    plus = lambda a, b, n, m: (a[0] + b[0], (a[1] * n + b[1] * m) / (n + m)); key = lambda z: z[:2]
    p = sorted([(g(x, (1, 3)), k, x) for k, x in enumerate(published(finger, job) + U.draw(r, 60, 0) + U.draw(r, 90, 1))], key=key)[:30]
    p = sorted([(plus(z, g(x, range(4, 12)), 2, 8), k, x) for z, k, x in p], key=key); p += [(plus(g(y, (1, 3)), g(y, range(4, 12)), 2, 8), 1000 + 10 * a + b, y) for a, z in enumerate(p[:5]) for b in range(6) for y in [U.nudge(r, z[2], .3)]]
    p = sorted([(g(x, range(12, 27)), k, x) for _, k, x in sorted(p, key=key)[:5]], key=key); S.set_lags([]); drive == 'moteus' and set_rate(0); return dict(cell=c, law=p[0][2], passed=-p[0][0][0], of=15)


def searches():
    out = {}
    for d, J, l, n, o, law in runs().values():
        if law[0] == 'searched':
            for f in S.FINGERS:
                for j in J:
                    if j != 'wave@bare' or 9.4 in law[2].values() or law[1] == 'perfect' or len(law) > 4: c = [*law[1:4], f, j, *law[4:]]; out[json.dumps(c)] = c
    return list(out.values())
def law_of(src, finger, job, loop, noise):
    if src[0] == 'published': return PUB[json.dumps([src[1], src[2], .25, finger, job])]['law']
    c = [*src[1:4], finger, job, *src[4:]]; p = spot(c); have = json.dumps(c) in STORED if STORED else p.exists()
    if job == 'wave@bare' and len(src) < 5 and not have: return PUB[json.dumps(['moteus', ['fast', .6] if 'fast' in noise else ['slow', noise.get('slow', noise.get('pink'))], .25, finger, job])]['law']
    return (STORED[json.dumps(c)] if STORED else json.loads(p.read_text()))['law']


def scores(): return [[n, f, j, k] for n, r in runs().items() for f in S.FINGERS for j in r[1] for k in range(0, UNITS, CHUNK)]
def score(z):
    n, f, j, k = z; d, _, loop, noise, over, src = RUNS[n]; over = dict(over); lags = over.pop('lags', None); pwm = over.pop('pwm', 0); law = law_of(src, f, j, loop, noise); S.L(d); S.set_lags(lists(lags)); d == 'moteus' and set_rate(pwm)
    try: r = [S.trial(d, f, 'check', i, job, law, loop, noise, **over) for q in range(k, k + CHUNK) for job, i in [U.bare(j, q)]]
    finally: S.set_lags([]); d == 'moteus' and set_rate(0)
    return dict(cell=z, law=law, ok=[int(a) for a, _ in r])


PUB, RUNS, STORED = {}, {}, {}
def spot(c): return DIR / (hashlib.sha256(json.dumps([c, list(RUNS[c[0]][2:]) + ([LAGS.read_text()] if 'lags' in RUNS[c[0]][4] else [])] if c[0] in RUNS else c).encode()).hexdigest()[:16] + '.json')
def ready(stored=False):
    """stored: take searched settings from the tracked extra.json, so a fresh copy can repeat a run. Never while searching: there each score must
    wait for its own search in build/, or it would use old settings, the fault of 2026-12-22."""
    PUB.update(U.load()); RUNS.update(runs()); assert not any(' ' not in n for n in RUNS); STORED.clear()
    if stored: STORED.update({json.dumps(r['cell']): r for r in json.loads(OUT.read_text())['searches']})
    else: DIR.mkdir(parents=True, exist_ok=True)


def table(rows):
    """{run: [finger, job, unit] of passes}, jobs in the order of the full list, absent ones not a number"""
    out = {}
    for n, r in rows.items():
        a = out[n] = np.full((3, len(S.JOBS), UNITS), np.nan)
        for k, v in r['ok'].items(): f, j = k.split(' '); a[list(S.FINGERS).index(f), list(S.JOBS).index(j.split('@')[0])] = [int(c) for c in v]
    return out


if __name__ == '__main__':
    ready(); a = sys.argv[1:] or ['status']
    if a[0] == 'work':
        import time; B = float(a[1]) if len(a) > 1 else 50.; t = time.time(); print('nothing left' if U.share(searches(), spot, search, B) and U.share(scores(), spot, score, B - time.time() + t) else 'more left')
    A, B = searches(), scores(); print(sum(spot(c).exists() for c in A), 'of', len(A), 'searches,', sum(spot(c).exists() for c in B), 'of', len(B), 'score blocks')
    if a[0] == 'save':
        rows = {}
        for n, f, j, k in B:
            q = json.loads(spot([n, f, j, k]).read_text()); assert 'law' not in q or q['law'] == law_of(RUNS[n][5], f, j, RUNS[n][2], RUNS[n][3]), f'{n} {f} {j}: scored with settings that a later search replaced'
            rows.setdefault(n, dict(drive=RUNS[n][0], loop=RUNS[n][2], noise=RUNS[n][3], other=RUNS[n][4], settings=RUNS[n][5], ok={}))['ok'].setdefault(f'{f} {j}', []).extend(json.loads(spot([n, f, j, k]).read_text())['ok'])
        for r in rows.values(): r['ok'] = {k: ''.join(map(str, v)) for k, v in r['ok'].items()}
        chosen = [json.loads(spot(c).read_text()) for c in A]
        OUT.write_text('{"label": "moteus: vendor code executed on our simulated fingers. Revision E: project code executed. Perfect: our simulation", "units": 45,\n"runs": {\n' + ',\n'.join(f'{json.dumps(n)}: {json.dumps(r)}' for n, r in rows.items()) + '\n},\n"searches": [\n' + ',\n'.join(json.dumps(c) for c in chosen) + '\n]}\n')
