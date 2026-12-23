"""Rules, wiring and scores of ROBOTSTOP.md. SPDX-License-Identifier: MIT. OUR SIMULATION.

    independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.robotstop.study PART STREAM FIRST COUNT      from the repository's top folder -> results/PART-STREAM.json
    python3 -B -m independent.commercial.studies.robotstop.study report                                                        puts the saved tables into the page

One robot = one draw of friction, play, gear stiffness, masses, sensor errors and brakes. For each robot and task ONE random moment; every rule meets the same robot, joint and moment."""
import hashlib, json, math, os, sys, time, zlib
from multiprocessing import Pool
import numpy as np
from . import ARM, HERE, WORK, LEG, NAMES, REST0, WIRING, Bot, task, SEEDS
from . import version
OUT = HERE / 'results'; AFTER = 4.; LATER = 1.2                                      # s watched after the stop, and after a fall
RULES = {'carry on': dict(policy='carry'), 'all brake': dict(policy='brake'), 'hold still': dict(policy='hold'), 'settle': dict(policy='settle'), 'settle, crouch': dict(policy='settle', then='sink'), 'settle, lower hands': dict(policy='settle', then='lower'),
         'settle, brake': dict(policy='settle', lock=1.), 'settle fast': dict(policy='settle', haste=1.5), 'settle very fast': dict(policy='settle', haste=2.), 'settle x3': dict(policy='settle', haste=3.), 'settle fast, wide': dict(policy='settle', haste=2., place=1.), 'settle, finish step': dict(policy='settle', how='finish'), 'settle, undo step': dict(policy='settle', how='undo')}
TASKS = ('stand', 'crouch', 'lift:a', 'lift:b', 'step:a', 'step:b'); DROP = 1.                              # m/s: a hand going down faster than after 50 mm of free fall counts as a dropped load. OUR CHOICE


def pick(u, what, salt=0): return np.random.default_rng([SEEDS[u[0]], u[1], zlib.crc32(what.encode()), salt])
def joints(u, what):
    """Which joints stop. Stepping: every leg joint, both sides. Else one side, drawn by lot."""
    if what == 'step': return [n for n in NAMES[:12]]
    s = ('left', 'right')[pick(u, what, 1).integers(2)]; return [f'{s}_{j}' for j in LEG + (list(ARM) if what == 'lift' else [])]
def one(b, t0, joint, sort, rule, shove=None, **k):
    b.back(); shove and b.push(t0 + 2., shove[0], shove[1]); b.strike(t0, joint, sort, **{**RULES[rule], **k})
    try:
        while b.t < t0 + AFTER - 1e-9:
            b.go(min(t0 + AFTER, b.t + .25)); z = b.state()
            if z['fell'] >= 0 and b.t > z['fell'] + LATER: break
        err = None
    except RuntimeError as e: z = b.state(); err = str(e)
    r = {a: round(z[c], 3) for a, c in dict(hv='hand_v', hd='hand_down', sink='hand_sink', bv='body_v', fv='foot_v', J='work_j', trips='trips', tilt='tilt_max', slip='slipped', reach='reach', hit='hit_v', head='head_v', nm='leg_nm').items()}
    return r | dict(fell=round(z['fell'] - t0, 3) if z['fell'] >= 0 else None, end=round(z['tilt'], 3), v=round(z['speed'], 3)) | ({} if not err else dict(cut_short=round(z['t'] - t0, 3)) if z['fell'] >= 0 else dict(error=err))      # cut_short: the drive model gave up while the fallen robot thrashed
def moment(u, what, n=0, want=None):
    a, b = task(what)[5]; g = pick(u, what, 2 + n)
    while True:
        t = REST0 + float(g.uniform(a, b))
        if want is None or phase(what, t) == want: return t
def role(what, t, j):
    """Of a leg joint: is its foot in the air, does it carry the robot alone, or do both feet stand?"""
    R, pdt, *_ = task(what); r = R[int((t - REST0) / pdt)]; me = NAMES.index(j) // 6
    if NAMES.index(j) >= 12: return 'arm'
    return 'both stand' if 0 < r[55] < 1 else 'carrying leg' if (r[55] == 1) == (me == 0) else 'lifted leg'
