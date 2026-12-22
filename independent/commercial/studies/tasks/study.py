"""Removal studies: start from an ideal controller, take away one thing at a time, retune, and score the task.
Run: bin/heavy python3 -m independent.commercial.studies.tasks.study [task ...], or `study small task/joint`, `study host task/joint` with bin/light   (from the repository root, PYTHONPATH=.)
SPDX-License-Identifier: MIT. Our simulation. Tuned on development units, reported on selection units."""
import fcntl, json, math, sys, time
from multiprocessing import Pool
import numpy as np
from independent.commercial.studies.tasks import tasks as T

DEV, SEL = 6, 32
CONTACT = ('force', 'slip', 'detect', 'wall', 'soft', *T.PROF)
IDEAL = dict(loop_hz=100000)


def evaluate(task, joint, lw, act, units, stream, thr=None, keep=False, hard=None):
    out = []
    for i in units:
        x = T.unit(task, joint, stream, i, hard=hard); p = T.law(task, joint, x=x, thr=thr, **lw); out.append(T.trial(task, x, p, lambda x, p, free: T.ideal(x, p, free=free, **act)))
    return out


def threshold(task, joint, lw, act):
    """Contact threshold: 1.3 times the worst false reading while moving freely on development units, never below the task's floor."""
    if task not in ('detect', 'wall', 'soft') or lw.get('sensor'): return None
    m = 0.
    for i in range(DEV):
        x = T.unit(task, joint, 'development', i); r = T.ideal(x, T.law(task, joint, x=x, thr=1e9, **lw), free=True, **act); m = max(m, r.get('resmax', 9.) if not r['err'] else 9.)
    return max(.05 if task == 'detect' else 2., 1.3 * m)


def tune(task, joint, lw, act, start=None, hard=None, low=()):
    """Coordinate descent on development units: two passes from default gains, or one pass over 4 units from gains already found."""
    dev, passes = (4, 1) if start else (DEV, 2); g = dict(dgain=1., fv=1000., igain=1., kscale=1.); g.update(start or {})
    grid = dict(dgain=(*low, .12, .25, .5, 1, 2), fv=(200., 1000., 3000.))
    if lw.get('sensor') and task in ('force', 'slip', 'wall', 'soft', *T.PROF) or task == 'hold': grid['igain'] = (.03, .1, .3, 1, 3)
    if task in ('track', 'hold', 'detect', 'land', 'balance'): grid['kscale'] = (.3, 1, 2.5, 6, 15)
    memo = {}
    def J(h):
        k = tuple(sorted(h.items()))
        if k not in memo:
            w = {**lw, **h}; thr = threshold(task, joint, w, act); memo[k] = (np.mean([T.cost(task, s) for s in evaluate(task, joint, w, act, range(dev), 'development', thr, hard=hard)]), thr)
        return memo[k][0]
    for _ in range(passes):
        old = dict(g)
        for k, vals in grid.items(): g[k] = min(vals, key=lambda v: J({**g, k: v}))
        if g == old: break
    J(g); return g, memo[tuple(sorted(g.items()))][1]


def summary(rows):
    f = lambda k: np.array([r.get(k, math.nan) for r in rows], float); q = lambda a, u: float(np.nanquantile(a, u)) if np.isfinite(a).any() else None
    e, p = f('err'), f('peak'); return dict(n=len(rows), ok=int(sum(r['ok'] for r in rows)), err50=q(e, .5), err95=q(e, .95), peak50=q(p, .5), peak95=q(p, .95), buzz50=q(f('buzz'), .5), lost=int(np.isnan(e).sum()), per=[int(r['ok']) for r in rows])


def cells(task, joint):
    """(group, label, law settings, actuator defects, retune?)"""
    c = []; bases = [('pad', dict(sensor='perfect')), ('none', dict(comp=1))] if task in CONTACT else [('none', dict(comp=1) if task == 'track' else {})]
    for tag, b in bases:
        add = lambda g, l, lw=None, act=None, re=False: c.append((f'{g}/{tag}', l, {**IDEAL, **b, **(lw or {})}, act or {}, re))
        add('ideal', 0)
        for v in (.005, .02, .08, .2): add('bias', v, act=dict(bias=v)); add('noise', v, act=dict(noise=v))
        for v in (1000, 500, 200, 100, 50): add('bandwidth', v, act=dict(bw=v), re=True)
        if tag == 'none' and task in CONTACT and task != 'detect': continue   # these questions are asked once, with the pad sensor
        for v in (20000, 10000, 5000): add('rate', v, dict(loop_hz=v), dict(calc=1), True)
        for v in (14, 12, 10): add('bits', v, act=dict(bm=v), re=True)
        for v in (.001, .002, .005, .010): add('host_outer', v, dict(where=1, delay=v), re=True); add('host_all', v, dict(where=2, delay=v), re=True)
        add('place', 'output', dict(place=1), dict(bo=14, bm=14), True); add('place', 'both', dict(place=2), dict(bo=14, bm=14), True)
    if task in CONTACT:
        for s in ('hx711_80', 'nau7802_320', 'ads1220_1k', 'ads1220_2k'): c.append(('sensor', s, {**IDEAL, 'sensor': s}, {}, True)); c.append(('sensor', s + '+friction', {**IDEAL, 'sensor': s, 'comp': 1}, {}, True))
    c.append(('sensor', 'none', dict(IDEAL), {}, True))
    # a realistic purchased drive, all defects at once: 20 mA bias and noise, 1 kHz current loop, 20 kHz rate, 14 bits, 1 kHz host 2 ms late
    real = dict(bias=.02, noise=.02, bw=1000, calc=1, bm=14); lw = dict(loop_hz=20000, where=1, delay=.002)
    for s in ((None, 'nau7802_320', 'ads1220_1k') if task in CONTACT else (None,)): c.append(('bought', s or 'none', {**lw, 'sensor': s, 'comp': 1 if task in CONTACT + ('track',) else 0}, real, True))
    return c


