"""One search, one set of noises, one set of fresh units for every drive: the comparison both QUIETFW.md and QUIETHW.md quote.
Written after the review of 2026-12-22 showed that study.py held a weak force loop fixed, gave the drives unequal searches, and that
studies/quiethw/options.py had no slow or repeating noise. From the repository root, PYTHONPATH=. :
  bin/light python3 -B -m independent.commercial.studies.quietfw.equal work [cell-prefix ...]    repeat (or run several) until "nothing left"
  bin/light python3 -B -m independent.commercial.studies.quietfw.equal save | show | write        write refreshes the tables in both reports
Vendor code executed (moteus, patched only in the averaged rows) or project code executed (Revision E, pin b4a9646) on OUR simulated motor,
board noise and finger. SPDX-License-Identifier: MIT
Search, the same for every drive: ten force-loop settings on two development units, the best three at two current-loop speeds on four other
development units (ten for the tendon). Then one score on confirmation units that no study or reviewer had opened.
`tendon first` is kept as a warning: with four development units Revision E drew poor settings, seen after scoring, so the tendon was searched
again with ten for EVERY drive and scored on other fresh units."""
import hashlib, json, os, re, sys, time
import numpy as np
from independent.commercial.bench import bm
from independent.commercial.studies.quietfw import budget as N, study as S
from independent.commercial.studies.quiethw import core as Q
from independent.commercial.studies.tasks import recheck as R, drives as D

T = Q.T; HERE = S.HERE; FILE = HERE / 'equal.json'; RUNS = S.BUILD / 'equal'; TOP3, FIRST2, NEXT = 3, (40, 41), range(42, 52); BW = (1100, 200)
# name: adapter, noise-model board, amplifier gain, readings per update, sense resistor fitted (None: as sold)
DRIVES = {'c1 as sold': ('c1', 'c1', 20, 1, None), 'c1, setting 40': ('c1', 'c1', 40, 1, None), 'c1, setting 40 + 16 averaged': ('c1', 'c1', 40, 16, None),
          'c1, 20 mOhm, setting 40': ('c1', 'c1 20 mOhm', 40, 1, .02), 'Revision E': ('reve', 'reve', 50, 75, None)}
SOLD, G40, AVG, R20, REVE = DRIVES
LAWS = [dict(dgain=d, fv=f, igain=i, kp=k) for d, f, i, k in ((.25, 200., .12, 0), (.5, 200., .12, 0), (2, 200., .3, 0), (.5, 200., .3, 0), (.25, 1000., 1, 0), (.5, 1000., 1, 0), (1, 1000., 1, 0), (1, 1000., 1, 1), (1, 1000., 1, 3), (2, 1000., 1, 6))]
HARD = (800., 2500., 8000., 20000.)
CELLS = {}


def cell(group, task, joint, noise, drives, units, objects=(None,), tones=None, dev=4, **kw):
    for d in drives:
        k = dict(kw)
        if tones: k['tone_ma'] = tones[d]
        CELLS[f'{group}/{d}'] = dict(task=task, joint=joint, drive=d, noise=noise, units=list(units), objects=list(objects), dev=dev, kw=k)


LOW, MID, MIDC, HIGH, HIGHC = ('low', 'cycle'), ('middle', 'cycle'), ('middle', 'conversion'), ('high', 'cycle'), ('high', 'conversion'); U = range(400, 424); REST = (G40, AVG, R20, REVE)
cell('cable/middle repeats', 'force', 'cable', MID, DRIVES, U); cell('cable/high repeats', 'force', 'cable', HIGH, REST, U)
V = range(470, 494); cell('tendon first/middle repeats', 'force', 'tendon', MID, DRIVES, U)
cell('tendon/middle repeats', 'force', 'tendon', MID, DRIVES, V, dev=10); cell('tendon/high repeats', 'force', 'tendon', HIGH, REST, V, dev=10)
cell('cable/high changes', 'force', 'cable', HIGHC, REST, U); cell('cable/low', 'force', 'cable', LOW, REST, U); cell('tendon/middle changes', 'force', 'tendon', MIDC, REST, V, dev=10)
cell('steps/middle repeats', 'nudge', 'cable', MID, REST, range(450, 462))
cell('objects/middle repeats', 'force', 'cable', MID, REST, range(430, 442), HARD); cell('objects/middle changes', 'force', 'cable', MIDC, REST, range(430, 442), HARD)
for j, W, n in (('tendon', V[:16], 10), ('cable', U[:16], 4)):   # a 40 Hz wobble on top of the middle noise: the same milliamperes on each drive, or the same volts at the resistor
    cell(f'wobble {j}/10 mA', 'force', j, MIDC, (AVG, REVE), W, dev=n, tones={AVG: 10., REVE: 10.}); cell(f'wobble {j}/20 uV', 'force', j, MIDC, (R20, REVE), W, dev=n, tones={R20: 1., REVE: 4.})
