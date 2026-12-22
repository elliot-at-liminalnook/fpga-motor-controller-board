"""Jobs, faults and rules of RECOVER.md. OUR SIMULATION. SPDX-License-Identifier: MIT"""
import hashlib, json, math, sys, time
import numpy as np
from . import robot as P
OUT = P.HERE / 'results'; J = P.jerk; G15 = 15.; TURN = {'heavy': math.pi / 20, 'arm': math.pi / 21}      # half an electrical turn at the rotor, rad: 20 and 21 pole pairs
def leg(n=G15): return dict(heavy=dict(ratio=n, kp=P.at(n, 400.), stages=2), ankle_pitch=dict(kp=P.at(n, 600.)))
PARTS = dict(joints=leg(), react=2, brakes=dict(heavy=54 / 37.8, arm=2.), twist='measured')      # RECOMMENDATION: 15:1, ankles 600 N.m/rad, one shared brake wire, brakes 54 N.m (LEGRATIO.md) and 14 N.m, twist rule with the tight limits
NOW = dict(rules={})                                             # the present rules, those ROBOTPACK.md ends with
TRIM = dict(rules=dict(trim=1.))
STIFF = dict(heavy=dict(ratio=G15, kp=P.at(G15, 800.), stages=2))                 # all eight heavy joints at 800 N.m/rad instead of 400, ankles 600
RULE = dict(trim=1., jump=.03, own=.03, vote=1.2, vmin=.5, gentle=1, do=2, keepff=1, timeout=.03, slow=(25., 12.5))
NEW = dict(rules=RULE, joints=STIFF)                                 # the FIRST new rules, frozen 2026-12-22 before the first 40 confirmation robots were run
RULE2 = RULE | dict(vote=.8, vote2=.5)                               # after the review: the voltage check acts from 0.13 of an electrical turn, not 0.19, and never below 0.5 rad
NEW2 = dict(rules=RULE2, joints=STIFF, lean=True)                    # the CORRECTED rules: the plan also leans the body until its weight is midway between the feet
CHECK = .3                                                           # rad, electrical: mean disagreement over a second move at which the host asks a person to look
WAYS = dict(now=NOW, trim=TRIM, stiff=dict(rules={}, joints=STIFF), both=dict(rules=dict(trim=1.), joints=STIFF), new=NEW, first=NEW, second=NEW2)
ZERO = .5                                                            # A. Hidden zero error of the current sensors in the second score, at most. A TEST INPUT, not a rating
def there(t, d, hold): return J(t / d) - J((t - d - hold) / d)
def crouch(d, hi=.7, lo=.2, hold=.3): return (lambda t: (lo + (hi - lo) * there(t, d, hold), P.REST)), 2 * d + hold
def lift(d, hold=.3, bend=.2): return (lambda t: (bend, P.arms(.15 - .6 * there(t, d, hold), -.4 - 1.1 * there(t, d, hold)))), 2 * d + hold
def again(n, T, f): return (lambda t: f(t % T if t < n * T else 0.)), n * T
def still(t): return .2, P.REST
JOBS = {'stand': ((still, 1.5), 0., None), 'deep crouch': (crouch(1.), 0., None), 'shallow crouch': (crouch(1., .5), 0., None), 'fast crouch': (crouch(.5), 0., None), 'deep crouch, 1 kg in the left hand': (crouch(1.), 1., 0.), 'one lift of 1 kg': (lift(1.), 1., None), 'slow crouch': (crouch(3.), 0., None), 'slow crouch, 1 kg in the left hand': (crouch(3.), 1., 0.), 'slow crouch, 2 kg in the left hand': (crouch(3.), 2., 0.), 'deep crouch, 2 kg in the left hand': (crouch(1.), 2., 0.), 'three lifts of 1 kg': (again(3, 3., lift(1.)[0]), 1., None)}
def busy(seed, T=16.):
    """Healthy motion made up from a random list: crouches of any depth and speed, lifts and rests, 1 kg in each hand."""
    g = np.random.default_rng([91, seed]); t, parts = .2, []
    while t < T - 3: d = g.uniform(.6, 1.2); h = g.uniform(0, .3); parts.append((t, d, h, g.uniform(.3, .4 + .3 * min(1, d)), g.uniform(-.2, 1.) * (g.random() < .7))); t += 2 * d + h + g.uniform(0, .5)
    def f(t):
        for t0, d, h, hi, a in parts:
            if t0 <= t < t0 + 2 * d + h: x = there(t - t0, d, h); a = max(a, 0.); return .2 + (hi - .2) * x, P.arms(.15 - .6 * a * x, -.4 - 1.1 * a * x)
        return .2, P.arms(.15, -.4)
    return f, T
for _i in range(4): JOBS[f'busy {_i}'] = (busy(_i), 1., None)
_b, _p = {}, {}
GAP = .3
def twice(fn, T): return (lambda t: fn(t if t < T + GAP else t - T - GAP)), 2 * T + GAP
def plan(job, lean=False, double=False):
    (fn, T), load, right = JOBS[job]; k, m = (load, right, lean), (job, lean, double)
    if k not in _b: _b[k] = P.Body(P.urdf(True, load, P.HEAVY, right)); _b[k].lean = lean
    if double: fn, T = twice(fn, T)
    if m not in _p: _p[m] = P.make_plan(_b[k], fn, T)[0]
    return _b[k], _p[m], T
