"""The nine jobs of ROBOTPACK.md. OUR SIMULATION. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.studies.robotpack.runs PART      (from the repository root) -> results/PART.json

Parts: ground arms repeat swing slip hung frozen link push-0..push-3 units-0..units-5 fix-0 fix-1 heat-0..heat-3 depth-0..depth-3 lostbus-0..lostbus-3 supply. After the review of 2026-12-22: twist-0..twist-5 wrong nominal fresh-36..fresh-47 brake clamps gear gearfresh-36..gearfresh-41 limit. Each is a separate job of under two minutes.
Limits 'first' are the watcher's own (studies/watcher/results/limits.json); 'wide' only raises its rule "the two angle sensors disagree" to .08 / .04 rad.
"""
import json, math, sys, time
from pathlib import Path
import numpy as np
from . import pack as P
P.lib().rp_true_power(1)                                                             # supply charged with heat and shaft power. The first results charged it with dead-time volts too: results/before_power_fix
OUT = P.HERE / 'results'; J = P.jerk; LIM = dict(first=None, wide=dict(heavy=dict(cross=.08), arm=dict(cross=.04)))
MIXED = [0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3]     # two heavy joints on every branch, as the package's sums assume
ANKLE = dict(ankle_pitch=dict(kp=800.))                                              # N.m/rad, twice the package's
FIXED = dict(lim='wide', joints=ANKLE, react=2, brakes=60 / 37.8)                    # the changes ROBOTPACK.md asks for: wide limits, stiffer ankles, one shared brake wire, 60 N.m brakes on the heavy joints (and 11 N.m on the arms)
ANKLE6 = dict(ankle_pitch=dict(kp=600.)); BRAKES = dict(heavy=60 / 37.8, arm=2.)                                     # 60 and 14 N.m
TWIST = dict(lim='first', twist='measured')                                         # the watcher's own limits, after it takes off the twist of each gear
NEW = TWIST | dict(joints=ANKLE6, react=2, brakes=BRAKES)                           # what ROBOTPACK.md asks for since the review
SLIP = {'heavy': math.pi / 20, 'arm': math.pi / 21}                                 # half an electrical turn at the rotor


def there(t, d, hold): return J(t / d) - J((t - d - hold) / d)
def crouch(d, hi=.7, lo=.2, hold=.3): return (lambda t: (lo + (hi - lo) * there(t, d, hold), P.REST)), 2 * d + hold
def lift(d, hold=.3, bend=.2): return (lambda t: (bend, P.arms(.15 - .6 * there(t, d, hold), -.4 - 1.1 * there(t, d, hold)))), 2 * d + hold     # hands from beside the hips to in front of the chest, forearms level
def still(t): return .2, P.REST
def rock(D, amp):
    lo = np.zeros(24); lo[[2, 8]] = -amp[0] / 2; lo[[3, 9]] = 1.1 - amp[1] / 2; lo[[4, 10]] = -amp[2] / 2; hi = -lo; hi[[3, 9]] = 1.1 + amp[1] / 2; lo[12:] = hi[12:] = P.REST
    return lambda t: lo + (hi - lo) * J((t - .2) / D)


_b, _p = {}, {}
def body(load=0., fixed=False, parts=True, heavy=P.HEAVY):
    k = (load, fixed, parts, heavy)
    if k not in _b: _b[k] = P.Body(P.urdf(parts, load, heavy), fixed)
    return _b[k]
def plan(b, key, fn, T):
    if (id(b), key) not in _p: _p[id(b), key] = P.make_plan(b, fn, T)
    return _p[id(b), key]


def report(r):
    s, z, j = r.state(), r.supply(), r.joints(); f = lambda x, n=2: [round(v, n) for v in x]; te = max(j, key=lambda n: j[n]['err']); h = [n for n in j if P.kind(n, r.heavy) == 'heavy']; a = [n for n in j if n not in h]
    return dict(up=s['down'] < 0, fell_s=round(s['down'], 3) if s['down'] >= 0 else None, tilt_deg=round(math.degrees(s['tilt_max']), 1), plan_done=s['rate'] == 1, volts_top=f(z['top']), volts_low=f(z['low']), amps_1ms=f(z['a_1ms'], 1), amps_back_1ms=f(z['a_back_1ms'], 1), battery_a=f([z['battery_a_min'], z['battery_a_max']], 1), clamp_j=f(z['clamp_j']), clamp_w=round(z['clamp_w']), diode_j=f(z['diode_j']),
                worst_err=[te, round(math.degrees(j[te]['err']), 2)], heavy_nm=round(max(j[n]['nm'] for n in h), 1), heavy_a=round(max(j[n]['a'] for n in h), 1), arm_nm=round(max(j[n]['nm'] for n in a), 1), arm_a=round(max(j[n]['a'] for n in a), 1), drive_faults={n: int(x['fault']) for n, x in j.items() if x['fault']},
                stops=[dict(limb=k, kind=w['kind'], why=w['why'], joint=w['joint'], t=round(float(w['t']), 3), reset=w['reset']) for k, w in enumerate(r.watcher()) if w['kind'] != 'none'] if r.watching else None, seen_cross=round(max(q[3] for w in r.watcher() for q in w['seen']), 4) if r.watching else None)