cell('cable/middle repeats, before amplifier', 'force', 'cable', MID, REST, U, enters='before')

# After scoring: noise that enters before the amplifier gave the c1 at setting 40 a weaker loop and 15 of 24, though louder noise with the strongest loop had passed
# 21 of 24. Same units with that loop, to tell search luck from a real limit. Exploratory.
cell('follow-up/cable, before amplifier, strongest loop', 'force', 'cable', MID, (G40,), U, enters='before'); CELLS[f'follow-up/cable, before amplifier, strongest loop/{G40}']['fixed'] = (LAWS[-1], 200)


def fragment(drive, noise, bw, seed, **kw):
    lib, board, gain, n, shunt = DRIVES[drive]; S.OPTIONS['equal'] = (lib, gain, n, (), False); tone = kw.pop('tone_ma', 0.)
    f = S.fragment('equal', noise, bw, seed, **kw); m = N.model(board, gain, *noise, kw.get('enters', 'after'))
    f['options'].update({f'q_{k}': float(m[k]) for k in ('adc', 'amp', 'tau', 'cyc', 'lf', 'dec')}); f['options']['q_tone'] = tone / m['ma_per_code']
    if shunt: f['options']['w_shunt'] = shunt
    f['adapter'] = str(S.BUILD / f'law_{lib}.so'); return f


def run(drive, noise, task, joint, stream, i, law, bw, hard=None, **kw):
    name = 'Revision E, 400 ns' if DRIVES[drive][0] == 'reve' else 'moteus, own task loop'; lib, place, k, _, rate = D.setup(name, task, joint)
    x = T.unit(task, joint, stream, i, hard=hard); p = Q.law(task, joint, {**Q.PLACE['local'], **place, 'sensor': 'ads1220_1k', 'loop_hz': rate, **law}, x); p['native'] = 0 if DRIVES[drive][0] == 'reve' else 1
    go = lambda x, p, free: T.bench(lib, x, p, free=free, stage=k['stage'], dead=k['dead'], more=bm.merge(k['more'], fragment(drive, noise, bw, x['seed'] + 31 * x.get('rep', 0), **kw)))
    s = T.trial(task, x, p, go); return dict(ok=int(s['ok']), cost=float(T.cost(task, s)), err=None if not np.isfinite(s['err']) else float(s['err']), why=s.get('why'))


def spot(c, *a): return RUNS / (hashlib.sha256(json.dumps([{k: v for k, v in c.items() if k not in ('units', 'objects', 'dev', 'fixed')}, a], sort_keys=True, default=str).encode()).hexdigest()[:20] + '.json')
def mean(c, law, bw, units):
    v = [spot(c, 'development', law, bw, i, h) for i in units for h in c['objects']]; return np.mean([R.read(p)['cost'] for p in v]) if all(p.exists() for p in v) else None


def todo(name):
    """(jobs that can start now, chosen settings or None)"""
    c = CELLS[name]
    if 'fixed' in c: g, w = c['fixed']; return [('confirmation', g, w, i, h) for i in c['units'] for h in c['objects'] if not spot(c, 'confirmation', g, w, i, h).exists()], (g, w)
    want = lambda laws, units, bws: [('development', g, w, i, h) for i in units for g in laws for w in bws for h in c['objects'] if not spot(c, 'development', g, w, i, h).exists()]
    f2, n4 = (FIRST2, NEXT[:c['dev']]) if len(c['objects']) == 1 else (FIRST2[:1], NEXT[:2])
    a = want(LAWS, f2, BW[:1])
    if a: return a, None
    best = sorted(LAWS, key=lambda g: mean(c, g, BW[0], f2))[:TOP3]; b = want(best, n4, BW)
    if b: return b, None
    g, w = min(((g, w) for g in best for w in BW), key=lambda z: mean(c, *z, n4)); return [('confirmation', g, w, i, h) for i in c['units'] for h in c['objects'] if not spot(c, 'confirmation', g, w, i, h).exists()], (g, w)


def work(prefixes, budget=50.):
    RUNS.mkdir(parents=True, exist_ok=True); t0 = time.time(); n = 0; last = 0.
    for name, c in CELLS.items():
        if prefixes and not any(name.startswith(p) for p in prefixes): continue
        for _ in range(3):
            for st, g, w, i, h in todo(name)[0]:
                if time.time() - t0 + last > budget: print(n, 'runs, more left'); return
                p = spot(c, st, g, w, i, h); lock = p.with_suffix('.claim')
                if lock.exists() and time.time() - lock.stat().st_mtime > 150: lock.unlink(missing_ok=True)
                try: os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
                except FileExistsError: continue
                if not p.exists():
                    t = time.time(); r = run(c['drive'], c['noise'], c['task'], c['joint'], st, i, g, w, h, **c['kw']); q = p.with_suffix(f'.{os.getpid()}'); q.write_text(json.dumps(r)); q.rename(p); last = max(last, time.time() - t); n += 1
                lock.unlink(missing_ok=True)
    left = sum(bool(todo(k)[0]) for k in CELLS if not prefixes or any(k.startswith(p) for p in prefixes)); print(n, 'runs,', f'{left} cells unfinished' if left else 'nothing left')


