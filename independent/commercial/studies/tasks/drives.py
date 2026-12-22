"""The same tasks with real controller code in the switched-motor bench, next to an ideal controller on the same units.
Run: bin/heavy python3 -m independent.commercial.studies.tasks.drives [task/joint ...]   SPDX-License-Identifier: MIT.
Vendor code executed on OUR simulated motor, board noise and joint. Gains tuned per drive on development units."""
import fcntl, json, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from independent.commercial.bench import bm
from independent.commercial.studies.tasks import tasks as T, study as S

OUTER = dict(where=1, delay=.001, native=1)      # force and motion law on a 1 kHz computer, 1 ms late; stiffness and damping in the drive
ALL = dict(where=2, delay=.001)                  # everything on that computer; the drive only makes torque
LOCAL = dict(where=0)
# name: bench library, law placement, transistor stage, dead time, options, surrogate used for first gains
DRIVES = {
    'Revision E, 400 ns': ('reve', LOCAL, 'reve_held', 400e-9, {}, dict(bw=1100, calc=1, bm=14), 20000),
    'Revision E, 50 ns': ('reve', LOCAL, 'reve_held', 50e-9, {}, dict(bw=2000, calc=1, bm=14), 20000),
    'moteus, stock': ('moteus', OUTER, 'moteus', None, {}, dict(bw=1100, calc=1, bm=14), 20000),
    'moteus, own task loop': ('moteus', dict(where=0, native=1), 'moteus', None, {}, dict(bw=1100, calc=1, bm=14), 20000),
    'moteus, torque from host': ('moteus', ALL, 'moteus', None, {}, dict(bw=1100, calc=1, bm=14), 20000),
    'VESC, torque from host': ('vesc', ALL, 'vesc6', None, {'cc_min_current': 0}, dict(bw=1100, calc=1, bm=14), 20000),
    'moteus, stock, gain 40': ('moteus', OUTER, 'moteus', None, {'csa_gain': 40}, dict(bw=1100, calc=1, bm=14), 20000),   # finer current reading, half the range; only for the small motor
    'ODrive 0.5.6': ('odrive', OUTER, 'odrive36', None, {}, dict(bw=600, calc=1, bm=14), 10000),
}
MOTEUS = {'finger': ('moteus', 'moteus_c1', 231e-9), 'limb': ('moteus', 'moteus_c1', 231e-9), 'leg': ('moteus_x1', 'moteus_x1', 875e-9)}   # which board suits the current; longest dead time its loss fit implies (bench README)


def setup(name, task, joint='', big=False):
    """Which build suits the job. `big` asks for the 60 A class boards on a fingertip, to show what the wrong board size costs."""
    lib, place, stage, dead, opt, sur, rate = DRIVES[name]; fam = 'leg' if big else 'finger' if task in T.FINGERS else 'leg' if task in ('land', 'balance') else 'limb'
    if lib == 'reve': lib = 'reve_small' if fam == 'finger' else 'reve_heavy'
    if lib == 'moteus': lib, stage, dead = MOTEUS[fam]; opt = {**opt, 'servo.fet_junction_hot_start': 0}
    return lib, place, dict(stage=stage, dead=dead, more={'options': opt}), sur, rate


WARM = {'thermal': {'ambient_c': 60}, 'sense': {'cal_temp_c': 25}}   # the harness learns a zero at 25 C and the board works at 60 C. UNFAIR as a comparison: only Revision E's adapter uses that zero; moteus measures its own at start, at 60 C. recheck.py runs both cases.


# Full span of the small-motor current reading, A: 3.3 V / (shunt x gain), or 5 V for Revision E (adapters' board() functions).
SPAN = {'Revision E, 400 ns': 20, 'Revision E, 50 ns': 20, 'moteus, stock, gain 40': 41.25, 'ODrive 0.5.6': 165, 'VESC, torque from host': 330}


def bench_rows(name, task, joint, lw, thr, stream, units, hard=None, warm=False, big=False):
    lib, _, kw, _, _ = setup(name, task, joint, big)
    if warm: kw['more'] = bm.merge(kw['more'], WARM); kw['span'] = SPAN.get(name, 82.5)   # cold runs measure their own zeros first, so the span matters only for drift
    def f(i):
        x = T.unit(task, joint, stream, i, hard=hard); p = T.law(task, joint, x=x, thr=thr, **lw); flt = []
        def go(x, p, free): r = T.bench(lib, x, p, free=free, **kw); flt.append(r.get('fault')); return r
        s = T.trial(task, x, p, go); s['fault'] = flt[0]; return s
    return [f(i) for i in units]