def go(b, key, fn, T, lim='wide', after=2., events=(), push=None, pre=None, more=None, **k):
    pl, F = plan(b, key, fn, T); r = P.Run(pl, b, limits=LIM[lim], fixed=b.fixed, **k); [r.event(*e) for e in events]
    if push: r.push(*push)
    if pre: pre(r)
    r.go(0); r.zero(); r.go(T + after, stop=not b.fixed); return report(r) | (more(r) if more else {}) | dict(limits=lim, planned_heavy_nm=round(float(abs(F[:, [1, 2, 3, 4, 7, 8, 9, 10]]).max()), 1), planned_arm_nm=round(float(abs(F[:, 12:]).max()), 1))


def ground():
    o = {}; b, d = body(), body(parts=False)
    for lim in LIM: o[f'stand, {lim}'] = go(b, 'still', still, .1, lim, 9.9)
    for lim in LIM: fn, T = crouch(1.); o[f'crouch 1.0 s, {lim}'] = go(b, 'c1', fn, T, lim)
    for s in (.6, .5, .4): fn, T = crouch(s); o[f'crouch {s} s, wide'] = go(b, f'c{s}', fn, T)
    low = P.supply_of(volts=P.spec.EMPTY)
    for s in (1., .5): fn, T = crouch(s); o[f'crouch {s} s, wide, empty battery'] = go(b, f'c{s:g}', fn, T, bus=low)
    fn, T = crouch(1.); o['crouch 1.0 s, first, as drawn (30 kg)'] = go(d, 'c1', fn, T, 'first', parts=False)
    o['mass_kg'] = dict(drawn=round(d.mass, 2), parts=round(b.mass, 2)); return o


def arms():
    o = {}; b = body(1.)
    for s in (1., .5, .4):
        fn, T = lift(s)
        for lim in LIM: o[f'lift {s} s, {lim}'] = go(b, f'l{s}', fn, T, lim, load=1.)
    fn, T = lift(.5); o['lift 0.5 s, wide, empty battery'] = go(b, 'l0.5', fn, T, load=1., bus=P.supply_of(volts=P.spec.EMPTY))
    front = lambda t: (.2, P.arms(-.45, -1.5))
    for nm, k in (('brake 7 N.m', {}), ('brake 14 N.m', dict(brakes=2.))): o[f'1 kg held in front, shoulder drive hangs, {nm}'] = go(b, 'front', front, 1.5, after=1.5, load=1., joints=ANKLE, events=[(.3, 'hung', 'left_sh_pitch')], **k)
    return o


def swing():
    """Trunk held, both legs swung together. The battery is cut off at top speed: the worst moment for the supply."""
    o = {}; b = body(fixed=True)
    for nm, amp in (('straight', (1.4, 0, 0)), ('folding', (1.4, -1.6, -1.6))):
        for D in (.5, .45, .4, .35, .3):
            T = D + .3; key = f'{nm}{D}'; fn = rock(D, amp); cut = [(.2 + D / 2, 'open')]
            o[f'{nm} {D} s'] = go(b, key, fn, T, after=.1); o[f'{nm} {D} s, battery cut'] = go(b, key, fn, T, after=.1, events=cut, watch=False)
            if D == .4:
                o[f'{nm} {D} s, battery cut, clamp 0 dead'] = go(b, key, fn, T, after=.1, events=[(-.5, 'clamp', 0)] + cut, watch=False)
                o[f'{nm} {D} s, battery cut, all clamps dead'] = go(b, key, fn, T, after=.1, events=[(-.5, 'clamp', k) for k in range(4)] + cut, watch=False)
                o[f'{nm} {D} s, battery cut, mixed branches'] = go(b, key, fn, T, after=.1, events=cut, watch=False, limb=MIXED)
    return o


def fault_runs(kinds, when):
    o = {}; b = body(); pl = {'standing': (still, 1.5, 'still2', .3), 'lowering': (*crouch(1.), 'c1', .5), 'low': (*crouch(1.), 'c1', 1.15)}
    for k in kinds:
        for w in when:
            fn, T, key, t = pl[w]
            for jn in ('left_knee', 'left_ankle_pitch', 'left_hip_pitch', 'left_elbow'):
                for watch in (True, False): o[f'{k} {jn} {w}{"" if watch else ", no watcher"}'] = go(b, key, fn, T, after=1.5, events=[(t, k, jn, SLIP[P.kind(jn)] if k == 'jump' else 0.)], watch=watch)
    return o
def slip(): return fault_runs(('jump',), ('standing', 'lowering', 'low'))
def hung(): return fault_runs(('hung',), ('standing', 'lowering')) 
def frozen(): return fault_runs(('frozen',), ('standing', 'lowering'))


def link():
    o = {}; b = body()
    for w, (fn, T, key, t) in {'standing': (still, 1.5, 'still2', .3), 'lowering': (*crouch(1.), 'c1', .5), 'rising': (*crouch(1.), 'c1', 1.8), 'lowering fast': (*crouch(.5), 'c0.5', .25)}.items():
        for k, nm in ((0, 'left leg'), (2, 'left arm')):
            for react in (1, 0): o[f'{nm} bus lost {w}{"" if react else ", others carry on"}'] = go(b, key, fn, T, after=1.5, events=[(t, 'bus', k)], react=react)
    return o


def largest(b, a, unit=None, lim='wide', hi=24, **k):
    lo = 0
    pl, _ = plan(b, 'still', still, .1); why = None
    while hi - lo > 1:
        m = (lo + hi) // 2; r = P.Run(pl, b, limits=LIM[lim], unit_=unit, **k); r.push(.1, m, a); r.go(0); r.zero(); r.go(4., True); s = report(r)
        if s['up']: lo = m; best = s
        else: hi = m; why = s
    return dict(survives_ns=lo, speed_m_s=round(lo / b.mass, 3), at_limit=best if lo else None, falls_with=why)