def gather():
    out = []
    for name, c in CELLS.items():
        left, best = todo(name)
        if left or best is None: continue
        for h in c['objects']:
            u = [R.read(spot(c, 'confirmation', *best, i, h)) for i in c['units']]
            out.append(dict(cell=name, object_n_per_m=h or 2500., units=c['units'], law=best[0], bandwidth_hz=best[1], ok=sum(z['ok'] for z in u), n=len(u), per=[z['ok'] for z in u], err=[None if z['err'] is None else round(z['err'], 3) for z in u]))
    return out


NAMES = {SOLD: 'c1 as sold', G40: 'c1, setting 40', AVG: 'c1, setting 40, 16 averaged', R20: '**c1, 20 mΩ, setting 40**', REVE: 'Revision E'}; DOCS = [T.bm.TOP.parents[1] / f'docs/independent-commercial/topics/{n}.md' for n in ('QUIETFW', 'QUIETHW')]


def grid(cols, head, first='Drive'):
    d = {(z['cell'], z['object_n_per_m']): z for z in rows()}; f = lambda z: f"{z['ok']} of {z['n']}" if z else 'not run'
    return [f"| {first} | {' | '.join(head)} |", '|---|' + '---:|' * len(cols)] + [f"| {NAMES[k]} | " + ' | '.join(f(d.get((f'{c}/{k}', h))) for c, h in cols) + ' |' for k in DRIVES if any((f'{c}/{k}', h) in d for c, h in cols)]


def tables():
    g = lambda cells, head: grid([(c, 2500.) for c in cells], head)
    return dict(cable=g(('cable/low', 'cable/middle repeats', 'cable/high repeats', 'cable/high changes', 'cable/middle repeats, before amplifier'), ('Low', 'Middle, repeats', 'High, repeats', 'High, changes', 'Middle, repeats, enters before amplifier')),
                tendon=g(('tendon/middle changes', 'tendon/middle repeats', 'tendon/high repeats', 'tendon first/middle repeats'), ('Middle, changes', 'Middle, repeats', 'High, repeats', 'Middle, repeats, first try')),
                steps=g(('steps/middle repeats',), ('Middle, repeats',)),
                wobble=g([f'wobble {j}/{v}' for j in ('cable', 'tendon') for v in ('10 mA', '20 uV')], ('Cable, 10 mA on each', 'Cable, same volts', 'Tendon, 10 mA on each', 'Tendon, same volts')),
                changes=grid([('objects/middle changes', h) for h in HARD], ('0.8 N/mm', '2.5 N/mm', '8 N/mm', '20 N/mm'), 'Middle noise, changes'), repeats=grid([('objects/middle repeats', h) for h in HARD], ('0.8 N/mm', '2.5 N/mm', '8 N/mm', '20 N/mm'), 'Middle noise, repeats'))


def fill(text):
    for k, v in tables().items(): text = re.sub(rf'(<!-- equal {k} -->\n).*?(<!-- end -->)', lambda m: m[1] + '\n'.join(v) + '\n' + m[2], text, flags=re.S)
    return text


def rows(): return json.loads(FILE.read_text())['rows']
def main(a):
    if a[0] == 'work': work(a[1:])
    elif a[0] == 'save': r = gather(); FILE.write_text(json.dumps(dict(label='vendor code executed (moteus) or project code executed (Revision E) on our simulated motor, noise and finger', rows=r), separators=(',', ':')).replace('},{"cell"', '},\n{"cell"') + '\n'); print(len(r), 'rows; unfinished:', [k for k in CELLS if todo(k)[0]])
    elif a[0] == 'write': [d.write_text(fill(d.read_text())) for d in DOCS]
    else:
        z = gather()
        for r in z: print(f"{r['cell']:64s} {r['object_n_per_m']:6.0f} {r['ok']:2d}/{r['n']} {r['bandwidth_hz']:5d} {[*r['law'].values()]}")
        for r in z:
            if r['cell'].endswith('/' + REVE):
                for d in DRIVES:
                    o = next((q for q in z if q['cell'] == r['cell'][:-len(REVE)] + d and q['object_n_per_m'] == r['object_n_per_m']), None)
                    if o and d != REVE: print(f"{r['cell'][:-11]:44s} {r['object_n_per_m']:6.0f} Revision E only, other only, chance {S.chance(r['per'], o['per'])} {d}")
        print('unfinished', [k for k in CELLS if todo(k)[0]])


if __name__ == '__main__': main(sys.argv[1:] or ['show'])
