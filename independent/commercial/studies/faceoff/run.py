"""Face-off runs. SPDX-License-Identifier: MIT. Each part writes studies/faceoff/results/<part>.json.
    QTIMEOUT=1500 bin/heavy python3 -u -m studies.faceoff.run tune       # development units, picks settings
    ... delay | clock | gain                                             # reading instant: coast tests, sensitivity, gain choice
    ... confirm | fine | noise | fixes | matched | large                    # confirmation units
confirm, fixes and matched were first run on units 0-11 with a wrong reading instant. They were rerun once on fresh units 12-23
with the instants of timing.py. fine, noise and large (held shaft, where the instant hardly matters) still use units 0-3.
"""
import json
import math
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from bench import bm
from studies.faceoff import measure as ms, setups as su, timing as tm

RES = Path(__file__).resolve().parent / 'results'
DEV, SEL, CONF = range(0, 2), range(0, 3), range(12, 24)


once, again_log = bm.run, []


def patient(*a, **k):
    """One second try after a failed process: a tune run lost one point while another job rebuilt files. Second failures stand."""
    r = once(*a, **k)
    if r.err:
        again_log.append(r.err[:200])
        time.sleep(5)
        r = once(*a, **k)
    return r


bm.run = patient


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, float) or type(x).__module__ == 'numpy':
        x = float(x)
        return float(f'{x:.4g}') if math.isfinite(x) else None
    return x


SHARD = None                                              # (i, n) runs every n-th job; (None, n) joins the pieces
PIECES = bm.OUT / 'faceoff' / 'shards'


def save(part, rows, **head):
    RES.mkdir(exist_ok=True)
    if SHARD and SHARD[0] is not None:
        PIECES.mkdir(parents=True, exist_ok=True)
        (PIECES / f'{part}.{SHARD[0]}.{SHARD[1]}.json').write_text(json.dumps([clean(r) for r in rows]))
        return
    rows = [clean(r) for r in rows]
    body = ',\n'.join('  ' + json.dumps(r, separators=(',', ':')) for r in rows)
    meta = json.dumps(dict(kind='vendor or project code executed on our simulated motor and board', command=f'bin/heavy python3 -m studies.faceoff.run {part}', **head))
    (RES / f'{part}.json').write_text(f'{{"head": {meta},\n "rows": [\n{body}\n]}}\n')


def load(part):
    return json.loads((RES / f'{part}.json').read_text())['rows']