def push(n): a = (0, 90, 180, 270)[n]; b = body(); return {f'{a} deg, nominal': largest(b, a)} | ({f'{a} deg, watcher off': largest(b, a, watch=False)}) | ({f'{a} deg, stiffer 800': largest(b, a, joints=dict(heavy=dict(kp=800.)))}) | {f'{a} deg, unit {i}': largest(b, a, ('confirmation', i)) for i in range(3)}


def again(n, T): return lambda f: (lambda t: f(t % T if t < n * T else 0.))
def repeat():
    """Five lifts or crouches in a row, one every 3 s. One alone looks fine."""
    o = {}
    for kg in (0., 1.):
        b = body(kg)
        for nm, f in (('lift', lift(1.)[0]), ('crouch', crouch(1.)[0])):
            if kg == 0 and nm == 'lift' or kg and nm == 'crouch': continue
            for how, k in {'as recommended': {}, 'ankles 600': dict(joints=dict(ankle_pitch=dict(kp=600.))), 'ankles 800': dict(joints=ANKLE), 'ankles 1600': dict(joints=dict(ankle_pitch=dict(kp=1600.)))}.items(): o[f'{nm} five times, {how}'] = go(b, f'{nm}5', again(5, 3.)(f), 15., load=kg, **k)
    return o


def units(n):
    """Robots the plan knows nothing about: friction, play, gear stiffness and masses differ. selection 0-5; confirmation 0-11, run once."""
    o = {}; b, c = body(), body(1.); w = [('confirmation', 2 * n), ('confirmation', 2 * n + 1), ('selection', n)]; c1, c5, l1 = crouch(1.), crouch(.5), lift(1.); l3 = again(3, 3.)(l1[0])
    for u in w:
        for how, k in (('as recommended', dict(lim='first')), ('changed', FIXED)):
            t = f'{u[0]} {u[1]}, {how}, '; k = k | dict(unit_=u)
            o[t + 'crouch 1.0 s'] = go(b, 'c1', *c1, **k); o[t + 'crouch 0.5 s'] = go(b, 'c0.5', *c5, **k); o[t + 'three lifts of 1 kg'] = go(c, 'l3', l3, 9., load=1., **k)
            w2 = dict(after=1.5) | k | (dict(lim='wide')); o[t + 'hung knee lowering'] = go(b, 'c1', *c1, events=[(.5, 'hung', 'left_knee')], **w2); o[t + 'leg bus lost lowering fast'] = go(b, 'c0.5', *c5, events=[(.25, 'bus', 0)], **w2); o[t + 'slip knee lowering'] = go(b, 'c1', *c1, events=[(.5, 'jump', 'left_knee', SLIP['heavy'])], **w2)
    return o


def depth(n):
    """Why the deep crouch still fails on some robots, and what helps. Tried on selection robots 0-5; the chosen row once on fresh confirmation robots 12-23."""
    o = {}; b = body(); ways = {'deep': (.7, FIXED), 'deep, all heavy joints 800 N.m/rad': (.7, FIXED | dict(joints=dict(heavy=dict(kp=800.)))), 'half knee angle .6': (.6, FIXED), 'half knee angle .5': (.5, FIXED)}
    for i in range(3 * n, 3 * n + 3) if n < 2 else ():
        for how, (hi, k) in ways.items(): o[f'selection {i}, {how}'] = go(b, f'd{hi}', *crouch(1., hi), unit_=('selection', i), **k)
    for i in range(12 + 6 * (n - 2), 18 + 6 * (n - 2)) if n >= 2 else ():
        for how in ('half knee angle .5',): o[f'confirmation {i}, {how}'] = go(b, 'd0.5', *crouch(1., .5), unit_=('confirmation', i), **FIXED)
    return o


def lostbus(n):
    """A leg's message bus lost a quarter second into a fast crouch: which change helps? Selection robots 0-5; the best row once on fresh confirmation robots 24-35."""
    o = {}; b = body(); w = dict(lim='wide'); strong = 60 / 37.8; ways = {'wide limits only': w, 'shared wire': w | dict(react=2), 'shared wire, strong brakes': w | dict(react=2, brakes=strong), 'shared wire, strong brakes, ankles 600': w | dict(react=2, brakes=strong, joints=dict(ankle_pitch=dict(kp=600.))), 'shared wire, strong brakes, ankles 800': FIXED, 'stiff ankles': w | dict(joints=ANKLE), 'stiff ankles, shared wire': w | dict(react=2, joints=ANKLE)}
    if n < 2: us, ways = [('selection', i) for i in range(3 * n, 3 * n + 3)], ways
    else: us, ways = [('confirmation', i) for i in range(24 + 6 * (n - 2), 30 + 6 * (n - 2))], {k: ways[k] for k in ('shared wire, strong brakes', 'shared wire, strong brakes, ankles 600')}
    for u in us:
        for how, k in ways.items(): o[f'{u[0]} {u[1]}, {how}'] = go(b, 'c0.5', *crouch(.5), after=1.5, unit_=u, events=[(.25, 'bus', 0)], **k)
        for how in ('shared wire, strong brakes', 'shared wire, strong brakes, ankles 600'): o[f'{u[0]} {u[1]}, {how}, three lifts of 1 kg'] = go(body(1.), 'l3', again(3, 3.)(lift(1.)[0]), 9., unit_=u, load=1., **ways[how])
    return o