SMALL = {'bias': (.005, .02, .08, .2), 'noise': (.02, .08, .2), 'bandwidth': (1000, 200, 50), 'rate': (5000,), 'bits': (12, 10), 'host_outer': (.001, .005, .010), 'host_all': (.001, .005, .010)}


def small(cs):
    """The short version: fewer steps per ladder and fewer units."""
    out = []
    for g, l, lw, act, re in cs:
        k, _, tag = g.partition('/')
        if k in SMALL and l not in SMALL[k] or k == 'place' or 'friction' in str(l) or l == 'ads1220_2k': continue
        out.append((g, l, lw, act, re))
    return out


def one(job, pick=lambda c: c, sel=SEL):
    task, joint = job; t0 = time.time(); rows = []; base = {}
    for group, label, lw, act, re in pick(cells(task, joint)):
        tag = group.split('/')[-1]
        if group.startswith('ideal') or re or tag not in base:
            g, thr = tune(task, joint, lw, act, base.get(tag, (None, None))[0])
            if group.startswith('ideal'): base[tag] = (g, thr)
        else: g, thr = base[tag]
        if not re and not group.startswith('ideal') and lw.get('sensor') is None: thr = threshold(task, joint, {**lw, **g}, act)
        rows.append(dict(task=task, joint=joint, group=group, label=label, gains=g, thr=thr, **summary(evaluate(task, joint, {**lw, **g}, act, range(sel), 'selection', thr))))
    return job, rows, time.time() - t0


def save(res):
    """Merge finished (task, joint) sets into removal.json; a set with more units replaces one with fewer."""
    out = T.HERE / 'removal.json'; old = json.loads(out.read_text())['rows'] if out.exists() else []; done = {(r['task'], r['joint']) for r in res}
    rows = [r for r in old if (r['task'], r['joint']) not in done] + res
    out.write_text(json.dumps(dict(label='our simulation', units='selection units, n per row; first gains tuned on 6 development units, retuned on 4', rows=rows), separators=(',', ':')).replace('},{"task"', '},\n{"task"') + '\n')


def host_again(task, joint, sel=12):
    """Redo the rows with a robot computer in the loop. The law once summed the force error 20 times too slowly there (see law.hpp),
    and the search stopped at a damping real drives had to go below. Full search from three starts on all development units."""
    out = T.HERE / 'removal.json'; rows = [r for r in json.loads(out.read_text())['rows'] if (r['task'], r['joint']) == (task, joint) and r['group'].startswith('host_')]; new = []
    for r in rows:
        b = dict(sensor='perfect') if r['group'].endswith('/pad') else dict(comp=1) if task in CONTACT + ('track',) else {}
        lw = {**IDEAL, **b, 'where': 1 if 'outer' in r['group'] else 2, 'delay': r['label']}; best = (9e9,)
        for v in (.3, 1, 3):
            g, thr = tune(task, joint, lw, {}, dict(igain=v) if b.get('sensor') else dict(dgain=v / 3), low=(.03, .06)); c = float(np.mean([T.cost(task, s) for s in evaluate(task, joint, {**lw, **g}, {}, range(DEV), 'development', thr)])); best = min(best, (c, sorted(g.items()), thr), key=lambda z: z[0])
        g = dict(best[1]); new.append(dict(task=task, joint=joint, group=r['group'], label=r['label'], gains=g, thr=best[2], redone='fixed host sum, full search', **summary(evaluate(task, joint, {**lw, **g}, {}, range(sel), 'selection', best[2]))))
        print(task, joint, r['group'], r['label'], r['ok'], '->', new[-1]['ok'], flush=True)
    with open(str(T.OUT / 'removal.lock'), 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); d = json.loads(out.read_text()); key = lambda r: (r['task'], r['joint'], r['group'], r['label']); got = {key(r): r for r in new}
        d['rows'] = [got.get(key(r), r) for r in d['rows']]; out.write_text(json.dumps(d, separators=(',', ':')).replace('},{"task"', '},\n{"task"') + '\n')


if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == 'host':   # one thread, up to about a minute per task/joint
        for a in args[1:]: host_again(*a.split('/'))
        sys.exit()
    if args and args[0] == 'small':   # one thread, about 20 s per task/joint; fits bin/light a few at a time
        for a in args[1:]:
            job, rows, dt = one(tuple(a.split('/')), small, 12); save(rows); print(job, len(rows), round(dt), 's', 'ideal', [r['ok'] for r in rows if r['group'].startswith('ideal')], flush=True)
        sys.exit()
    jobs = [(t, j) for t in args or [k for k in T.KIND if k not in T.PROF] for j in T.JOINTS[t] if not j.startswith('x_') and (t != 'soft' or j == 'planetary')]
    with Pool(4) as pool:
        for job, rows, dt in pool.imap_unordered(one, jobs):
            save(rows); print(job, len(rows), round(dt), 's', 'ideal', [r['ok'] for r in rows if r['group'].startswith('ideal')], flush=True)