def run(job, unit, how, events=(), after=2., push=None, slip_s=0., trace=0, double=False, hold=None, **more):
    """hold: (load, right) really in the hands when the plan believes something else. double: the move is made twice, and the second time each drive's mean disagreement is read (o['check'])."""
    how = dict(how); b, pl, T = plan(job, how.pop('lean', False), double); _, load, right = JOBS[job]; load, right = hold or (load, right); r = P.Run(pl, b, load=load, right=right, unit_=unit, slip_s=slip_s, trace=trace, **(PARTS | how | more)); [r.event(*e) for e in events]
    if push: r.push(*push)
    r.go(0); r.zero(); first = None
    if double: r.go(.5 * (T - GAP) + .5 * GAP, stop=True); n = r.noticed(); first = dict(slip=n['slip_t'], ok=r.state()['down'] < 0 and r.state()['rate'] == 1); r.zero()
    r.go(T + after, stop=True); s, j = r.state(), r.joints(); w = [(P.WHY.index(x['why']), x['joint'], round(x['t'], 3)) for x in r.watcher() if x['kind'] != 'none']; n = r.noticed(); up = s['down'] < 0 and s['tilt'] < math.radians(10)          # leaning more than 10 degrees at the end counts as a fall
    w = [(P.WHY[a], b, c) for a, b, c in sorted(w, key=lambda x: x[2])]; o = dict(up=up, finished=up and s['rate'] == 1 and not w, fell=round(s['down'], 3) if s['down'] >= 0 else None, tilt=round(math.degrees(s['tilt_max']), 1), stops=w, amps=round(max(x['a'] for k, x in j.items() if P.kind(k) == 'heavy'), 1), lost=n['lost_t'], slip=n['slip_t'], top=round(n['top'], 3), top_joint=n['top_joint'], faults={k: int(x['fault']) for k, x in j.items() if x['fault']})
    if double: o |= dict(first=first, check={k: round(x, 3) for k, x in n['mean'].items() if n['mean_s'][k] > .1}, fixed={k: round(x, 4) for k, x in n['drive'].items()})
    o['robot'] = r if trace else None; return o
def slip(job, joint, turns, unit, how, at=.5, **k): return run(job, unit, how, [(at, 'jump', joint, turns * 2 * TURN[P.kind(joint)])], **k)
def count(v, key='up'): return sum(x[key] for x in v), len(v)


LEGS = P.LEG; ONE = 'deep crouch, 1 kg in the left hand'
def cases(i):
    """What confirmation robot i goes through: name -> (ways, job, events, more). The random picks depend on i alone, so both rules meet the same trouble."""
    g = np.random.default_rng([97, i]); pick = lambda *x: x[g.integers(len(x))]; both = ('now', 'new'); o = {}; side = lambda: pick('left', 'right')
    o['no fault, deep crouch'] = (both, 'deep crouch', [], {}); o[f'no fault, {ONE}'] = (('now', 'trim', 'stiff', 'new'), ONE, [], {})
    for job in ('fast crouch', 'three lifts of 1 kg'): o[f'no fault, {job}'] = (both, job, [], dict(after=1.5))
    a = float(pick(0, 90, 180, 270)); o['push'] = (('new',), 'stand', [], dict(push=(.1, 8. if a in (90, 270) else 5., a), after=2.5)); o['busy'] = (('new',), f'busy {i % 4}', [], dict(after=.3))
    for t in (.5, -.5, .25, -.25): o[f'knee slip {t:+g} at once'] = (both, 'deep crouch', [(.5, 'jump', 'left_knee', 2 * t * TURN['heavy'])], dict(after=1.5))
    t, d = pick(.5, -.5, .25, -.25), pick(.02, .1); o['knee slip, slow'] = (both, 'deep crouch', [(.5, 'jump', side() + '_knee', 2 * t * TURN['heavy'])], dict(after=1.5, slip_s=d))
    for n in LEGS:
        t, d, jn = pick(.5, -.5, .25, -.25, 1 / 12, -1 / 12), pick(0., .02, .1), f'{side()}_{n}'; w, job, at = pick(('standing', 'stand', .3), ('lifting', 'one lift of 1 kg', g.uniform(.2, 1.2)), ('lowering', 'deep crouch', g.uniform(.2, .9)), ('one arm loaded', ONE, g.uniform(.2, 2.1)))
        o[f'slip {n}'] = (both, job, [(float(at), 'jump', jn, 2 * t * TURN[P.kind(jn)])], dict(after=1.5, slip_s=d, note=[w, round(t, 3), d, jn]))
    o['leg bus lost in a fast crouch'] = (('now', 'both', 'new'), 'fast crouch', [(.25, 'bus', int(g.integers(2)))], dict(after=1.5))
    job, k = pick('stand', 'one lift of 1 kg', 'deep crouch', 'fast crouch', ONE), int(g.integers(4)); at = float(g.uniform(.1, .85) * JOBS[job][0][1]); o['any bus lost'] = (both, job, [(at, 'bus', k)], dict(after=1.5, note=[job, k, round(at, 3)]))
    jn = f'{side()}_{pick(*LEGS)}'; o["card's sensor slips"] = (('new',), 'deep crouch', [(.5, 'ownjump', jn, float(pick(.1, -.1)))], dict(after=1.5, note=[jn])); o['knee motor sensor freezes'] = (both, 'deep crouch', [(.5, 'frozen', side() + '_knee')], dict(after=1.5)); o['knee drive hangs'] = (both, 'deep crouch', [(.5, 'hung', side() + '_knee')], dict(after=1.5)); return o