def fix(n=None):
    """Can a small change keep the robot up? One shared brake wire closes every brake at once; stronger brakes; quicker brakes."""
    o = {}; b = body(); c1, c5 = crouch(1.), crouch(.5)
    jobs = {'false stop, first limits': (c1, 'c1', [], 'first')} | {f'{k} {jn} {w}': (c1, 'c1', [(t, k, jn, SLIP['heavy'] if k == 'jump' else 0.)], 'wide') for k in ('jump', 'hung') for jn in ('left_knee', 'left_ankle_pitch', 'left_hip_pitch') for w, t in (('lowering', .5), ('low', 1.15))} | {'jump left_knee standing': ((still, 1.5), 'still2', [(.3, 'jump', 'left_knee', SLIP['heavy'])], 'wide'), 'leg bus lowering fast': (c5, 'c0.5', [(.25, 'bus', 0)], 'wide')}
    if n is not None: jobs = dict(list(jobs.items())[n::2])
    for nm, ((fn, T), key, ev, lim) in jobs.items():
        for how, k in {'as recommended': {}, 'shared wire': dict(react=2), 'shared wire, brake x1.6': dict(react=2, brakes=1.6), 'brake x1.6': dict(brakes=1.6), 'all changes': {k: v for k, v in FIXED.items() if k != 'lim'}, 'shared wire, brake x1.6 in 10 ms': dict(react=2, brakes=1.6, brake_s=.01)}.items(): o[f'{nm}, {how}'] = go(b, key, fn, T, lim, after=1.5, events=ev, **k)
    return o


# ---- heat: the mean squared current of each phase over one repeat, then one lump of motor per joint ---------------------
AIR, HOT = 40., 110.                                                                # C, studies/gearing/front.py
STAND = {'heavy': (28.63, 25.62), 'arm': (13.82, 13.82)}                            # A peak-phase the drive with its fan holds for ever: studies/package/heat.json, expected and pessimistic (one figure for n1)
def warm(name, ph, minutes=5., heavy=P.HEAVY):
    m = P.MOTORS[P.spec.JOINT[P.kind(name, heavy)]['motor']]; o = {}
    for how, i2 in (('phases share heat', sum(ph)), ('hottest phase alone', 3 * max(ph))):
        p0, k = m['r'] * i2, .0039; g = p0 * k * m['rth']; end = AIR + m['rth'] * p0 * (1 + k * (AIR - 25)) / (1 - g) if g < 1 else math.inf; t = {}; T5 = {}
        for cn, cap in (('coil only, 255 J/K/kg', 255.), ('whole motor, 857 J/K/kg', 857.)):
            C, T, dt, hit = cap * m['mass'], AIR, .5, None
            for n in range(int(3600 / dt)):
                T += dt / C * (p0 * (1 + k * (T - 25)) - (T - AIR) / m['rth'])
                if n * dt <= minutes * 60: T5[cn] = round(T, 1)
                if T > HOT: hit = round(n * dt); break
            if hit is not None and hit <= minutes * 60: T5[cn] = f'over {HOT:g}'
            t[cn] = hit
        o[how] = dict(watts=round(p0, 1), end_C=round(end, 1) if end < 1e4 else 'runs away', after_5_min_C=T5, seconds_to_110C=t)
    return o


def heat_case(load, fn, T, cycles=1, heavy=P.HEAVY, joints=ANKLE, worn=1.):
    b = body(load, heavy=heavy); pl, F = P.make_plan(b, fn, T); r = P.Run(pl, b, limits=LIM['wide'], load=load, loop=True, joints=joints, heavy=heavy); r.go(T); r.zero(); r.go((1 + cycles) * T); s = report(r); j = r.joints(); o = {}
    for n in ('left_hip_roll', 'left_hip_pitch', 'left_knee', 'left_ankle_pitch', 'left_sh_pitch', 'left_sh_roll', 'left_elbow', 'left_wrist_pitch'):
        ph = [j[n][k] for k in ('pa', 'pb', 'pc')]; o[n] = dict(phase_i2=[round(x, 2) for x in ph], amps_rms_peak_phase=round(math.sqrt(2 / 3 * sum(ph)), 2), drive_limit=STAND[P.kind(n, heavy)], motor=warm(n, [worn * x for x in ph], heavy=heavy))      # worn: winding resistance over the catalogue's
    z = r.supply(); return dict(up=s['up'], stops=s['stops'], battery_w=round(z['battery_j'] / z['seconds'], 1), joints=o, planned_nm={n: round(float(np.sqrt((F[:, P.NAMES.index(n)]**2).mean())), 2) for n in o})
def heat(n):
    c, T = crouch(1.); l, Tl = lift(1.); sets = [
        {'crouch and rise every 3 s': (0., c, 3.), 'crouch and rise every 6 s': (0., c, 6.)},
        {'lift 1 kg every 3 s': (1., l, 3.), 'lift 1 kg every 6 s': (1., l, 6.), 'lift 0.5 kg every 3 s': (.5, l, 3.), 'stand': (0., still, 1.)},
        {'hold the deep crouch': (0., lambda t: (.7, P.REST), 1.), 'hold a half crouch (half knee angle .5)': (0., lambda t: (.5, P.REST), 1.), 'hold 1 kg in front': (1., lambda t: (.2, P.arms(-.45, -1.5)), 1.), 'hold 0.5 kg in front': (.5, lambda t: (.2, P.arms(-.45, -1.5)), 1.)},
        {'hold 1 kg in front, heavy parts at shoulder pitch': (1., lambda t: (.2, P.arms(-.45, -1.5)), 1., 1, P.HEAVY + ('sh_pitch',)), 'lift 1 kg every 3 s, heavy parts at shoulder pitch': (1., l, 3., 1, P.HEAVY + ('sh_pitch',))}]
    return {k: heat_case(*v) for k, v in sets[n].items()}


