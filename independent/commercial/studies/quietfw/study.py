"""Finger tasks of studies/tasks with honest current noise, stock and patched moteus c1 against Revision E.
From the repository root, PYTHONPATH=.  Work is cut into single runs, so several light jobs can share it:
  bin/light python3 -B -m independent.commercial.studies.quietfw.study work [prefix ...]   repeat until "nothing left"
  bin/light python3 -B -m independent.commercial.studies.quietfw.study save | show | wander
Vendor code executed (moteus, with or without studies/quietfw/oversample.patch) or project code executed (Revision E, pin b4a9646)
on OUR simulated motor, board noise and joint. SPDX-License-Identifier: MIT"""
import hashlib, itertools, json, os, sys, time
import numpy as np
from independent.commercial.bench import bm
from independent.commercial.studies.quietfw import budget as N
from independent.commercial.studies.tasks import tasks as T, recheck as R, drives as D

HERE = T.HERE.parent / 'quietfw'; BUILD = bm.TOP / 'build/quietfw'; RUNS = BUILD / 'runs'
FIRST = .23e-6      # studies/faceoff/timing.py: likely capture instant after the PWM centre
DEV, FRESH = range(20, 23), range(100, 116)       # development and confirmation units; none opened by studies/tasks
# name: (board, amplifier gain, conversions, loop bandwidths that may be chosen, use the gains TASKS.md recorded?)
OPTIONS = {'moteus c1 as in TASKS.md': ('c1', 20, 1, (1100,), True), 'c1, quiet settings only': ('c1', 40, 1, (1100, 200, 100), False),
           'c1, quiet settings + 16 averaged': ('c1', 40, 16, (1100, 200, 100), False), 'Revision E': ('reve', 50, 75, (1100, 200), False)}
NOISE = [('low', 'cycle'), ('middle', 'conversion'), ('middle', 'cycle'), ('high', 'conversion'), ('high', 'cycle')]


def fragment(opt, noise, bw, seed, enters='after', tone_ma=0., inl=.7, rule='settling'):
    """Case fragment: sensor front end, board settings and loop bandwidth for one drive option."""
    board, gain, n, _, _ = OPTIONS[opt]; m = N.model(board, gain, *noise, enters, rule) if noise else dict(adc=0, amp=0, tau=1e-9, cyc=0, lf=0, dec=0, ma_per_code=N.parts(board, gain)['ma_per_code'])
    o = {f'q_{k}': float(m[k]) for k in ('adc', 'amp', 'tau', 'cyc', 'lf', 'dec')}; o.update(q_inl=inl, q_seed=float(seed % 1000003), q_tone=tone_ma / m['ma_per_code'])
    if board == 'reve': o.update(q_percyc=25., q_calcyc=164.)
    else:
        o.update(q_first=FIRST, q_n=float(n), q_dt=N.CONV() if n > 1 else 0., csa_gain=float(gain)); o['servo.fet_junction_hot_start'] = 0.
        o['motor_position.sources.0.pll_filter_hz'] = 1100.               # keep the position filter fast when the current loop is slowed
        if n > 1: o['servo.adc_cur_oversample'] = float(n); o['q_max_duty'] = 1 - (.6e-6 + n * N.CONV()) * 60000
    return {'adapter': str(BUILD / f'task_{board}.so'), 'sense': {'noise_codes': 0, 'inl_codes': 0}, 'config': {'current_bw_hz': bw}, 'options': o}


def run(opt, noise, task, joint, stream, i, gains, bw, **kw):
    board = OPTIONS[opt][0]; name = 'Revision E, 400 ns' if board == 'reve' else 'moteus, own task loop'; lib, place, k, _, rate = D.setup(name, task, joint)
    x = T.unit(task, joint, stream, i); p = T.law(task, joint, x=x, **{**R.PAD, **place, 'loop_hz': rate}, **gains); flt = []
    def go(x, p, free): r = T.bench(lib, x, p, free=free, stage=k['stage'], dead=k['dead'], more=bm.merge(k['more'], fragment(opt, noise, bw, x['seed'] + 31 * x.get('rep', 0), rule='unity', **kw))); flt.append(r.get('fault')); return r
    s = T.trial(task, x, p, go); return R.row(dict(task=task), i, s, flt[0])


def recorded(opt, task, joint): return R.recorded()[('force', joint, 'pad', 'Revision E, 400 ns' if OPTIONS[opt][0] == 'reve' else 'moteus, own task loop')]