def second(i):
    """The second score, after the review: slow moves, one loaded hand, slips of any size, length and moment, limp knees. Same form as cases()."""
    g = np.random.default_rng([101, i]); pick = lambda *x: x[g.integers(len(x))]; o = {}; side = lambda: pick('left', 'right'); q = 2 * TURN['heavy']; w = ('second',); slow1, slow2 = 'slow crouch, 1 kg in the left hand', 'slow crouch, 2 kg in the left hand'
    o[f'no fault, {slow1}'] = (('now', 'first', 'second'), slow1, [], {}); [o.update({f'no fault, {j}': (w, j, [], dict(after=1.5))}) for j in ('deep crouch', 'slow crouch', 'fast crouch', 'one lift of 1 kg', ONE, slow2)]
    o['no fault, 1 kg the plan does not know of, 3 s each way'] = (w, 'slow crouch', [], dict(hold=(1., 0.))); o['busy'] = (w, f'busy {i % 4}', [], dict(after=.3))
    s, d = pick(-1, 1) * g.uniform(.13, .19), pick(.005, .02, .05); o['knee slips 0.13 to 0.19 turn'] = (('first', 'second'), 'deep crouch', [(.5, 'jump', side() + '_knee', s * q)], dict(after=1.5, slip_s=d, note=[round(float(s), 3), d]))
    def any_slip(n, jobs): j = pick(*jobs); T = JOBS[j][0][1]; s, d, at, jn = pick(-1, 1) * g.uniform(.05, 1.), math.exp(g.uniform(math.log(5e-4), math.log(.3))), g.uniform(.1, T - .1), f'{side()}_{n}'; return w, j, [(float(at), 'jump', jn, float(s * 2 * TURN[P.kind(jn)]))], dict(after=1., slip_s=float(d), double=True, note=[round(float(s), 3), round(float(d), 4), round(float(at / T), 2), jn])
    for n in LEGS: o[f'any slip {n}'] = any_slip(n, ('deep crouch', 'slow crouch', ONE))
    o['leg bus lost in a fast crouch'] = (w, 'fast crouch', [(.25, 'bus', int(g.integers(2)))], dict(after=1.5)); o['knee motor sensor freezes'] = (w, 'deep crouch', [(.5, 'frozen', side() + '_knee')], dict(after=1.5)); o['knee drive hangs'] = (w, 'deep crouch', [(.5, 'hung', side() + '_knee')], dict(after=1.5))
    for j, at in (('stand', .3), ('deep crouch', .5), ('fast crouch', .25)): o[f'knee goes limp, {j}'] = (w, j, [(at, 'off', side() + '_knee')], dict(after=1.5))
    return o


def score(who, i):
    q = P.unit((who, i)); two = who in ('second', 'selection2'); o = dict(softest_knee=round(float(min(q['stiff'][3], q['stiff'][9])), 3))
    for name, (ways, job, ev, more) in (second if two else cases)(i).items():
        more = dict(more); note = more.pop('note', None)
        for w in ways: h = WAYS[w]; h = h | dict(rules=h['rules'] | dict(zero=ZERO)) if two else h; x = run(job, (who, i), h, ev, **more); x.pop('robot'); o[f'{name} | {w}'] = x | (dict(note=note) if note else {})
    return o


FROZEN = 'plant.cpp joint.hpp card.c watcher.h robot.py runs.py'.split()
if __name__ == '__main__':
    who = sys.argv[1]; code = hashlib.sha256(b''.join((P.HERE / f).read_bytes() for f in FROZEN)).hexdigest()[:16]; OUT.mkdir(exist_ok=True)      # one process may take several robots: the plans are then made once
    for i in map(int, sys.argv[2:]):
        t = time.time(); p = OUT / f'{who}-{i}.json'; assert not (who in ('confirmation', 'second') and p.exists()), 'a scored robot is run once'
        o = score(who, i); p.write_text(json.dumps(dict(label='our simulation', code=code, command=f'RTIMEOUT=600 independent/commercial/bin/light python3 -B -m independent.commercial.studies.recover.runs {who} {i}', results=o), indent=0, default=float) + '\n')
        for k, v in o.items(): print(k, v if not isinstance(v, dict) else (v['up'], v['finished'], v['tilt'], v['stops'][:2], v['faults'], v['top'], v.get('note')))
        print('robot', i, 'wall', round(time.time() - t, 1), flush=True)