def supply():
    """The package's worst braking joint (647 W, studies/package/supply.json) on every heavy joint at once, battery cut off, held 40 ms. Not reachable on this robot: a bound."""
    L = P.lib(); o = {}; w = 647.
    for nm, limb, pw in (('one limb a branch', P.LIMB, [4 * w, 4 * w, 0., 0.]), ('mixed branches', MIXED, [2 * w] * 4)):
        for dead in ((), (0,), (0, 1), (0, 1, 2, 3)):
            for extra in (0., 1e-3): x = np.zeros(8); L.rp_bus_only(P.supply_of(limb, dead=dead, extra=extra), np.array(pw), 0., .04, x); o[f'{nm}, dead clamps {list(dead)}, {extra * 1e3:g} mF more'] = dict(volts_top=[round(v, 2) for v in x[::2]], clamp_j=[round(v, 1) for v in x[1::2]])
    return o


# ---- after the review -------------------------------------------------------------------------------------------------
OPEN = dict(heavy=dict(cross=9.), arm=dict(cross=9.)); LIM['open'] = OPEN           # the sensor rule switched off, to see how large its reading gets
def reading(r):
    w = r.watcher(); return dict(cross_heavy=round(max(q[3] for x in w[:2] for n, q in enumerate(x['seen']) if n in (1, 2, 3, 4)), 4), cross_arm=round(max(q[3] for m, x in enumerate(w) for n, q in enumerate(x['seen']) if m > 1 or n in (0, 5)), 4), softest_knee=round(min(r.k[3], r.k[9])))


def twist(n):
    """How far the two angle sensors of a HEALTHY robot disagree, before and after taking off the twist. Development robots."""
    o = {}; b, c = body(), body(1.); l3 = again(3, 3.)(lift(1.)[0])
    for i in (2 * n, 2 * n + 1):
        for how in (None, 'catalogue', 'measured'):
            for nm, a, k in (('crouch 1.0 s', (b, 'c1', *crouch(1.)), {}), ('crouch 0.5 s', (b, 'c0.5', *crouch(.5)), {}), ('three lifts of 1 kg', (c, 'l3', l3, 9.), dict(load=1.)), ('push 5 N.s from behind', (b, 'still', still, .1), dict(push=(.1, 5., 0.))), ('push 8 N.s from the side', (b, 'still', still, .1), dict(push=(.1, 8., 90.)))):
                v = go(*a, 'open', unit_=('development', i), twist=how, joints=ANKLE6, more=reading, **k); o[f'development {i}, twist {how or "not taken off"}, {nm}'] = {q: v[q] for q in ('up', 'cross_heavy', 'cross_arm', 'softest_knee')}
    return o


KNEES = {'left_knee': 14., 'right_knee': 14.}
def wrong():
    """Both knees really have another gear ratio than the 14:1 the host and the drives' reports assume."""
    o = {}; b = body(); fn, T = crouch(1.); start = plan(b, 'c1', fn, T)[0][0, :, 0]
    for n in (13., 15.):
        for z, at in (('at joint zero', None), ('at the start pose', start)):
            for how, k in (('first limits', dict(lim='first')), ('wide limits', dict(lim='wide')), ('twist rule', TWIST)):
                for nm, a in (('stand', (still, 1.5, 'still2')), ('crouch', (fn, T, 'c1'))): o[f'really {n:g}:1, counts matched {z}, {how}, {nm}'] = go(b, a[2], *a[:2], joints=dict(knee=dict(ratio=n)), believe=KNEES, lined_up=at, more=reading, **k)
    for n in (12., 13., 14., 15.): o[f'set-up check, really {n:g}:1'] = setup_ratio(n)
    return o


def setup_ratio(real, unit=None, joint_='knee'):
    """Trunk held, leg in the air: fold the knee by 1 rad and stand still at both ends. Turns of the motor over turns of the joint is the ratio."""
    b = body(fixed=True); lo = np.zeros(24); lo[12:] = REST_; j = P.NAMES.index('left_' + joint_); lo[[3, 9]] = .2; hi = lo.copy(); hi[j] += 1.
    pl, _ = plan(b, 'setup' + joint_, lambda t: lo + (hi - lo) * J((t - .2) / 1.), 1.7); r = P.Run(pl, b, fixed=True, watch=False, unit_=unit, joints={joint_: dict(ratio=real)}, believe=KNEES); g = []
    for t in (.1, 1.7): r.go(t); x = r.joints()['left_' + joint_]; g.append((x['motor'], x['q']))
    return dict(believed=14., found=round((g[1][0] - g[0][0]) / (g[1][1] - g[0][1]), 3))
REST_ = P.REST