def candidates(opt, task, joint):
    _, _, _, bws, fixed = OPTIONS[opt]
    if fixed: return [(recorded(opt, task, joint), bws[0])]
    # the same two starting points for every drive (damping .5 and .25), so that nobody inherits better tuning
    if task == 'nudge': return [(dict(dgain=d, fv=200., igain=k, kscale=1.), w) for d, k in ((.5, .4), (1., 1.)) for w in bws]
    gs = [dict(recorded('c1, quiet settings only', task, joint), dgain=d) for d in (.5, .25)]
    return [(z, w) for z in gs for w in bws]


CELLS = {}
# the tendon skips 'high cycle': on the cable it gave the same answer as 'high conversion', and the machine was busy
for j in ('cable', 'tendon'):
    for o in OPTIONS:
        for nz in NOISE[:4 if j == 'tendon' else 5]: CELLS[f'force/{j}/{nz[0]} {nz[1]}/{o}'] = dict(task='force', joint=j, opt=o, noise=nz, units=list(FRESH), stream='confirmation', kw={})
# 1 gram-force steps. A first try reused the force task's gains; every drive failed (Revision E 1 of 12), because the integral was too slow. Withdrawn, and
# repeated here with the two gain sets TASKS.md found for this job, on units not opened for it.
for o in list(OPTIONS)[1:]:
    for nz in (('low', 'cycle'), ('middle', 'cycle')): CELLS[f'nudge/cable/{nz[0]} {nz[1]}/{o}'] = dict(task='nudge', joint='cable', opt=o, noise=nz, units=list(range(116, 128)), stream='confirmation', kw={})
# Slow noise alone: a 40 Hz tone of so many mA RMS per lead, on top of the middle budget. Averaging cannot touch it.
for o in ('c1, quiet settings only', 'c1, quiet settings + 16 averaged', 'Revision E'):
    for ma in (10, 20): CELLS[f'slow/tendon/{ma} mA at 40 Hz/{o}'] = dict(task='force', joint='tendon', opt=o, noise=('middle', 'conversion'), units=list(FRESH)[:12], stream='confirmation', kw=dict(tone_ma=float(ma)), like=f'force/tendon/middle conversion/{o}')
for j in ('cable',):
    o = 'c1, quiet settings + 16 averaged'; CELLS[f'before/{j}/middle cycle/{o}'] = dict(task='force', joint=j, opt=o, noise=('middle', 'cycle'), units=list(FRESH)[:12], stream='confirmation', kw=dict(enters='before'), like=f'force/{j}/middle cycle/{o}')

# Follow-up, decided after seeing the tendon rows: three development units picked damping .25 for the c1, which costs even a perfect source passes.
# So: identical settings for all (damping .5, 200 Hz) on units nobody had opened.
for o in list(OPTIONS)[1:]:
    for nz in (('low', 'cycle'), ('middle', 'cycle')): CELLS[f'fixed/tendon/{nz[0]} {nz[1]}/{o}'] = dict(task='force', joint='tendon', opt=o, noise=nz, units=list(range(116, 132)), stream='confirmation', kw={}, fixed=[dict(recorded('c1, quiet settings only', 'force', 'tendon'), dgain=.5), 200])

# What is left on the tendon when all noise is removed? Same units and settings; the converter's slow bend (INL) on and off.
for v in (.7, 0.): CELLS[f'why/tendon/no noise, INL {v:g} code/c1, quiet settings + 16 averaged'] = dict(task='force', joint='tendon', opt='c1, quiet settings + 16 averaged', noise=None, units=list(range(116, 132)), stream='confirmation', kw=dict(inl=v), fixed=[dict(recorded('c1, quiet settings only', 'force', 'tendon'), dgain=.5), 200])

for o, w, nz in (('c1, quiet settings + 16 averaged', 1100, None), ('c1, quiet settings + 16 averaged', 1100, ('low', 'cycle')), ('c1, quiet settings only', 1100, ('low', 'cycle')), ('Revision E', 200, None), ('Revision E', 1100, None), ('Revision E', 1100, ('low', 'cycle')), ('Revision E', 1100, ('middle', 'cycle')), ('c1, quiet settings + 16 averaged', 1100, ('middle', 'cycle')), ('c1, quiet settings only', 1100, ('middle', 'cycle'))):
    CELLS[f"why/tendon/{' '.join(nz) if nz else 'no noise, INL 0.7 code'}, {w} Hz/{o}"] = dict(task='force', joint='tendon', opt=o, noise=nz, units=list(range(116, 132)), stream='confirmation', kw={}, fixed=[dict(recorded('c1, quiet settings only', 'force', 'tendon'), dgain=.5), w])


