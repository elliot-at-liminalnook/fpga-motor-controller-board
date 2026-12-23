"""Rules, wiring and scores of ROBOTSTOP.md. SPDX-License-Identifier: MIT. OUR SIMULATION.

    independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.robotstop.study PART STREAM FIRST COUNT      from the repository's top folder -> results/PART-STREAM.json
    python3 -B -m independent.commercial.studies.robotstop.study report                                                        puts the saved tables into the page

One robot = one draw of friction, play, gear stiffness, masses, sensor errors and brakes. For each robot and task ONE random moment; every rule meets the same robot, joint and moment."""
import hashlib, json, math, os, re, sys, time, zlib
from multiprocessing import Pool
import numpy as np
from . import ARM, HERE, WORK, LEG, NAMES, REST0, WIRING, Bot, task, SEEDS
from . import version
OUT = HERE / 'results'; AFTER = 4.; LATER = 1.2                                      # s watched after the stop, and after a fall
RULES = {'carry on': dict(policy='carry'), 'all brake': dict(policy='brake'), 'hold still': dict(policy='hold'), 'settle': dict(policy='settle'), 'settle, crouch': dict(policy='settle', then='sink'), 'settle, lower hands': dict(policy='settle', then='lower'),
         'settle, brake': dict(policy='settle', lock=1.), 'settle fast': dict(policy='settle', haste=1.5), 'settle very fast': dict(policy='settle', haste=2.), 'settle x3': dict(policy='settle', haste=3.), 'settle fast, wide': dict(policy='settle', haste=2., place=1.), 'settle, finish step': dict(policy='settle', how='finish'), 'settle, undo step': dict(policy='settle', how='undo'),
         'news 20 ms': dict(policy='settle', news=.02), 'news 100 ms': dict(policy='settle', news=.1), 'news 300 ms': dict(policy='settle', news=.3), 'no angle': dict(policy='settle', reports=False)}
TASKS = ('stand', 'crouch', 'lift:a', 'lift:b', 'step:a', 'step:b')


def pick(u, what, salt=0): return np.random.default_rng([SEEDS[u[0]], u[1], zlib.crc32(what.encode()), salt])
def joints(u, what):
    """Which joints stop. Stepping: every leg joint, both sides. Else one side, drawn by lot."""
    if what == 'step': return [n for n in NAMES[:12]]
    s = ('left', 'right')[pick(u, what, 1).integers(2)]; return [f'{s}_{j}' for j in LEG + (list(ARM) if what == 'lift' else [])]
def one(b, t0, joint, sort, rule, shove=None, watch=AFTER, **k):
    """sort 'none': nothing stops, the healthy robot is only watched."""
    b.back(); shove and b.push(t0 + 2., shove[0], shove[1]); sort != 'none' and b.strike(t0, joint, sort, **{**RULES[rule], **k})
    try:
        while b.t < t0 + watch - 1e-9:
            b.go(min(t0 + watch, b.t + .25)); z = b.state()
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
    js = more.get('joints') or joints(u, what); js = [js[int(pick(u, what, 7).integers(len(js)))]] if more.get('lot') else js; js = js[:6] if half == 'a' else js[6:] if half == 'b' else js
    for j in js:
        for s in sorts:
            for w in wirings:
                for r in rules:
                    for js_, way in more.get('bumps') or [(more.get('shove'), (0, 90, 180, 270)[u[1] % 4])]: out.append(dict(u=u[1], task=what, t0=round(t0, 3), phase=phase(what, t0), role=role(what, t0, j), joint=j, sort=s, wiring=w, rule=r, **(dict(bump=js_, way=way) if 'bumps' in more else {}), **one(b, t0, j, s, r, wiring=w, shove=(js_, way) if js_ else None, watch=more.get('watch', AFTER), **more.get('strike', {}))))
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
        o[k] = dict(trials=len(v), falls=sum(r['fell'] is not None for r in v), errors=sum('error' in r for r in v), robots=len(by), never=good, lim=[round(x, 3) for x in bound(good, len(by))], down=max(r['hd'] for r in v), sink=max(r['sink'] for r in v), hand=[round(q('hv', p), 2) for p in (50, 95)], body=[round(q('bv', p), 2) for p in (50, 95)], J=[round(q('J', p), 1) for p in (50, 95)], trips=sum(r['trips'] > 0 for r in v), reach=round(max(r['reach'] for r in v), 2), hit=round(max(r['hit'] for r in v), 2), head=round(max(r['head'] for r in v), 2), slip=round(max(r['slip'] for r in v), 3), soon=min([r['fell'] for r in v if r['fell'] is not None], default=None))
    return o