def fresh(i):
    """One fresh confirmation robot (36 to 47), run once after the twist rule was fixed on development robots. Which change cures what."""
    o = {}; b, c = body(), body(1.); u = dict(unit_=('confirmation', i)); c1, sh, c5 = crouch(1.), crouch(1., .5), crouch(.5); l3 = again(3, 3.)(lift(1.)[0])
    ways = {'as recommended': dict(lim='first'), 'twist rule only': TWIST, 'twist rule, ankles 600': TWIST | dict(joints=ANKLE6), 'twist rule, strong brakes': TWIST | dict(brakes=BRAKES), 'twist rule, shared wire': TWIST | dict(react=2), 'all four': NEW}
    for how, k in ways.items():
        k = k | u; o[f'{how}, crouch 1.0 s'] = go(b, 'c1', *c1, **k); o[f'{how}, three lifts of 1 kg'] = go(c, 'l3', l3, 9., load=1., **k); o[f'{how}, hung knee lowering'] = go(b, 'c1', *c1, after=1.5, events=[(.5, 'hung', 'left_knee')], **k)
    k = NEW | u; o['all four, shallow crouch'] = go(b, 'd0.5', *sh, **k); o['all four, leg bus lost lowering fast'] = go(b, 'c0.5', *c5, after=1.5, events=[(.25, 'bus', 0)], **k)
    for nm, a in (('half a turn', 1.), ('half a turn back', -1.), ('a quarter turn', .5), ('a quarter turn back', -.5)): o[f'all four, knee sensor slips {nm}'] = go(b, 'c1', *c1, after=1.5, events=[(.5, 'jump', 'left_knee', a * SLIP['heavy'])], **k)
    for jn in ('left_knee', 'left_hip_pitch', 'left_ankle_pitch'): o[f'all four, {jn} sensor freezes lowering'] = go(b, 'c1', *c1, after=1.5, events=[(.5, 'frozen', jn)], **k)
    for n in (13., 15.): o[f'all four, knees really {n:g}:1, stand'] = go(b, 'still2', still, 1.5, **(k | dict(joints=ANKLE6 | dict(knee=dict(ratio=n)), believe=KNEES)))
    return o | {f'set-up check, really {n:g}:1': setup_ratio(n, ('confirmation', i)) for n in (13., 14., 15.)}


def nominal():
    """The nominal robot with all four changes: the four jobs, a stop for no reason, and pushes just below the size that fells it."""
    b, c, f = body(), body(1.), body(fixed=True); fn, amp = lift(1.), (1.4, -1.6, -1.6); o = {'stand': go(b, 'still', still, .1, after=9.9, **NEW), 'crouch 1.0 s': go(b, 'c1', *crouch(1.), **NEW), 'lift 1.0 s': go(c, 'l1.0', *fn, load=1., **NEW), 'folding 0.35 s': go(f, 'folding0.35', rock(.35, amp), .65, after=.1, **NEW)}
    for nm, a, js in (('behind', 0., 5.), ('the front', 180., 5.), ('the side', 90., 8.)): o[f'push {js:g} N.s from {nm}'] = go(b, 'still', still, .1, after=3.9, push=(.1, js, a), **NEW)
    return o


def brake():
    b = body(1.); front = lambda t: (.2, P.arms(-.45, -1.5)); return {f'1 kg held in front, shoulder drive hangs, brake {n:g} N.m': go(b, 'front', front, 1.5, after=1.5, load=1., joints=ANKLE6, events=[(.3, 'hung', 'left_sh_pitch')], brakes=dict(heavy=1., arm=n / 7.)) for n in (7., 9., 10., 11., 14.)}


def clamps():
    """Does any job of this robot need the clamp to be 1.0 ohm?"""
    o = {}; b = body(fixed=True); D, amp = .4, (1.4, -1.6, -1.6)
    for ohm in (1., 1.5, 3., 10.):
        v = go(b, f'folding{D}', rock(D, amp), D + .3, after=.1, events=[(.2 + D / 2, 'open')], watch=False, bus=P.supply_of(clamp=ohm)); x = np.zeros(8); P.lib().rp_bus_only(P.supply_of(clamp=ohm), np.array([4 * 647., 4 * 647., 0., 0.]), 0., .04, x)
        o[f'{ohm:g} ohm'] = dict(robot_volts=max(v['volts_top']), robot_clamp_j=round(sum(v['clamp_j']), 1), bound_volts=round(float(x[::2].max()), 1))
    return o


def limit():
    """All four clamps dead, battery cut while the legs fold: the package's servo.max_voltage of 46 V and the settled 47.8 V, with its servo.cooldown_cycles of 64 and with the factory 256 that every other part here uses. drawn_j: the old power sum and the true one, over the whole run."""
    o = {}; b = body(fixed=True); D, amp = .4, (1.4, -1.6, -1.6); s = np.zeros(2)
    for v, cool, nm, dead in [(v, c, *n) for v in (46., 47.8) for c in (64, 256) for n in (('one clamp dead', (0,)), ('all clamps dead', range(4)))]:
        P.lib().rp_cooldown(cool); P.lib().rp_sums(s.ctypes); q = dict(change={'servo.max_voltage': v})
        r = go(b, f'folding{D}', rock(D, amp), D + .3, after=.1, events=[(-.5, 'clamp', k) for k in dead] + [(.2 + D / 2, 'open')], watch=False, joints=dict(all=q)); P.lib().rp_sums(s.ctypes)
        o[f'{v:g} V, cooldown {cool}, {nm}'] = r | dict(drawn_j=dict(old=round(float(s[0]), 1), true=round(float(s[1]), 1)))
    P.lib().rp_cooldown(256); return o