def pool(fn, jobs):
    """Threads only wait for bench processes; bin/heavy allows four at once."""
    t, out = time.time(), []
    if SHARD:
        i, n = SHARD
        if i is None:
            piece = [json.loads((PIECES / f'{PART}.{k}.{n}.json').read_text()) for k in range(n)]
            return [piece[k % n][k // n] for k in range(len(jobs))]
        jobs = jobs[i::n]
    with ThreadPoolExecutor(bm.workers()) as p:
        for k, r in enumerate(p.map(lambda j: fn(*j), jobs)):
            out.append(r)
            if k % 20 == 0:
                print(k, len(jobs), round(time.time() - t), {a: b for a, b in r.items() if a in ('board', 'motor', 'unit', 'k')}, flush=True)
    return out


# ------------------------------------------------------------- tuning
def trial(b, m, k, stream, unit):
    opt = su.grid(b)[k]
    so, more = su.native(b, m, opt, unit=unit, stream=stream)
    d = ms.dynamics(so, m, more, freqs=ms.QUICK, rest=True)
    s = ms.step(so, m, 0, .2 * bm.MOTORS[m]['i_max_a'], more, seeds=2)
    c = ms.currents(so, m, more, speeds=(0, 1))
    return dict(board=b, motor=m, k=k, stream=stream, unit=unit, **d, over=s.get('over', 9), settle=s.get('settle'), band=max(v.get('band', 9) for v in c.values()), err=max(abs(v.get('err', 9)) for v in c.values()))


def rank(rows):
    """Screens first (under load), then response at rest up to the screen, then the least wander."""
    key = {}
    for k in sorted({r['k'] for r in rows}):
        z = [r for r in rows if r['k'] == k]
        good = sum(ms.verdict(r) for r in z)
        key[k] = (-good, -sum((r['bw_rest'] or 0) >= 1000 for r in z), sum(r['band'] for r in z))
    return sorted(key, key=key.get)


def tune():
    jobs = [(b, m, k, 'development', u) for b in su.BOARDS for m in su.MOTORS if su.usable(b, m) for k in range(len(su.grid(b))) for u in DEV if len(su.grid(b)) > 1]
    rows = pool(trial, jobs)
    group = lambda rr, b, m: [r for r in rr if (r['board'], r['motor']) == (b, m)]
    pairs = [(b, m) for b in su.BOARDS for m in su.MOTORS if group(rows, b, m)]
    again = pool(trial, [(b, m, k, 'selection', u) for b, m in pairs for k in rank(group(rows, b, m))[:2] for u in SEL])
    picks = {b: {m: {} for m in su.MOTORS if su.usable(b, m)} for b in su.BOARDS}
    for b, m in pairs:
        k = rank(group(again, b, m))[0]
        picks[b][m] = su.grid(b)[k]
        print(b, m, su.grid(b)[k])
    save('tune', rows + again, streams='development units 0-1 for the search, selection units 0-2 for the choice')
    (RES / 'picks.json').write_text(json.dumps(clean(picks), indent=1) + '\n')


def picks():
    return json.loads((RES / 'picks.json').read_text())


# ------------------------------------------------------------- when to read the current
def coast(b, gain, stream, unit, case, lead_ns):
    """Find one board's reading delay from its own encoder alone, then say what it was given."""
    m = 'M83' if su.usable(b, 'M83') else 'mj5208'
    opt = {**picks()[b][m], **({'csa_gain': gain} if b in ('c1', 'n1', 'x1', 'odrive') else {})}
    kw = dict(unit=unit, stream=stream, case=case, lead_ns=lead_ns)
    w0 = 200 if m == 'M83' else 250
    so, more = su.native(b, m, opt, **kw)
    off = tm.slowing(so, m, more, False, w0)
    d = tm.find(lambda x: tm.slowing(so, m, su.native(b, m, opt, **kw, wait_ns=x)[1], True, w0), off, tm.TICK_NS[b])
    return dict(board=b, gain=gain, stream=stream, unit=unit, case=case, lead_ns=lead_ns, delay_ns=d, design_late_ns=tm.late_ns(b, gain, case, lead_ns))


SCENES = ((1, 0), (0, 0), (2, 0), (1, 350), (1, 1000))      # (lag case, shunt lead in ns). 350: the least that docs/rev-e/CLOSED.md at b4a9646 uses
SCENE_UNITS = (2, 3)


def gains(b):
    g = {picks()[b][m].get('csa_gain', su.BOARDS[b]['gain']) for m in picks()[b]}
    return sorted(g | ({40} if b in ('c1', 'n1', 'x1') else {80} if b == 'odrive' else set()))


def delay():
    jobs = [(b, g, 'confirmation', u, 1, 0) for b in WAITS for g in gains(b) for u in CONF[:4]]
    jobs += [(b, picks()[b]['M83'].get('csa_gain', su.BOARDS[b]['gain']), 'development', u, c, l) for b in WAITS if b != 'edu' for u in SCENE_UNITS for c, l in SCENES]
    save('delay', pool(coast, jobs), stream='confirmation units 12-15 for the fixes, development units 2-3 for the sensitivity')


def scene(b, unit, case, lead_ns, moved):
    """Turning error on M83 for one assumption about the board, read as shipped or after the coast test."""
    opt = picks()[b]['M83']
    if b[:4] == 'reve':                                    # its own converter schedule, with the slowest amplifier and the same leads
        so, more = su.native(b, 'M83', opt, unit=unit)
        more = bm.merge(more, {'sense': {'bandwidth_hz': 250e3 if case == 2 else 1.06e6, **({'shunt_lead_s': lead_ns * 1e-9} if lead_ns else {})}})
    else:
        so, more = su.native(b, 'M83', opt, unit=unit, case=case, lead_ns=lead_ns, fixes=('timing',) if moved else ())
    return dict(board=b, unit=unit, case=case, lead_ns=lead_ns, moved=moved, cur=ms.currents(so, 'M83', more, speeds=(1, 3)))


def clock():
    save('clock', pool(scene, [(b, u, c, l, v) for b in ('c1', 'n1', 'x1', 'vesc6', 'odrive', 'reve', 'reve_new') for u in SCENE_UNITS for c, l in SCENES for v in ((0, 1) if b[:4] != 'reve' else (0,))]), stream='development units 2-3', motor='M83')


def gained(b, m, g, unit):
    opt = {**picks()[b][m], 'csa_gain': g}
    so, more = su.native(b, m, opt, unit=unit, stream='selection')
    d, c = ms.dynamics(so, m, more, freqs=ms.QUICK), ms.currents(so, m, more, speeds=(0, 1))
    s = ms.step(so, m, 0, .2 * bm.MOTORS[m]['i_max_a'], more, seeds=2)
    return dict(board=b, motor=m, k=g, unit=unit, **d, over=s.get('over', 9), band=max(v.get('band', 9) for v in c.values()), err=max(abs(v.get('err', 9)) for v in c.values()))


def gain():
    """Was gain 40 only chosen because the search gave it no extra lag? Same ranking, lag now depends on gain."""
    rows = pool(gained, [(b, m, g, u) for b in ('c1', 'n1', 'x1') for m in su.MOTORS for g in (20, 40) for u in SEL])
    best = {f'{b}/{m}': rank([r for r in rows if (r['board'], r['motor']) == (b, m)])[0] for b in ('c1', 'n1', 'x1') for m in su.MOTORS}
    print(best)
    save('gain', rows, stream='selection units 0-2', best=best)


# ------------------------------------------------------------- native confirmation
def report(b, m, tuning, unit, stream='confirmation'):
    opt = picks()[b][m] if tuning != 'maker' else su.MAKER[b]
    so, more = su.native(b, m, opt, unit=unit, stream=stream, long=tuning == 'long')
    p = bm.MOTORS[m]
    r = dict(board=b, motor=m, tuning=tuning, unit=unit, cur=ms.currents(so, m, more))
    so, warm = su.native(b, m, opt, unit=unit, stream=stream, long=tuning == 'long', drift=True)
    r['warm'] = ms.currents(so, m, warm, speeds=(0,), amps={'fine': p['fine_a']})['hold/fine']
    if unit < CONF[4]:
        s = ms.step(so, m, 0, .2 * p['i_max_a'], more)
        s2 = ms.step(so, m, .1 * p['i_max_a'], .2 * p['i_max_a'], more, w=p['speeds'][1])
        r.update(ms.dynamics(so, m, more), over=s.get('over', 9), settle=s.get('settle'), rise=s.get('rise'), over_turn=s2.get('over', 9), settle_turn=s2.get('settle'), first=ms.first(so, m, more))
    return r


def confirm():
    jobs = [(b, m, t, u) for t in ('maker', 'tuned', 'long') for b in su.BOARDS for m in su.MOTORS for u in CONF if su.usable(b, m) and (t != 'maker' or m in ('P', 'mj5208')) and (t == 'tuned' or u < CONF[0] + (4 if t == 'maker' or 'long' in su.BOARDS[b] else 0))]
    save('confirm', pool(report, jobs), stream='confirmation units 12-23 for tuned, 12-15 for maker settings and long dead time (dynamics 12-15)', noise_codes=.6)


def fines(b, m, tuning, unit):
    opt = picks()[b][m] if tuning != 'maker' else su.MAKER[b]
    so, more = su.native(b, m, opt, unit=unit, stream='confirmation')
    return dict(board=b, motor=m, tuning=tuning, unit=unit, **ms.fine(so, m, more))


def fine():
    save('fine', pool(fines, [(b, m, t, u) for t, n in (('tuned', 4), ('maker', 2)) for b in su.BOARDS for m in su.MOTORS for u in range(n) if su.usable(b, m)]), stream='confirmation units 0-3', noise_codes=.6)


# ------------------------------------------------------------- noise
NOISE = (.25, .5, 1., 2., 4.5, 9.)


def noisy(b, m, fix, n, unit):
    so, more = su.native(b, m, picks()[b][m], unit=unit, stream='confirmation', noise=n, fixes=('average', 'gain') if fix else ())
    c = ms.currents(so, m, more, speeds=(0, 1))
    r = dict(board=b, motor=m, fix=fix, noise=n, unit=unit, code_a=su.scale(b, m, more['options'])[0], band=max(v.get('band', 9) for v in c.values()), band_hold=c['hold/fine'].get('band'), live=min(v.get('live', 0) for v in c.values()))
    if unit < (1 if b[:4] == 'reve' else 2) and m in ('P', 'M83', 'mj5208') and not fix:
        f = ms.fine(so, m, more)
        r.update(step_pass=f.get('passed'), step_signs=f.get('signs'), step_mean=f.get('mean_change_a'), step_ci=f.get('ci95_a'))
    return r


def noise():
    jobs = [(b, m, f, n, u) for f in (0, 1) for b in su.BOARDS for m in su.MOTORS for n in NOISE for u in range(3) if su.usable(b, m) and not (f and b[:4] == 'reve')]
    save('noise', pool(noisy, jobs), stream='confirmation units 0-2 (steps 0-1, Revision E step 0 only)')


# ------------------------------------------------------------- cheap fixes
FIX = {'none': (), 'average': ('average',), 'gain': ('gain',), 'deadtime': ('deadtime',), 'timing': ('timing',), 'encoder': ('encoder',), 'fraction': ('fraction',), 'zero': (), 'all': ('average', 'fraction', 'gain', 'timing', 'encoder', 'deadtime')}
WAITS = ('c1', 'n1', 'x1', 'vesc6', 'edu', 'odrive')     # SimpleFOC on G431 already reads later than its lag: waiting cannot help


def fixed(b, m, fix, unit):
    p, opt = bm.MOTORS[m], picks()[b][m]
    todo = tuple(f for f in FIX[fix] if f != 'timing' or b in WAITS)
    kw = dict(unit=unit, stream='confirmation', noise=2., fixes=todo, drift=fix not in ('zero', 'all'))
    so, more = su.native(b, m, opt, **kw)
    c = ms.currents(so, m, more)
    r = dict(board=b, motor=m, fix=fix, unit=unit, cur=c)
    if unit < CONF[3] and fix in ('none', 'deadtime', 'all'):
        so, more = su.native(b, m, opt, **{**kw, 'drift': False})
        r.update(ms.dynamics(so, m, more))
        s = ms.step(so, m, 0, .2 * p['i_max_a'], more)
        r.update(over=s.get('over', 9), settle=s.get('settle'))
    return r


def fixes():
    jobs = [(b, m, f, u) for f in FIX for b in su.BOARDS for m in ('P', 'M83', 'mj5208') for u in CONF[:4] if su.usable(b, m) and not (f == 'timing' and b not in WAITS + ('reve', 'reve_new')) and not (b == 'reve_new' and f != 'none' and f != 'zero') and not (b == 'reve' and f in ('average', 'gain', 'timing'))
            and (f != 'fraction' or b in ('c1', 'n1', 'x1')) and (f != 'gain' or b == 'odrive')]   # the best settings already use moteus's highest gain
    save('fixes', pool(fixed, jobs), stream='confirmation units 12-15 (dynamics 12-14)', noise_codes=2., warm_k=35)


# ------------------------------------------------------------- identical electronics
def same(name, m, unit):
    so, more = su.matched(name, m, unit=unit, stream='confirmation')
    p = bm.MOTORS[m]
    r = dict(board=name, motor=m, unit=unit, cur=ms.currents(so, m, more))
    if unit < CONF[4]:
        s = ms.step(so, m, 0, .2 * p['i_max_a'], more)
        r.update(ms.dynamics(so, m, more), over=s.get('over', 9), settle=s.get('settle'), first=ms.first(so, m, more))
    return r


def matched():
    save('matched', pool(same, [(n, m, u) for n in su.MATCH for m in su.MOTORS for u in CONF]), stream='confirmation units 12-23 (dynamics 12-15)', electronics='80.6 mA per code, 0.6 code, 200 ns, 4 nF')


# ------------------------------------------------------------- high current: iron saturation
CURVE = [[10, .985], [20, .95], [30, .9], [40, .845], [50, .79], [60, .74]]   # share of torque per ampere kept. Rounded from the U8Lite measurement and two maker fits, docs/independent-commercial/EVIDENCE-MOTORS.md


def keep(i):
    """As the bench does it: torque, not the share, is joined by straight lines."""
    x, y = [0.] + [c[0] for c in CURVE], [0.] + [c[0] * c[1] for c in CURVE]
    if i <= 0:
        return CURVE[0][1]
    k = next((k for k in range(1, len(x)) if i <= x[k]), len(x) - 1)
    return (y[k - 1] + (y[k] - y[k - 1]) * (i - x[k - 1]) / (x[k] - x[k - 1])) / i


def big(b, m, table, unit):
    """Ask for the torque that the board's largest current would give if iron never saturated, times 0.7."""
    p, k = bm.MOTORS[m], su.BOARDS[b]
    top = min(p['i_max_a'], k['amps'])
    want = .7 * top                                      # amperes at the small-signal torque constant
    ask = want
    if table:                                            # invert the measured curve: what a stored table does
        for _ in range(60):
            ask = want / keep(ask)
    opt = {**picks()[b][m], **({'csa_gain': 40} if b == 'odrive' else {'servo.fet_junction_hot_start': 0} if b in ('n1', 'x1') else {})}   # ODrive's gain 80 cannot read above 41 A; moteus assumes hot transistors for its first seconds
    so, more = su.native(b, m, opt, unit=unit, stream='confirmation')
    more = bm.merge(more, {'motor': {'flux_half_a': None, 'torque_curve': CURVE, 'l_half_a': 1.0 * p['i_max_a']}})
    ask = min(ask, top)
    r = dict(board=b, motor=m, table=table, unit=unit, want_a=want, ask_a=ask, cur=ms.one(so, m, ask, 0, more))
    r['torque_frac'] = (r['cur'].get('tq', math.nan) + ask) / want
    s = ms.step(so, m, .8 * ask, ask, more, seeds=2)
    return dict(r, over=s.get('over', 9), settle=s.get('settle'))


def large():
    save('large', pool(big, [(b, m, t, u) for b in su.BOARDS for m in ('M83', 'mj5208') for t in (0, 1) for u in range(2) if su.usable(b, m)]), stream='confirmation units 0-1', curve=CURVE)


# ------------------------------------------------------------- where the remaining M83 errors come from
def cause(kind, b, unit):
    if kind == 'dead time, 12 A at 96 rad/s':              # after the coast test: own dead time against almost none
        so, more = su.native(b, 'M83', picks()[b]['M83'], unit=unit, fixes=('timing',))
        other = bm.merge(more, {'bridge': {'deadtime_s': 20e-9}})
        a, w = 12, 96
    else:                                                  # after all changes: own gate delays against equal ones
        so, more = su.native(b, 'M83', picks()[b]['M83'], unit=unit, stream='confirmation', noise=2., fixes=FIX['all'])
        mid = [sum(more['bridge']['prop_on_s']) / 3] * 3
        other = bm.merge(more, {'bridge': {'prop_on_s': mid, 'prop_off_s': mid}})
        a, w = .05, 0
    return dict(kind=kind, board=b, unit=unit, err=ms.one(so, 'M83', a, w, more).get('err'), without=ms.one(so, 'M83', a, w, other).get('err'))


def causes():
    save('causes', pool(cause, [('dead time, 12 A at 96 rad/s', b, u) for b in ('vesc6', 'odrive') for u in SCENE_UNITS] + [('uneven gate delays, 50 mA at rest', b, u) for b in ('n1', 'vesc6') for u in CONF[:4]]), stream='development units 2-3 for dead time, confirmation units 12-15 (already open) for gate delays', motor='M83')


# ------------------------------------------------------------- may the held-shaft runs stand?
def recheck(kind, b, m, *k):
    """Repeat a stored held-shaft point with the corrected reading instants."""
    if kind == 'noise':
        f, n, u = k
        old = next(r for r in load('noise') if (r['board'], r['motor'], r['fix'], r['noise'], r['unit']) == (b, m, f, n, u))['band_hold']
        so, more = su.native(b, m, picks()[b][m], unit=u, stream='confirmation', noise=n, fixes=('average', 'gain') if f else ())
        new = ms.one(so, m, bm.MOTORS[m]['fine_a'], 0, more).get('band')
    elif kind == 'fine':
        old, new = next(r for r in load('fine') if (r['board'], r['motor'], r['tuning'], r['unit']) == (b, m, 'tuned', k[0]))['passed'], fines(b, m, 'tuned', k[0]).get('passed')
    else:
        old, new = next(r for r in load('large') if (r['board'], r['motor'], r['table'], r['unit']) == (b, m, *k))['torque_frac'], big(b, m, *k)['torque_frac']
    return dict(kind=kind, board=b, motor=m, key=list(k), old=old, new=new)


def held():
    save('held', pool(recheck, [('noise', 'n1', 'M83', 0, 2., 0), ('noise', 'n1', 'M83', 1, 4.5, 0), ('noise', 'vesc6', 'M83', 0, 2., 0), ('noise', 'vesc6', 'M83', 1, 4.5, 1), ('noise', 'odrive', 'mj5208', 1, 4.5, 0), ('noise', 'x1', 'P', 0, 1., 0),
                                ('noise', 'edu', 'mj5208', 0, 4.5, 0), ('noise', 'sfoc', 'mj5208', 0, 4.5, 0), ('noise', 'c1', 'P', 1, 4.5, 0), ('fine', 'n1', 'M83', 1), ('fine', 'vesc6', 'M83', 1), ('fine', 'odrive', 'mj5208', 1), ('fine', 'edu', 'P', 1),
                                ('fine', 'sfoc', 'mj5208', 1), ('large', 'n1', 'M83', 0, 0), ('large', 'vesc6', 'M83', 0, 0)]), stream='confirmation units 0-1, already open')


if __name__ == '__main__':
    for part in sys.argv[1:]:                              # 'fixes', or 'fixes@3/20' for a 20th of it, then 'fixes@join/20'
        t = time.time()
        part, _, piece = part.partition('@')
        PART, SHARD = part, None
        if piece:
            a, n = piece.split('/')
            SHARD = (None if a == 'join' else int(a), int(n))
        {f.__name__: f for f in (tune, confirm, fine, noise, fixes, matched, large, delay, clock, gain, held, causes)}[part]()
        print(part, round(time.time() - t), 's', 'retries', len(again_log), again_log[:3], flush=True)