def show(rows, *keys):
    for k, x in sorted(tally(rows, *keys).items(), key=lambda q: tuple(map(str, q[0]))): print(f"{' | '.join(map(str, k)):52} falls {x['falls']:3}/{x['trials']:<4} never {x['never']}/{x['robots']} down {x['down']} sink {x['sink']} hand {x['hand']} body {x['body']} J {x['J']} trips {x['trips']} slip {x['slip']} hit {x['hit']} soon {x['soon']} err {x['errors']}", flush=True)


MAIN = ('carry on', 'all brake', 'hold still', 'settle', 'settle, crouch', 'settle, lower hands')
PARTS = dict(
    air=dict(sorts=('frozen',), rules=('settle', 'settle fast', 'settle very fast', 'settle x3', 'settle fast, wide', 'settle, finish step', 'settle, undo step'), wirings=('one per limb', 'a switch per joint'), tasks=('step:a',), more=dict(joints=['left_knee', 'right_knee'], phase='air'), show=(('role', 'wiring', 'rule'),)),
    rules=dict(sorts=('frozen',), rules=MAIN, wirings=('one per limb',), show=(('task', 'role', 'rule'),)),
    phases=dict(sorts=('frozen',), rules=('all brake', 'settle', 'settle very fast'), wirings=('one per limb',), tasks=('step',), more=dict(joints=['left_knee', 'right_knee'], phase='one foot loaded'), show=(('role', 'rule'),)),
    shifting=dict(sorts=('frozen',), rules=('all brake', 'settle', 'settle very fast'), wirings=('one per limb',), tasks=('step',), more=dict(joints=['left_knee', 'right_knee'], phase='both feet'), show=(('role', 'rule'),)),
    wiring=dict(sorts=('frozen',), rules=('settle very fast',), wirings=tuple(WIRING), tasks=('step:a', 'step:b'), more=dict(phase='air'), show=(('role', 'wiring'), ('wiring',))),
    wiring2=dict(sorts=('frozen',), rules=('settle',), wirings=tuple(WIRING), tasks=('crouch',), show=(('wiring',),)),
    sorts=dict(sorts=('gentle', 'frozen', 'limp'), rules=('settle very fast',), wirings=('a switch per joint',), tasks=('step:a', 'step:b'), more=dict(phase='air'), show=(('role', 'sort'),)),
    choose=dict(sorts=('frozen',), rules=('settle', 'settle fast', 'settle very fast', 'settle, finish step', 'settle, undo step'), wirings=('one per limb', 'hip and lower leg', 'a switch per joint'), tasks=('step',), more=dict(lot=True, phase='air'), show=(('wiring', 'rule'),)),
    final=dict(sorts=('frozen',), rules=MAIN, wirings=('one per limb', 'a switch per joint'), tasks=('stand', 'crouch', 'lift', 'step'), more=dict(lot=True), show=(('task', 'wiring', 'rule'),)),
    wires=dict(sorts=('frozen',), rules=('settle',), wirings=tuple(WIRING), tasks=('step',), more=dict(lot=True, phase='air'), show=(('wiring',), ('role', 'wiring'))),
    kinds=dict(sorts=('gentle', 'frozen', 'limp'), rules=('settle',), wirings=('one per limb', 'a switch per joint'), tasks=('step',), more=dict(lot=True, phase='air'), show=(('wiring', 'sort'),)),
    after=dict(sorts=('frozen',), rules=('all brake', 'settle', 'settle, brake'), wirings=('one per limb', 'a switch per joint'), tasks=('stand',), more=dict(lot=True, shove=3.), show=(('wiring', 'rule'),)),
    control=dict(sorts=('none',), rules=('carry on',), wirings=('one per limb',), tasks=('stand', 'crouch', 'lift', 'step'), more=dict(lot=True), show=(('task',),)),      # the robots and moments of `final`, and nothing stops
    crouching=dict(sorts=('frozen',), rules=('settle, crouch',), wirings=('one per limb', 'a switch per joint'), tasks=('stand',), show=(('wiring', 'part'),)),      # every leg joint of one side
    news=dict(sorts=('frozen',), rules=('settle', 'news 20 ms', 'news 100 ms', 'news 300 ms', 'no angle'), wirings=('one per limb', 'a switch per joint'), tasks=('step',), more=dict(lot=True, phase='air'), show=(('wiring', 'rule'),)),
    bumps=dict(sorts=('frozen',), rules=('all brake', 'settle'), wirings=('one per limb', 'a switch per joint'), tasks=('stand',), more=dict(lot=True, watch=6., bumps=[(x, y) for x in (5., 10., 15.) for y in (0, 90, 180, 270)]), show=(('wiring', 'rule', 'bump'), ('rule', 'bump', 'way'))),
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
    rows.sort(key=lambda r: (r['task'], r['u'], r.get('joint', ''), r.get('wiring', ''), r.get('rule', ''))); [r.update(part=r['joint'].split('_', 1)[1]) for r in rows if 'joint' in r]
    if save:
        OUT.mkdir(exist_ok=True); head = dict(what=__doc__.split('\n')[0], command=f'independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.robotstop.study {part} {stream} {first} {count} {" ".join(what)}'.strip(), written=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), code=version(), label='our simulation')
        cols = sorted({k for r in rows for k in r}); (OUT / f'{part}-{stream}.json').write_text('{' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in head.items()) + f',\n"columns": {json.dumps(cols)},\n"rows": [\n' + ',\n'.join(json.dumps([r.get(c) for c in cols], separators=(',', ':')) for r in rows) + '\n]}\n')
    good = [r for r in rows if r.get('sound', True)]; [show(good, *k) for k in p.get('show', (('task', 'rule'),))]; print('not sound before the stop:', [(r['task'], r['u']) for r in rows if not r.get('sound', True)], 'errors', sum('error' in r for r in rows), round(time.time() - t), 's'); return rows