def phase(what, t):
    R, pdt, *_ = task(what); r = R[int((t - REST0) / pdt)]; return 'air' if r[59] > 1e-4 or r[65] > 1e-4 else 'one foot loaded' if r[55] in (0., 1.) else 'both feet'
def robot(a):
    """Everything one robot goes through at one task: [(joint, sort, rule, wiring, ...)] -> rows."""
    u, what, sorts, rules, wirings, n, more = a; what, _, half = what.partition(':'); t0 = moment(u, what, n, more.get('phase')); b = Bot(what, u); out = []
    if not b.go(t0 - .004, stop=True): return [dict(u=u[1], task=what, sound=False)]
    b.save()
    js = more.get('joints') or joints(u, what); js = js[:6] if half == 'a' else js[6:] if half == 'b' else js
    for j in js:
        for s in sorts:
            for w in wirings:
                for r in rules: out.append(dict(u=u[1], task=what, t0=round(t0, 3), phase=phase(what, t0), role=role(what, t0, j), joint=j, sort=s, wiring=w, rule=r, **one(b, t0, j, s, r, wiring=w, **(dict(shove=(more['shove'], (0, 90, 180, 270)[u[1] % 4])) if 'shove' in more else {}), **more.get('strike', {}))))
    return out


def bound(k, n, a=.05):
    """Exact 95 % limits (Clopper and Pearson) for k of n robots, by bisection on the binomial sum."""
    def tail(p, lo): return sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in (range(k, n + 1) if lo else range(0, k + 1)))
    def solve(lo):
        x, y = 0., 1.
        for _ in range(50):
            m = .5 * (x + y)
            if (tail(m, lo) < a / 2) == lo: x = m
            else: y = m
        return x
    return (0. if k == 0 else solve(True)), (1. if k == n else solve(False))
def tally(rows, *keys):
    """Per group: falls, dropped loads, and robots that never fell with exact limits."""
    g = {}
    for r in rows:
        if r.get('sound', True): g.setdefault(tuple(r[k] for k in keys), []).append(r)
    o = {}
    for k, v in g.items():
        by = {}
        for r in v: by.setdefault(r['u'], []).append(r['fell'] is None and 'error' not in r)
        good = sum(all(x) for x in by.values()); q = lambda n, p: float(np.percentile([r[n] for r in v], p)); up = [r for r in v if r['fell'] is None]
        o[k] = dict(trials=len(v), falls=sum(r['fell'] is not None for r in v), errors=sum('error' in r for r in v), robots=len(by), never=good, lim=[round(x, 3) for x in bound(good, len(by))], drop=sum(r['fell'] is not None or r['hd'] > DROP for r in v), hand=[round(q('hv', p), 2) for p in (50, 95)], body=[round(q('bv', p), 2) for p in (50, 95)], J=[round(q('J', p), 1) for p in (50, 95)], trips=sum(r['trips'] > 0 for r in v), reach=round(max(r['reach'] for r in v), 2), hit=round(max(r['hit'] for r in v), 2), head=round(max(r['head'] for r in v), 2), slip=round(max(r['slip'] for r in v), 3), soon=min([r['fell'] for r in v if r['fell'] is not None], default=None))
    return o
def show(rows, *keys):
    for k, x in sorted(tally(rows, *keys).items(), key=lambda q: tuple(map(str, q[0]))): print(f"{' | '.join(map(str, k)):52} falls {x['falls']:3}/{x['trials']:<4} never {x['never']}/{x['robots']} drop {x['drop']:3} hand {x['hand']} body {x['body']} J {x['J']} trips {x['trips']} slip {x['slip']} hit {x['hit']} soon {x['soon']} err {x['errors']}", flush=True)