def spot(name, stage, *a): return RUNS / (hashlib.sha256(json.dumps([name, CELLS[name], stage, a], sort_keys=True, default=str).encode()).hexdigest()[:20] + '.json')


def pick(name):
    """Settings chosen on three development units at this very noise. None while runs are missing."""
    if 'fixed' in CELLS[name]: return [], CELLS[name]['fixed']
    name = CELLS[name].get('like', name); c = CELLS[name]; cs = candidates(c['opt'], c['task'], c['joint'])
    if len(cs) == 1: return [], cs[0]
    jobs = [(spot(name, 'dev', g, w, i), g, w, 'development', i) for g, w in cs for i in DEV]; left = [j for j in jobs if not j[0].exists()]
    if left: return [(name, *j) for j in left], None
    cost = [np.mean([R.read(spot(name, 'dev', g, w, i))['cost'] for i in DEV]) for g, w in cs]; return [], cs[int(np.argmin(cost))]


def todo(name):
    left, best = pick(name)
    if best is None: return left, None
    return [(name, spot(name, 'unit', best, i), *best, CELLS[name]['stream'], i) for i in CELLS[name]['units'] if not spot(name, 'unit', best, i).exists()], best


def work(prefixes, budget=50.):
    RUNS.mkdir(parents=True, exist_ok=True); t0 = time.time(); n = 0; last = 0.
    for name in CELLS:
        if prefixes and not any(name.startswith(p) for p in prefixes): continue
        for _ in range(2):
            for nm, p, g, w, stream, i in todo(name)[0]:
                if time.time() - t0 + last > budget: print(n, 'runs, more left'); return
                lock = p.with_suffix('.claim')
                if lock.exists() and time.time() - lock.stat().st_mtime > 150: lock.unlink(missing_ok=True)
                try: os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
                except FileExistsError: continue
                if p.exists(): lock.unlink(missing_ok=True); continue
                c = CELLS[nm]; t = time.time(); r = run(c['opt'], c['noise'], c['task'], c['joint'], stream, i, g, w, **c['kw'])
                q = p.with_suffix(f'.{os.getpid()}'); q.write_text(json.dumps(r)); q.rename(p); lock.unlink(missing_ok=True); last = max(last, time.time() - t); n += 1
    left = sum(len(todo(k)[0]) for k in CELLS if not prefixes or any(k.startswith(p) for p in prefixes)); print(n, 'runs,', f'{left} left with other workers' if left else 'nothing left')


def gather():
    rows = []
    for name, c in CELLS.items():
        left, best = todo(name)
        if left or best is None: continue
        u = [R.read(spot(name, 'unit', best, i)) for i in c['units']]
        rows.append(dict(cell=name, units=c['units'], gains=best[0], bandwidth_hz=best[1], ok=sum(r['ok'] for r in u), n=len(u), per=[int(r['ok']) for r in u], err=[r['err'] for r in u], buzz=[r['buzz'] for r in u], faults=[r['fault'] for r in u if r['fault']]))
    return rows


WANDER = (('moteus c1 as in TASKS.md', 1100), ('c1, quiet settings only', 200), ('c1, quiet settings + 16 averaged', 200), ('c1, quiet settings + 16 averaged', 1100), ('Revision E', 1100), ('Revision E', 200))


def perfect():
    """A perfect current source on the same confirmation units (fast simulator of studies/tasks): what the joint itself allows."""
    from independent.commercial.studies.tasks import study as TS
    out = []
    for j, d, units in (('cable', .5, FRESH), ('cable', .25, FRESH), ('tendon', .5, FRESH), ('tendon', .25, FRESH), ('tendon', .5, range(116, 132))):
        g = dict(recorded('c1, quiet settings only', 'force', j), dgain=d); u = [R.row(dict(task='force'), i, TS.evaluate('force', j, {**TS.IDEAL, **R.PAD, **g}, {}, [i], 'confirmation')[0], None) for i in units]
        out.append(dict(cell=f'force/{j}/perfect source/dgain {d}', units=list(units), gains=g, ok=sum(r['ok'] for r in u), n=len(u), per=[int(r['ok']) for r in u], err=[r['err'] for r in u]))
    for d, k in ((1., .3), (.5, .4)):
        g = dict(dgain=d, fv=200., igain=k, kscale=1.); u = [R.row(dict(task='nudge'), i, TS.evaluate('nudge', 'cable', {**TS.IDEAL, **R.PAD, **g}, {}, [i], 'confirmation')[0], None) for i in range(116, 128)]
        out.append(dict(cell=f'nudge/cable/perfect source/dgain {d}', units=list(range(116, 128)), gains=g, ok=sum(r['ok'] for r in u), n=12, per=[int(r['ok']) for r in u], err=[r['err'] for r in u]))
    return out