def load(part, stream): d = json.loads((OUT / f'{part}-{stream}.json').read_text()); return [{k: v for k, v in zip(d['columns'], r) if v is not None or k == 'fell'} for r in d['rows']]
def both(part): return [r | dict(u=(s, r['u'])) for s in ('confirmation', 'repeat') for r in load(part, s)]                # the first scoring and its repeat on other robots, rule unchanged
GROUPS = (('choose', 'selection'), ('final', 'confirmation'), ('wires', 'wiring'), ('kinds', 'extra'), ('news', 'news'), ('final', 'repeat'))
def air(part, stream):
    """The rows with a foot in the air under the chosen rule, a branch per limb, frozen program. swing: how far through its step the foot was, 0 to 1."""
    x = [r for r in load(part, stream) if r['task'] == 'step' and r.get('phase') == 'air' and r['rule'] == 'settle' and r['sort'] == 'frozen' and r['wiring'] == 'one per limb']; mv = task('step')[4]
    for r in x: s = r['t0'] - REST0; m = next(m for m in mv if m[0] <= s <= m[1]); r['swing'] = (s - m[0]) / (m[1] - m[0])
    return x
def aloft(r): return r['role'] == 'lifted leg' and .25 <= r['swing'] < .75
PAGE = HERE.parents[3] / 'docs/independent-commercial/topics/ROBOTSTOP.md'
WORDS = {'carry on': 'carry on with the task', 'all brake': 'everything brakes at once', 'hold still': 'the other drives hold still', 'settle': '**foot down, then stand**', 'settle, crouch': 'foot down, then crouch', 'settle, lower hands': 'foot down, then lower the hands', 'settle, brake': 'foot down, stand, then all brakes after 1 s',
         'one per limb': 'a branch per limb', 'hip and lower leg': 'two per leg: three hip joints, knee with ankle', 'bend and roll': 'two per leg: hip yaw, hip pitch and knee; the rest', 'knee with hip roll': 'two per leg: hip yaw, hip roll and knee; the rest', 'left with right': 'left and right twins together', 'both legs on one': 'both legs on one branch',
         'gentle': 'planned stop or false alarm, no cut', 'frozen': 'frozen program', 'limp': 'drive lets go unseen'}
