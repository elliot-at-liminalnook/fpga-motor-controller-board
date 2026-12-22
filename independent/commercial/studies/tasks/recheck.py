"""Second look at TASKS.md after an outside review: fresh units, equal gain searches, measured-size noise, warm zeros,
equal loop placement, a slower pad sensor, and jobs 3 and 10 of the project's PROTOCOL.md.
Vendor or project code executed on OUR simulated motor, board noise and joint. SPDX-License-Identifier: MIT
Work is cut into single runs so that several short jobs can share it. From the repository root, PYTHONPATH=. :
  bin/light python3 -m independent.commercial.studies.tasks.recheck work [cell-prefix ...]   repeat until it prints "nothing left"
  bin/light python3 -m independent.commercial.studies.tasks.recheck save                     writes recheck.json
  bin/light python3 -m independent.commercial.studies.tasks.recheck show"""
import functools, hashlib, json, os, sys, time
import numpy as np
from independent.commercial.bench import bm
from independent.commercial.studies.tasks import tasks as T, study as S, drives as D

DIR = T.OUT / 'recheck'; OUT = T.HERE / 'recheck.json'
R4, R5, STOCK, LOCAL, VESC = 'Revision E, 400 ns', 'Revision E, 50 ns', 'moteus, stock', 'moteus, own task loop', 'VESC, torque from host'
PAD, NAU, FF = dict(sensor='ads1220_1k'), dict(sensor='nau7802_320'), dict(comp=1)
HOST_PAD = dict(where=1, delay=.001, native=0)     # force word and law on a 1 kHz computer; stiffness and damping still in the drive
U12, FRESH, NEW = range(12), range(12, 30), range(30, 48)
G40 = dict(options={'csa_gain': 40})
noise = lambda c: dict(sense={'noise_codes': c})
CELLS = {}


def cell(name, task, joint, drive, units, gains, b=PAD, more=None, place=None, cog=None, wide=False, warm=None):
    """gains: ('rec', set, drive) reuses gains from drives.json; 'fit' searches again on development units, in the same way for every drive."""
    CELLS[name] = dict(task=task, joint=joint, drive=drive, units=list(units), gains=gains, b=b, more=more, place=place, cog=cog, wide=wide, warm=warm)


for w in (25, 60):   # temperature at which the current zero was taken; the board then works at 60 C
    for d in (R5, LOCAL): cell(f'heat/zero at {w} C/{d}', 'force', 'x_bare', d, U12, ('rec', 'none', d), FF, warm=w)
for d in (R4, STOCK, LOCAL): cell(f'tendon/recorded gains/{d}', 'force', 'tendon', d, FRESH, ('rec', 'pad', d))
for d in (STOCK, LOCAL): cell(f'tendon/recorded gains/{d}, gain 40', 'force', 'tendon', d, range(30), ('rec', 'pad', d), more=G40)
for d, m in ((R4, None), (LOCAL, None), (LOCAL, G40), (STOCK, G40)): cell(f'tendon/same search/{d}' + (', gain 40' if m else ''), 'force', 'tendon', d, NEW, 'fit', more=m)
for j in ('cable', 'tendon'):
    for c in (2.1, 4.5):
        for d, m in ((R4, {}), (LOCAL, {}), (LOCAL, G40), (STOCK, {})): cell(f'noise/{j}/{c}/{d}' + (', gain 40' if m else ''), 'force', j, d, U12, ('rec', 'pad', d), more={**m, **noise(c)})
for d, m in ((LOCAL, G40), (LOCAL, {})): cell(f'noise-retuned/cable/2.1/{d}' + (', gain 40' if m else ''), 'force', 'cable', d, range(12, 24), 'fit', more={**m, **noise(2.1)})
for j, d in (('cable', VESC), ('tendon', VESC)): cell(f'place/force {j}/VESC, local loop', 'force', j, d, U12, ('rec', 'pad', R4), place=D.LOCAL)
cell('place/force direct/VESC, local loop', 'force', 'direct', VESC, U12, ('rec', 'none', R4), FF, place=D.LOCAL)
cell('place/hold/VESC, local loop', 'hold', 'cable', VESC, U12, ('rec', 'none', R4), {}, place=D.LOCAL)
cell('place/hold/Revision E, torque from host', 'hold', 'cable', R4, U12, ('rec', 'none', 'moteus, torque from host'), {}, place=D.ALL)
cell('place/track/VESC, local loop', 'track', 'planetary', VESC, U12, ('rec', 'none', R4), FF, place=D.LOCAL)
cell('place/force tendon/Revision E, pad on 1 kHz host', 'force', 'tendon', R4, U12, ('rec', 'pad', STOCK), place=HOST_PAD)
for d, m in ((R4, None), (LOCAL, None), (LOCAL, G40), (STOCK, None)):
    n = d + (', gain 40' if m else ''); cell(f'nudge/cable/{n}', 'nudge', 'cable', d, range(30, 42), 'fit', more=m)
    for j in ('cable', 'tendon'): cell(f'wave/{j}/{n}', 'wave', j, d, range(30, 42), 'fit', {**PAD, **FF}, more=m)