def chance(a, b):
    """Two-sided exact chance that units passing on one drive only split this unevenly by luck."""
    from math import comb
    x = sum(p and not q for p, q in zip(a, b)); y = sum(q and not p for p, q in zip(a, b)); n = x + y
    return x, y, min(1., 2 * sum(comb(n, k) for k in range(min(x, y) + 1)) / 2**n)


# ---- the direct check: how much does the real current wander when the shaft is locked and the drive is asked for a steady 100 mA?
def wander(opt, noise, bw, secs=.4, seed=5, **kw):
    f = fragment(opt, noise, bw, seed, **kw); board = OPTIONS[opt][0]; f['adapter'] = str(BUILD / f'front_{board}.so'); m = T.P
    c = bm.merge({'name': opt, 'seed': seed, 'duration_s': secs + .1, 'host_hz': 1000, 'motor': {'pole_pairs': 7, 'r_ohm': m['r'], 'l_h': m['l'], 'kt_nm_a': m['kt'], 'theta_e0_rad': .4}, 'bridge': {'rds_ohm': m['path']}, 'bus': {'v': m['v']},
                  'mech': {'mode': 'imposed', 'speed_rad_s': 0}, 'encoder': {'cpr': 16384}, 'config': {'i_max_a': 5, 'watchdog_s': .1}, 'commands': [{'t': 0, 'mode': 'current', 'iq_a': .1}]}, f)
    r = bm.run(c, trace=True, timeout=100)
    if not r.ok or r['tele_fault'] or r['options_refused'] or not r['enabled_end']: raise RuntimeError((r.err, r.get('tele_fault'), r.get('options_refused')))
    t, i = r.tr['t'], 1e3 * r.tr['iq']; s = t > .1; i = i[s]; dt = float(np.median(np.diff(t[s]))); f = np.fft.rfftfreq(len(i), dt); p = 2 * np.abs(np.fft.rfft(i - i.mean()) / len(i))**2
    return dict(mean=float(i.mean()), rms=float(i.std()), below100=float(np.sqrt(p[f <= 100].sum())), rate=1 / dt)


def main(a):
    if a[0] == 'work': work(a[1:])
    elif a[0] == 'save': rows = gather(); (HERE / 'results.json').write_text(json.dumps(dict(label='vendor code executed (moteus) or project code executed (Revision E) on our simulated motor, noise and joint', noise=dict(N.LEVELS), perfect_source=perfect(), rows=rows), separators=(',', ':')).replace('},{"cell"', '},\n{"cell"') + '\n'); print(len(rows), 'of', len(CELLS))
    elif a[0] == 'wander':
        out = HERE / 'wander.json'; rows = json.loads(out.read_text())['rows'] if out.exists() else []; have = {(r['option'], r['bandwidth_hz'], r['noise']) for r in rows}; t0 = time.time()
        for (o, w), nz in itertools.product(WANDER, (None, *NOISE)):
            nm = ' '.join(nz) if nz else 'none'
            if (o, w, nm) in have: continue
            if time.time() - t0 > 60: print('more left'); break
            v = [wander(o, nz, w, seed=s) for s in (5, 6, 7)]; rows.append(dict(option=o, bandwidth_hz=w, noise=nm, **{k: float(np.sqrt(np.mean([z[k]**2 for z in v]))) for k in ('mean', 'rms', 'below100')}))
        out.write_text(json.dumps(dict(label='code executed on our simulation; locked shaft, 100 mA asked, mA of real q-axis current, 3 seeds', rows=rows), indent=1) + '\n')
    else:
        for r in gather(): e = [v for v in r['err'] if v is not None]; print(f"{r['cell']:66s} {r['ok']:2d}/{r['n']} err50 {np.median(e) if e else 0:6.2f} bw {r['bandwidth_hz']} {''.join(map(str, r['per']))} {r['gains']}")
        by = {r['cell']: r['per'] for r in gather()}
        for k, v in by.items():
            if k.endswith('/Revision E'):
                for o in list(OPTIONS)[:3]:
                    w = by.get(k[:-10] + o)
                    if w: print(f"{k[:-11]:34s} Revision E only, other only, chance: {chance(v, w)}  {o}")
        print('unfinished', [f'{k}: {len(todo(k)[0])}' for k in CELLS if todo(k)[0]][:6])


if __name__ == '__main__': main(sys.argv[1:] or ['show'])