def leg(n, tired=False): return dict(heavy=dict(ratio=n, kp=P.at(n, 400.), stages=2, tired=tired), ankle_pitch=dict(kp=P.at(n, 600.)))
def gear():
    """12:1, 14:1 and 15:1 on this robot's own legs: the same N.m/rad at the joint, two-stage friction for all. Nominal robot, also with the package's bad day on every heavy joint."""
    o = {}; b = body()
    for tired in (False, True):
        for n in (12., 14., 15.):
            t = f'{n:g}:1{", bad day" if tired else ""}, '; k = NEW | dict(joints=leg(n, tired))
            for nm, key, a in (('crouch 1.0 s', 'c1', crouch(1.)), ('crouch 0.5 s', 'c0.5', crouch(.5)), ('shallow crouch', 'd0.5', crouch(1., .5))): o[t + nm] = go(b, key, *a, **k)
            for nm, f, T in (('hold a half crouch', lambda t: (.5, P.REST), 1.), ('hold the deep crouch', lambda t: (.7, P.REST), 1.), ('crouch and rise every 3 s', crouch(1.)[0], 3.)): v = heat_case(0., f, T, joints=leg(n, tired), worn=1.3 if tired else 1.); o[t + nm] = dict(up=v['up'], knee=v['joints']['left_knee'])
    pl = {nm: plan(b, key, *a) for nm, key, a in (('crouch 1.0 s', 'c1', crouch(1.)), ('crouch 0.5 s', 'c0.5', crouch(.5)), ('shallow crouch', 'd0.5', crouch(1., .5)))}; k = P.NAMES.index('left_knee'); rms = lambda x, T: float(np.sqrt((x**2).sum() / (T * 100)))
    for nm, (p, F) in pl.items(): o[f'knee asked, {nm}'] = dict(peak_nm=round(float(abs(F[:, k]).max()), 2), top_rad_s=round(float(abs(p[:, k, 1]).max()), 2), top_rad_s2=round(float(abs(np.gradient(p[:, k, 1], 1e-3)).max()), 1))
    s = plan(b, 'c3', crouch(1.)[0], 3.)[1][:, k]; o['knee asked, crouch 1.0 s']['rms_nm_every_3_s'] = round(float(np.sqrt((s**2).mean())), 2)
    for nm, h in (('half', .5), ('deep', .7)): o[f'knee asked, hold the {nm} crouch'] = dict(nm=round(float(abs(plan(b, f'hold{h}', lambda t: (h, P.REST), .1)[1][:, k]).max()), 2))
    return o


def gearfresh(i):
    o = {}; b = body()
    for n in (12., 14., 15.):
        for nm, key, a in (('crouch 1.0 s', 'c1', crouch(1.)), ('crouch 0.5 s', 'c0.5', crouch(.5)), ('shallow crouch', 'd0.5', crouch(1., .5))): o[f'{n:g}:1, {nm}'] = go(b, key, *a, unit_=('confirmation', i), **(NEW | dict(joints=leg(n))))
    return o


def still_end(amps, worn=1.):
    """End temperature of a knee that stands still at this current: (heat shared by the windings, the unluckiest rotor angle). There one winding carries two thirds of the squared current."""
    q = 1.5 * worn * amps**2; w = lambda ph: warm('left_knee', ph); return w([q / 3] * 3)['phases share heat']['end_C'], w([2 / 3 * q, q / 6, q / 6])['hottest phase alone']['end_C']
def count(D, how, first=36, last=47):
    """(stayed up, finished the plan without a stop, robots) in the fresh-N files."""
    v = [D[f'fresh-{i}'][how] for i in range(first, last + 1)]; return sum(x['up'] for x in v), sum(x['up'] and x['plan_done'] and not x['stops'] for x in v), len(v)


def tally(D, who, how, job):
    """(stayed up, finished without any stop, robots) over the robots of one group."""
    v = [x for n, r in D.items() if n.startswith('units-') for k, x in r.items() if k.startswith(who) and k.endswith(f', {how}, {job}')]; return sum(x['up'] for x in v), sum(x['up'] and x['plan_done'] and not x['stops'] for x in v), len(v)