for d in (R4, LOCAL, STOCK): cell(f'nau7802/tendon/{d}', 'force', 'tendon', d, U12, 'fit', NAU)
cell(f'nau7802/tendon/{LOCAL}, gain 40', 'force', 'tendon', LOCAL, U12, 'fit', NAU, more=G40)
for d in (R4, STOCK): cell(f'nau7802/cable/{d}', 'force', 'cable', d, U12, 'fit', NAU)
for c in (1e-5, 2e-5, 5e-5): cell(f'cogging/{c * 1e3:g} mN.m/{R4}', 'force', 'x_bare', R4, U12, ('rec', 'none', R4), FF, cog=c)
for c in (1e-5, 2e-5): cell(f'cogging/{c * 1e3:g} mN.m/{LOCAL}, gain 40', 'force', 'x_bare', LOCAL, U12, ('rec', 'none', 'moteus, stock, gain 40'), FF, more=G40, cog=c)
for d in (R4, R5, LOCAL, STOCK): cell(f'track/same search/{d}', 'track', 'planetary', d, range(12, 24), 'fit', FF, wide=True)
cell('track/same search/VESC, local loop', 'track', 'planetary', VESC, range(12, 24), 'fit', FF, wide=True, place=D.LOCAL)

# the perfect current source on the same units: what the joint and the pad allow
for n, t, j, u, b in (('tendon/same search', 'force', 'tendon', NEW, PAD), ('nudge/cable', 'nudge', 'cable', range(30, 42), PAD), ('nudge/tendon', 'nudge', 'tendon', range(30, 42), PAD), ('wave/cable', 'wave', 'cable', range(30, 42), {**PAD, **FF}),
                      ('wave/tendon', 'wave', 'tendon', range(30, 42), {**PAD, **FF}), ('wave/tendon, no friction model', 'wave', 'tendon', range(30, 42), PAD), ('grip/cable', 'grip', 'cable', range(30, 42), PAD), ('grip/tendon', 'grip', 'tendon', range(30, 42), PAD),
                      ('nau7802/tendon', 'force', 'tendon', U12, NAU), ('nau7802/cable', 'force', 'cable', U12, NAU), ('track/same search', 'track', 'planetary', range(12, 24), FF)): cell(f'{n}/ideal', t, j, 'ideal', u, 'ideal', b)


@functools.lru_cache(None)
def recorded(): return {(r['task'], r['joint'], r['set'], r['drive']): r['gains'] for r in json.loads((T.HERE / 'drives.json').read_text())['rows']}


def candidates(c, g):
    """Starting from the fast simulator's gains: less damping and less integral for force, softer and better damped settings for motion."""
    pairs = [(d, 1, 1) for d in (1, .5, .25)]
    if c['wide']: pairs += [(max(1, .5 / g['dgain']), 1, s / g['kscale']) for s in (1, 2, 4)]
    elif c['b'].get('sensor'): pairs += [(d, .4, 1) for d in (1, .5, .25)]
    return [{**g, 'dgain': g['dgain'] * d, 'igain': g['igain'] * e, 'kscale': g['kscale'] * s} for d, e, s in pairs]


def law(c):
    if c['drive'] == 'ideal': return {**S.IDEAL, **c['b']}, {}
    _, place, _, sur, rate = D.setup(c['drive'], c['task'], c['joint']); return {**c['b'], **(c['place'] or place), 'loop_hz': rate}, sur


def bench(c, gains, stream, i):
    if c['drive'] == 'ideal': s = S.evaluate(c['task'], c['joint'], {**law(c)[0], **gains}, {}, [i], stream)[0]; return row(c, i, s, None)
    lib, _, kw, _, _ = D.setup(c['drive'], c['task'], c['joint']); lw, _ = law(c)
    kw['more'] = bm.merge(kw['more'], c['more'])
    if c['warm']: kw['more'] = bm.merge(kw['more'], bm.merge(D.WARM, {'sense': {'cal_temp_c': c['warm']}})); kw['span'] = D.SPAN.get(c['drive'], 82.5)
    x = T.unit(c['task'], c['joint'], stream, i)
    if c['cog']: x.update(cog1=c['cog'], cog2=c['cog'] / 2)
    flt = []
    def go(x, p, free): r = T.bench(lib, x, p, free=free, **kw); flt.append(r.get('fault')); return r
    s = T.trial(c['task'], x, T.law(c['task'], c['joint'], x=x, **lw, **gains), go)
    return row(c, i, s, flt[0])