def tables():
    """The page's tables, from the saved results only."""
    pc = lambda x: f"{x['falls']} of {x['trials']}"; lim = lambda x: f"{100 * (1 - x['lim'][1]):.0f} to {100 * (1 - x['lim'][0]):.0f}%"; w = lambda k: WORDS.get(k, k); o = {}
    f = both('final'); a = tally(f, 'task', 'wiring', 'rule'); T4 = ('stand', 'crouch', 'lift', 'step'); n = tally(both('control'), 'task'); weak = {(r['task'], r['u']) for r in both('control') if r.get('fell') is not None}; H = tally([r for r in f if (r['task'], r['u']) not in weak], 'task', 'wiring', 'rule')      # weak: robots that fall with nothing stopped. Their hands say nothing about a rule
    o['rules'] = ['| What the healthy joints do | Standing | Slow crouch | Lifting | Stepping | Stepping, only the bad joint cut |', '|---|---:|---:|---:|---:|---:|'] + ['| *nothing stops, for comparison* | ' + ' | '.join(pc(n[t,]) for t in (*T4, 'step')) + ' |'] + [f"| {w(r)} | " + ' | '.join(pc(a[t, 'one per limb', r]) for t in T4) + f" | {pc(a['step', 'a switch per joint', r])} |" for r in MAIN]
    c = tally(load('crouching', 'crouching'), 'part', 'wiring'); e = tally([r for r in f if r.get('rule') == 'settle, crouch'], 'part', 'wiring'); o['crouch'] = ['| Joint that stopped | Standing robot, only that joint cut | Standing robot, whole leg cut | All four tasks, only that joint cut |', '|---|---:|---:|---:|'] + [f"| {j.replace('_', ' ')} | {pc(c[j, 'a switch per joint'])} | {pc(c[j, 'one per limb'])} | {pc(e[j, 'a switch per joint'])} |" for j in ('knee', 'ankle_pitch', 'hip_pitch', 'hip_roll', 'hip_yaw', 'ankle_roll')] + [f"| any arm joint | not run | not run | {pc(tally([r | dict(arm=1) for r in f if r.get('rule') == 'settle, crouch' and r['part'] in ARM and r['wiring'] == 'a switch per joint'], 'arm')[1,])} |"]
    q = tally([r | dict(ph='a foot in the air' if r['phase'] == 'air' else 'both feet on the floor') for r in f if r['task'] == 'step' and 'phase' in r], 'ph', 'rule', 'wiring'); o['phases'] = ['| At the moment of the stop | Foot down, then stand; whole limb cut | Foot down, then stand; only the bad joint cut | Everything brakes |', '|---|---:|---:|---:|'] + [f"| {h} | {pc(q[h, 'settle', 'one per limb'])} | {pc(q[h, 'settle', 'a switch per joint'])} | {pc(q[h, 'all brake', 'one per limb'])} |" for h in ('a foot in the air', 'both feet on the floor')]
    h = [(air(*g)) for g in GROUPS]; old, new = sum(h[:4], []), sum(h[4:], []); c2 = lambda x: f"{sum(r['fell'] is not None for r in x)} of {len(x)}"; o['air'] = ['| The leg that lost its supply | First four groups, where we found this | Two later groups, as a check |', '|---|---:|---:|'] + [f"| {n_} | {c2([r for r in old if ok(r)])} | {c2([r for r in new if ok(r)])} |" for n_, ok in (('lifted, in the middle half of its swing', aloft), ('lifted, just leaving the floor or about to land', lambda r: r['role'] == 'lifted leg' and not aloft(r)), ('the one that carries the robot', lambda r: r['role'] != 'lifted leg'))]
    m = tally(load('news', 'news'), 'rule', 'wiring'); o['news'] = ['| The robot computer hears of the stop | A branch per limb | Only the bad joint cut |', '|---|---:|---:|'] + [f"| {h} | {pc(m[k, 'one per limb'])} | {pc(m[k, 'a switch per joint'])} |" for k, h in (('settle', 'after 2 ms'), ('news 20 ms', 'after 20 ms'), ('news 100 ms', 'after 100 ms'), ('news 300 ms', 'after 300 ms'), ('no angle', 'after 2 ms, but never the angle of a stopped joint'))]
    g = tally(load('bumps', 'bumps'), 'bump', 'rule', 'wiring'); o['bumps'] = ['| Bump | Balancing, whole limb cut | Balancing, only the bad joint cut | All brakes closed |', '|---:|---:|---:|---:|'] + [f"| {k:.0f} N·s | " + ' | '.join(f"{x['robots'] - x['never']} of {x['robots']}" for x in (g[k, 'settle', 'one per limb'], g[k, 'settle', 'a switch per joint'], g[k, 'all brake', 'one per limb'])) + ' |' for k in (5., 10., 15.)]
    o['hands'] = ['| What the healthy joints do | Lifting: fastest the hands go down | Lifting: farthest they go down | Stepping: hand speed, 95% of runs below | Stepping: energy healthy joints push in, 95% of runs below |', '|---|---:|---:|---:|---:|'] + [f"| {w(r)} | {H['lift', 'one per limb', r]['down']:.1f} m/s | {H['lift', 'one per limb', r]['sink']:.2f} m | {H['step', 'one per limb', r]['hand'][1]:.1f} m/s | {H['step', 'one per limb', r]['J'][1]:.0f} J |" for r in MAIN]
    x = tally(load('wires', 'wiring'), 'wiring'); o['wiring'] = ['| What one cut takes with it | Robots that fell | True share, 95% limits |', '|---|---:|---:|'] + [f'| {w(k)} | {pc(x[k,])} | {lim(x[k,])} |' for k in sorted(WIRING, key=lambda k: x[k,]['falls'])]
    y = tally(load('kinds', 'extra'), 'sort', 'wiring'); o['kinds'] = ['| How the joint stopped | A branch per limb | Only the bad joint cut |', '|---|---:|---:|'] + [f"| {w(k)} | {pc(y[k, 'one per limb'])} | {pc(y[k, 'a switch per joint'])} |" for k in ('gentle', 'frozen', 'limp')]
    z = tally(load('after', 'extra'), 'rule', 'wiring'); o['after'] = ['| Then | Fell, a branch per limb | Fell, only the bad joint cut | Fastest hand |', '|---|---:|---:|---:|'] + [f"| {w(k)} | {pc(z[k, 'one per limb'])} | {pc(z[k, 'a switch per joint'])} | {max(z[k, q]['hand'][1] for q in ('one per limb', 'a switch per joint')):.2f} m/s |" for k in ('settle', 'settle, brake', 'all brake')]
    return {k: '\n'.join(v) for k, v in o.items()}
def fill(text):
    for k, v in tables().items(): text = re.sub(rf'(<!-- table {k} -->\n).*?(\n?<!-- end -->)', lambda m: m[1] + v + '\n<!-- end -->', text, flags=re.S)
    return text
if __name__ == '__main__':
    if sys.argv[1] == 'report': PAGE.write_text(fill(PAGE.read_text())); sys.exit()
    if sys.argv[1] == 'piece': main(*sys.argv[2:], save=False)
    else:
        with Pool(4) as pool: main(*sys.argv[1:], pool=pool)