def fit(name, task, joint, b, hard=None, big=False):
    """First gains from the fast simulator with this drive's rough speed, then a check of damping and trim on the real code."""
    _, place, _, sur, rate = setup(name, task, joint); lw = {**b, **place, 'loop_hz': rate}
    g, thr = S.tune(task, joint, lw, sur, hard=hard); best = None
    trims = [(1, 1), (.4, 1)] if (b.get('sensor') and task != 'detect') or task == 'hold' else [(1, 1), (1, 1.6), (1, 2.5)] if thr else [(1, 1)]   # integral gain, or contact threshold
    pairs = [(d, 1) for d in (1, .5, .25)]
    if task in ('track', 'hold') and place.get('native'): pairs += [(max(1, .5 / g['dgain']), s / g['kscale']) for s in (1, 2, 4)]   # the fast simulator can pick a stiffness that rings on real code; also try softer, well-damped settings
    for d, s in pairs:
        for e, m in trims:
            h = {**g, 'dgain': g['dgain'] * d, 'igain': g['igain'] * e, 'kscale': g['kscale'] * s}; th = thr and thr * m
            c = float(np.mean([T.cost(task, s) for s in bench_rows(name, task, joint, {**lw, **h}, th, 'development', range(3), hard, big=big)])); best = min(best or (9e9,), (c, d, e, m, s, h, th), key=lambda z: z[0])
    return lw, best[5], best[6]


def compare(task, joint, tag, b, names, units, stream='confirmation', hard=None, warm=False, big=False):
    rows = []; lw = {**S.IDEAL, **b}; g, thr = S.tune(task, joint, lw, {}, hard=hard)
    rows.append(dict(task=task, joint=joint, set=tag, drive='ideal', gains=g, thr=thr, **S.summary(S.evaluate(task, joint, {**lw, **g}, {}, units, stream, thr, hard=hard))))
    def go(n):
        t0 = time.time(); lw, g, thr = fit(n, task, joint, b, hard, big); r = bench_rows(n, task, joint, {**lw, **g}, thr, stream, units, hard, warm, big)
        z = dict(task=task, joint=joint, set=tag, drive=n, gains=g, thr=thr, faults=[s['fault'] for s in r if s['fault']], **S.summary(r))
        print(task, joint, tag, n, z['ok'], '/', z['n'], *(f'{k} {z[k] if z[k] is None else round(z[k], 3)}' for k in ('err50', 'err95', 'peak50', 'peak95', 'buzz50')), z['faults'], round(time.time() - t0, 1), 's', flush=True); return z
    with ThreadPoolExecutor(bm.workers()) as ex: return rows + list(ex.map(go, names))


PLAN = [(t, j, s) for t, j, s in (r.split('/') for r in """wall/cable/pad land/planetary8/none force/cable/pad detect/cable/none balance/direct/none track/planetary/none wall/planetary/pad force/direct/none slip/cable/pad force/cable/none force/direct/pad force/tendon/pad slip/tendon/pad
detect/cable/pad detect/direct/none wall/direct/pad wall/direct/none soft/planetary/pad hold/cable/none
land/planetary10/none land/planetary12/none
force/x_bare/none force/x_bare/trim force/x_bare/none-warm force/x_bare/trim-warm force/x_bare/pad force/x_lowl/none force/x_lowl/trim force/x_lowl/pad force/x_lowl/none-bigboard force/x_lowl/pad-bigboard detect/x_bare/none force/cable/trim""".split())]


def main(args):
    """Each argument is task/joint/set, optionally followed by @part-of-a-drive-name. Results are merged into drives.json."""
    n = 12; out = T.HERE / 'drives.json'
    for task, joint, tag in PLAN:
        hit = [a for a in args if a.split('@')[0] == f'{task}/{joint}/{tag}']
        if args and not hit: continue
        kind, warm = tag.split('-')[0], tag.endswith('warm'); b = dict(sensor='ads1220_1k') if kind == 'pad' else dict(comp=1) if task in S.CONTACT + ('track',) else {}
        if kind == 'trim': b['trim'] = True
        names = [k for k in DRIVES if not (task in ('land', 'balance') and k == 'ODrive 0.5.6') and not ('gain 40' in k and not (task == 'force' and joint == 'x_bare'))]
        if hit and '@' in hit[0]: names = [k for k in names if hit[0].split('@')[1] in (k, *k.split(', ')[1:]) or hit[0].split('@')[1] in k and not hit[0].endswith('stock')]
        new = compare(task, joint, tag, b, names, range(n), warm=warm, big=tag.endswith('bigboard')); have = {(r['task'], r['joint'], r['set'], r['drive']) for r in new}
        with open(str(T.OUT / 'drives.lock'), 'w') as lk:
            fcntl.flock(lk, fcntl.LOCK_EX); rows = json.loads(out.read_text())['rows'] if out.exists() else []
            rows = [r for r in rows if (r['task'], r['joint'], r['set'], r['drive']) not in have] + new
            out.write_text(json.dumps(dict(label='vendor or project code executed on our simulated motor; "ideal" is our simulation', units=f'{n} confirmation units, gains tuned on development units', rows=rows), separators=(',', ':')).replace('},{"task"', '},\n{"task"') + '\n')


if __name__ == '__main__':
    main(sys.argv[1:])