def quoted(D):
    """(words of ROBOTPACK.md, tracked value): tests/test_robotpack.py checks that the report still says them."""
    g, a, w, h = D['ground'], D['arms'], D['swing'], {k: v for n in range(4) for k, v in D[f'heat-{n}'].items()}; c = 'crouch 1.0 s, '; rec, new = 'as recommended', 'changed'; q = []
    one = lambda x: f"{min(x['volts_low']):.1f} to {max(x['volts_top']):.1f} | {max(x['amps_1ms']):.1f}"; add = lambda t, *v: q.append((t, v[0] if len(v) == 1 else v))
    add('{:.1f} kg', g['mass_kg']['parts']); add('| Stand, 10 s | Stays up | Stays up | {} |', one(D['nominal']['stand'])); add('| Deep crouch and rise, 1 s each way | **Falls** | Stays up | {} |', one(D['nominal']['crouch 1.0 s'])); add('| Fold and kick both legs, trunk held | Works | Works | {} |', one(D['nominal']['folding 0.35 s'])); add('| Lift 1 kg in each hand, once | Stays up | Stays up | {} |', one(D['nominal']['lift 1.0 s']))
    add('it fell on {0} of {0} simulated robots', tally(D, 'confirmation', rec, 'crouch 1.0 s')[2] + count(D, 'as recommended, crouch 1.0 s')[2]); assert tally(D, 'confirmation', rec, 'crouch 1.0 s')[0] + count(D, 'as recommended, crouch 1.0 s')[0] == 0
    add('with the ankles at 600 and the wide limit, it was {}', sum(x['up'] for n in (2, 3) for k, x in D[f'lostbus-{n}'].items() if k.endswith('ankles 600')))
    b = {n: D['brake'][f'1 kg held in front, shoulder drive hangs, brake {n} N.m']['worst_err'][1] for n in (7, 10, 11, 14)}; add('With 10 N·m it slips {0[0]:.0f} degrees, with 11 it moves {0[1]:.0f} degree, and with 14 also {0[2]:.0f} degree', (b[10], b[11], b[14]))
    z = D['clamps']; add('gave {0[0]:.1f} to {0[1]:.1f} V, and the clamps burned {0[2]:.0f} J', (min(x['robot_volts'] for x in z.values()), max(x['robot_volts'] for x in z.values()), max(x['robot_clamp_j'] for x in z.values()))); add('there they gave {0[0]:.1f}, {0[1]:.1f}, {0[2]:.1f} and {0[3]:.1f} V', [z[f'{o:g} ohm']['bound_volts'] for o in (1, 1.5, 3, 10)])
    k = [x['stops'][0]['t'] - .5 for n, r in D.items() if n.startswith('units-') for k, x in r.items() if 'slip' in k]; add('noticed the knee after {0[0]:.0f} to {0[1]:.0f} ms', (min(k) * 1e3, max(k) * 1e3))
    add('{} V with the battery cut off', round(max(max(x['volts_top']) for k, x in w.items() if 'cut' in k and 'dead' not in k), 1)); add('{:.1f} V with one clamp dead', max(w['folding 0.4 s, battery cut, clamp 0 dead']['volts_top'])); [add(t + ' | {0[0]:.1f} V | {0[1]:.1f} V |', [max(D['limit'][f'{v} V, cooldown {c}, all clamps dead']['volts_top']) for v in ('46', '47.8')]) for t, c in (('| `servo.cooldown_cycles` 64, as PACKAGE sets it', 64), ('| 256, as delivered', 256))]; add('at most {:.0f} J in all', max(sum(x['clamp_j']) for x in w.values()))
    add('{:.1f} V with one clamp dead at that bound', max(D['supply']['one limb a branch, dead clamps [0], 0 mF more']['volts_top'])); add('{:.1f} V with both leg clamps dead', max(D['supply']['one limb a branch, dead clamps [0, 1], 0 mF more']['volts_top']))
    x = lambda k, n: h[k]['joints'][n]['motor']; end = lambda k, n: [x(k, n)[m]['end_C'] for m in ('phases share heat', 'hottest phase alone')]
    for t, k, n in (('Deep crouch and rise every 3 s, knee', 'crouch and rise every 3 s', 'left_knee'), ('Lift 1 kg every 3 s, shoulder', 'lift 1 kg every 3 s', 'left_sh_pitch'), ('Hold the deep crouch, knee', 'hold the deep crouch', 'left_knee'), ('The same with heavy parts at the shoulder', 'hold 1 kg in front, heavy parts at shoulder pitch', 'left_sh_pitch')): add(f'| {t} | {{0[0]:.1f}} | {{0[1]:.0f}} to {{0[2]:.0f}} |', (h[k]['joints'][n]['amps_rms_peak_phase'], *end(k, n)))
    add('| Hold 1 kg in front, shoulder | {:.1f} | over 110 |', h['hold 1 kg in front']['joints']['left_sh_pitch']['amps_rms_peak_phase']); assert min(end('hold 1 kg in front', 'left_sh_pitch')) > HOT
    s = [x('hold 1 kg in front', 'left_sh_pitch')[m]['seconds_to_110C'][y] for m in ('phases share heat', 'hottest phase alone') for y in ('coil only, 255 J/K/kg', 'whole motor, 857 J/K/kg')]; add('between {0[0]} and {0[1]} s', (min(s), max(s)))
    n = [D[f'push-{k}'][f'{k * 90} deg, nominal']['survives_ns'] for k in range(4)]; add('{0[0]} N·s from behind or in front and {0[1]} N·s from the side', (n[0], n[1])); add('sinks {:.0f} degrees', a['1 kg held in front, shoulder drive hangs, brake 7 N.m']['worst_err'][1])
    return q


def save(name, o):
    OUT.mkdir(exist_ok=True); p = OUT / f'{name}.json'; p.write_text(json.dumps(dict(label='our simulation', command=f'independent/commercial/bin/light python3 -B -m independent.commercial.studies.robotpack.runs {name}', results=o), indent=0) + '\n'); print(p)
def short(k, v): return f"{k:48s} up {v['up']} fell {v['fell_s']} V {max(v['volts_top']):.1f}/{min(v['volts_low']):.1f} A {max(v['amps_1ms']):.0f} back {max(v['amps_back_1ms']):.0f} clamp {v['clamp_w']}W {sum(v['clamp_j']):.0f}J diode {sum(v['diode_j']):.1f} err {v['worst_err']} heavy {v['heavy_nm']}/{v['planned_heavy_nm']} {v['heavy_a']}A arm {v['arm_nm']}/{v['planned_arm_nm']} {v['arm_a']}A cross {v['seen_cross']} f {v['drive_faults']} | {[(x['limb'], x['kind'], x['why'], x['joint'], x['t'], len(x['reset'])) for x in v['stops'] or []]}"
if __name__ == '__main__':
    t = time.time(); a = sys.argv[1]; f, _, n = a.partition('-'); o = globals()[f](*([int(n)] if n else [])); save(a, o)
    if f == 'heat':
        for k, v in o.items(): print(k, v['up'], v['battery_w'], 'W', v['planned_nm']); [print('   ', n, x['phase_i2'], x['amps_rms_peak_phase'], [(h[:5], y['watts'], y['end_C'], list(y['after_5_min_C'].values()), list(y['seconds_to_110C'].values())) for h, y in x['motor'].items()]) for n, x in v['joints'].items() if x['amps_rms_peak_phase'] > 5]
        o = {}
    for k, v in o.items(): print(short(k, v) if 'volts_top' in v and 'up' in v else f'{k}: {json.dumps(v)[:1500]}')
    print('wall', round(time.time() - t, 1))