MAIN = ('carry on', 'all brake', 'hold still', 'settle', 'settle, crouch', 'settle, lower hands')
PARTS = dict(
    air=dict(sorts=('frozen',), rules=('settle', 'settle fast', 'settle very fast', 'settle x3', 'settle fast, wide', 'settle, finish step', 'settle, undo step'), wirings=('one per limb', 'a switch per joint'), tasks=('step:a',), more=dict(joints=['left_knee', 'right_knee'], phase='air'), show=(('role', 'wiring', 'rule'),)),
    rules=dict(sorts=('frozen',), rules=MAIN, wirings=('one per limb',), show=(('task', 'role', 'rule'),)),
    phases=dict(sorts=('frozen',), rules=('all brake', 'settle', 'settle very fast'), wirings=('one per limb',), tasks=('step',), more=dict(joints=['left_knee', 'right_knee'], phase='one foot loaded'), show=(('role', 'rule'),)),
    shifting=dict(sorts=('frozen',), rules=('all brake', 'settle', 'settle very fast'), wirings=('one per limb',), tasks=('step',), more=dict(joints=['left_knee', 'right_knee'], phase='both feet'), show=(('role', 'rule'),)),
    wiring=dict(sorts=('frozen',), rules=('settle very fast',), wirings=tuple(WIRING), tasks=('step:a', 'step:b'), more=dict(phase='air'), show=(('role', 'wiring'), ('wiring',))),
    wiring2=dict(sorts=('frozen',), rules=('settle',), wirings=tuple(WIRING), tasks=('crouch',), show=(('wiring',),)),
    sorts=dict(sorts=('gentle', 'frozen', 'limp'), rules=('settle very fast',), wirings=('a switch per joint',), tasks=('step:a', 'step:b'), more=dict(phase='air'), show=(('role', 'sort'),)),
    shove=dict(sorts=('frozen',), rules=('all brake', 'settle', 'settle, brake'), wirings=('one per limb',), tasks=('stand',), more=dict(shove=3.), show=(('rule',),)),
    )

def piece(a):
    """One robot at one task, kept in build/ so that a broken-off run goes on where it stopped."""
    part, u, w = a; p = PARTS[part]; f = WORK / 'pieces' / f'{version()}-{key(part)}-{part}-{u[0]}-{u[1]}-{w.replace(":", "")}.json'
    if f.exists(): return json.loads(f.read_text())
    r = robot((u, w, p['sorts'], p['rules'], p['wirings'], p.get('moment', 0), p.get('more', {}))); f.parent.mkdir(parents=True, exist_ok=True); t = f.with_suffix(f'.{os.getpid()}'); t.write_text(json.dumps(r)); t.rename(f); return r
def key(part): return hashlib.sha256(json.dumps([PARTS[part], RULES, AFTER, LATER], sort_keys=True, default=str).encode()).hexdigest()[:8]
def main(part, stream, first, count, *what, pool=None, save=True):
    p = PARTS[part]; t = time.time(); us = [(stream, i) for i in range(int(first), int(first) + int(count))]; jobs = [(part, u, w) for w in (what or p.get('tasks', TASKS)) for u in us]; rows = [r for z in (pool.imap_unordered if pool else map)(piece, jobs) for r in z]
    rows.sort(key=lambda r: (r['task'], r['u'], r.get('joint', ''), r.get('wiring', ''), r.get('rule', '')))
    if save:
        OUT.mkdir(exist_ok=True); head = dict(what=__doc__.split('\n')[0], command=f'independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.robotstop.study {part} {stream} {first} {count} {" ".join(what)}'.strip(), written=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), code=version(), label='our simulation')
        cols = sorted({k for r in rows for k in r}); (OUT / f'{part}-{stream}.json').write_text('{' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in head.items()) + f',\n"columns": {json.dumps(cols)},\n"rows": [\n' + ',\n'.join(json.dumps([r.get(c) for c in cols], separators=(',', ':')) for r in rows) + '\n]}\n')
    good = [r for r in rows if r.get('sound', True)]; [show(good, *k) for k in p.get('show', (('task', 'rule'),))]; print('not sound before the stop:', [(r['task'], r['u']) for r in rows if not r.get('sound', True)], 'errors', sum('error' in r for r in rows), round(time.time() - t), 's'); return rows
def load(part, stream): d = json.loads((OUT / f'{part}-{stream}.json').read_text()); return [{k: v for k, v in zip(d['columns'], r) if v is not None or k == 'fell'} for r in d['rows']]
if __name__ == '__main__':
    if sys.argv[1] == 'piece': main(*sys.argv[2:], save=False)
    else:
        with Pool(4) as pool: main(*sys.argv[1:], pool=pool)