def row(c, i, s, fault):
    keep = {k: (round(v, 4) if isinstance(v, float) and np.isfinite(v) else None if isinstance(v, float) else v) for k, v in s.items() if k in ('ok', 'err', 'peak', 'buzz', 'mean_ok', 'swing', 'offset', 'why')}
    return dict(unit=i, cost=float(T.cost(c['task'], s)), fault=fault, **keep)


# ---- shared work list: one small file per run
def spot(name, stage, *a):
    """A changed cell definition gets new files, so an old result can never stand in for a new question."""
    return DIR / (hashlib.sha256(json.dumps([name, CELLS[name], stage, a], sort_keys=True, default=str).encode()).hexdigest()[:20] + '.json')


def read(p): return json.loads(p.read_text()) if p.exists() else None


def todo(name):
    """The runs of one cell that can start now, and its chosen gains once known."""
    c = CELLS[name]
    if c['gains'] == 'ideal':
        gains = read(spot(name, 'tune'))
        if gains is None: return [(spot(name, 'tune'), 'tune', None, None)], None
    elif c['gains'] == 'fit':
        p = spot(name, 'tune'); g = read(p)
        if g is None: return [(p, 'tune', None, None)], None
        cs = candidates(c, g); jobs = [(spot(name, 'dev', k, i), 'dev', h, i) for k, h in enumerate(cs) for i in range(3)]; left = [j for j in jobs if not j[0].exists()]
        if left: return left, None
        cost = [np.mean([read(spot(name, 'dev', k, i))['cost'] for i in range(3)]) for k in range(len(cs))]; gains = cs[int(np.argmin(cost))]
    else: _, tag, d = c['gains']; gains = recorded()[(c['task'], c['joint'], tag, d)]
    return [j for j in ((spot(name, 'unit', i), 'unit', gains, i) for i in c['units']) if not j[0].exists()], gains


def work(prefixes, budget=42.):
    DIR.mkdir(parents=True, exist_ok=True); t0 = time.time(); n = 0; last = 0.
    for name, c in CELLS.items():
        if prefixes and not any(name.startswith(p) for p in prefixes): continue
        while True:
            jobs, _ = todo(name); ran = False
            for p, stage, g, i in jobs:
                if time.time() - t0 + last > budget: print(f'{n} runs, more left'); return
                lock = p.with_suffix('.claim')
                if lock.exists() and time.time() - lock.stat().st_mtime > 200: lock.unlink(missing_ok=True)   # its worker was stopped
                try: os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
                except FileExistsError: continue
                if p.exists(): lock.unlink(missing_ok=True); continue
                t = time.time()
                if stage == 'tune': lw, sur = law(c); r = S.tune(c['task'], c['joint'], lw, sur)[0]
                else: r = bench(c, g, 'development' if stage == 'dev' else 'confirmation', i)
                q = p.with_suffix(f'.{os.getpid()}'); q.write_text(json.dumps(r)); q.rename(p); lock.unlink(missing_ok=True); last = max(last, time.time() - t); n += 1; ran = True
            if not ran: break
    print(f'{n} runs, ' + ('others still working' if any(todo(k)[0] for k in CELLS if not prefixes or any(k.startswith(p) for p in prefixes)) else 'nothing left'))


def gather():
    rows = []
    for name, c in CELLS.items():
        jobs, gains = todo(name)
        if jobs: continue
        u = [read(spot(name, 'unit', i)) for i in c['units']]; rows.append(dict(cell=name, task=c['task'], joint=c['joint'], units=c['units'], tuned='again, on development units' if c['gains'] in ('fit', 'ideal') else 'gains from drives.json', gains=gains,
            ok=sum(r['ok'] for r in u), n=len(u), per=[int(r['ok']) for r in u], err=[r['err'] for r in u], mean_ok=[r.get('mean_ok') for r in u] if c['task'] == 'force' else None, why=[r['why'] for r in u if r.get('why')]))
    return rows


def show(rows):
    for r in rows: e = [v for v in r['err'] if v is not None]; print(f"{r['cell']:62s} {r['ok']:2d}/{r['n']} err50 {np.median(e) if e else float('nan'):6.2f} max {max(e, default=0):6.2f} {''.join(map(str, r['per']))} {r['why'][:1] or ''}")


if __name__ == '__main__':
    a = sys.argv[1:] or ['show']
    if a[0] == 'work': work(a[1:])
    elif a[0] == 'save': rows = gather(); OUT.write_text(json.dumps(dict(label='vendor or project code executed on our simulated motor', rows=rows), separators=(',', ':')).replace('},{"cell"', '},\n{"cell"') + '\n'); print(len(rows), 'of', len(CELLS), 'cells')
    else: show(gather()); print('unfinished:', [f'{k}: {len(todo(k)[0])}' for k in CELLS if todo(k)[0]])
