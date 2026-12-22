"""What decides whether the stepping robot stays up. SPDX-License-Identifier: MIT. OUR SIMULATION.

    bin/heavy python3 -B -m independent.commercial.studies.stepping.study PART [PART ...]     (from the repository's top folder)

`report` instead of a part puts the saved tables into STEPPING.md. Parts are listed in PARTS. Each writes results/PART.json, with the command, the controller version and the robot numbers used.
A robot = one draw of friction, play, gear stiffness, masses, sensor faults (stepping.unit). Counts are robots, never repeats of one robot.
"""
import hashlib, json, sys, time
from multiprocessing import Pool
import numpy as np
from . import GAINS, HERE, LEG, LINKS, NAMES, STEPS, Walk
OUT = HERE / 'results'; SEL = [('selection', k) for k in range(1, 13)]; CONF = [('confirmation', k) for k in range(1, 25)]
# name -> list of (label, Walk arguments). The first entry of each scan is the starting point: 12:1, moteus numbers, nothing added
SCANS = dict(
    delay=[(f'{x} ms', dict(err=dict(late=x * 1e-3))) for x in (0, 1, 2, 3, 4, 6, 8, 12)],
    rate=[(f'{x} Hz', dict(hz=x)) for x in (50, 80, 100, 125, 200, 250, 500, 1000)],
    gain=[(f'{x:.0%}', dict(spread=dict(gain=x))) for x in (0., .03, .06, .1, .15, .2, .3)],
    offset=[(f'{x} N.m', dict(spread=dict(off=x))) for x in (0., .5, 1., 1.5, 2., 3., 4.)],
    friction=[(f'x{x}', dict(scale=dict(fric=x))) for x in (0., .5, 1., 1.5, 2., 3.)],
    play=[(f'x{x}', dict(scale=dict(lash=x))) for x in (0., 1., 2., 3., 5., 8.)],
    peak=[(f'{x:.0%}', dict(amps=x, tmax=x)) for x in (1., .85, .75, .7, .65, .6, .55, .5)],
    ratio=[(f'{x}:1', dict(ratio=float(x))) for x in (8, 10, 12, 15)],
    wander=[(f'{x} A', dict(err=dict(amps=x))) for x in (.003, .014, .1, .3, 1., 2., 3.)],
    noise=[(f'{x} N.m', dict(err=dict(noise=x))) for x in (0., .3, 1., 2., 3., 5.)],
    sensor=[('after the gear', {}), ('on the motor only', dict(err=dict(after_gear=0.))), ('on the motor, no play', dict(err=dict(after_gear=0.), scale=dict(lash=0.)))],
    lift=[(f'{x * 1000:.0f} mm', dict(steps=dict(lift=x))) for x in (.02, .03, .04, .05, .06)],
    pace=[(f'{a + b:.2f} s a step', dict(steps=dict(both=a, one=b))) for a, b in ((.911, .959), (.75, .75), (.6, .6), (.5, .5), (.4, .5), (.35, .4))],
    length=[(f'{x * 1000:.0f} mm', dict(steps=dict(length=x))) for x in (.05, .1, .15, .2, .25)],
    tilt=[(f'{x} s', dict(gains=dict(tau_u=x))) for x in (.3, .5, 1., 1.5, 2., 3., 4., 8.)],
    measure=[('measured where the foot landed', {}), ('trusted the plan', dict(gains=dict(measure=0.))), ('no foot placement', dict(gains=dict(place=0.))), ('neither', dict(gains=dict(place=0., measure=0.)))],
    stops=[('as used here: 0.6 rad, 15 rad/s', {}), ('0.6 rad, 6.3 rad/s', dict(change={'servo.fault_velocity_error': 14.})), ('0.22 rad, 15 rad/s', dict(change={'servo.fault_position_error': .5})), ('the package: 0.22 rad, 6.3 rad/s', dict(change={'servo.fault_position_error': .5, 'servo.fault_velocity_error': 14.}))],      # package/spec.py, in motor turns: 0.5 and 14 a second at 14:1. At 12:1 they are 0.26 rad and 7.3 rad/s
    who=[(f'{w} at {r} Hz', dict(who=w, hz=r)) for w in ('moteus', 'reve') for r in (100, 250, 1000)],
)


# After the outside review of 2026-12-22. 24 robots not used before (`review`), nothing tuned on them. mrad are 1 sigma unless a peak is named
REV = [('review', k) for k in range(1, 25)]; MR = 1e-3; DEG_ = np.pi / 180
REVIEW = dict(
    floor=[(f'{w}, {x} kN/m', dict(who=w, law=dict(k=x * 1e3))) for w in ('moteus',) for x in (5, 10, 14, 20, 30, 60)] + [(f'reve, {x} kN/m', dict(who='reve', law=dict(k=x * 1e3))) for x in (14, 20)],
    zero=[(f'both sensors {x} mrad', dict(spread=dict(zero=x * MR))) for x in (3, 5, 8, 14)] + [(f'joint sensor {x} mrad, motor side 3', dict(second=dict(own_zero=x * MR))) for x in (0, 3, 5, 8, 14)],
    bend=[(f'{"set in the starting pose" if h else "not removed"}, {x} deg peak', dict(second=dict(bend=x * DEG_, home=h))) for h in (False, True) for x in (.2, .4, .8, 1.2)],
    mount=[(f'{x} deg', dict(imu=dict(mount=x * DEG_))) for x in (0, .15, .25, .5, 1.)],
    loss=[(f'{w}, {x:g} of messages lost', dict(who=w, link=dict(loss=x))) for w in ('moteus', 'reve') for x in (1e-4, 1e-2, .05)],
    together=[(w, dict(who=w, imu=dict(mount=.25 * DEG_), second=dict(own_zero=3 * MR, bend=.2 * DEG_), link=dict(loss=1e-3))) for w in ('moteus', 'reve')],
)


def merge(a, b): return {k: (merge(a[k], b[k]) if isinstance(a.get(k), dict) and isinstance(b.get(k), dict) else b.get(k, a.get(k))) for k in {**a, **b}}
def base(): return {}
def version(): return hashlib.sha256(b''.join((HERE / n).read_bytes() for n in ('walk.hpp', 'step.cpp', '__init__.py'))).hexdigest()[:12]


def one(a):
    """One robot, one walk. Only what the tables need."""
    u, kw = a; w = Walk(u, **kw)
    try: w.go()
    except RuntimeError as e: return dict(good=False, error=str(e))
    z, j, p = w.state(), w.joints(), w.watts(); imp = w.lands(); f = lambda x: [round(float(max(x[k], x[k + 6])), 2) for k in range(6)]
    return dict(good=bool(w.good()), up=z['fell'] < 0, t=round(z['t'], 2), s=round(z['s'], 2), lands=int(z['lands_l'] + z['lands_r']), tilt=round(z['tilt_max'], 4), ex=round(z['ex'], 4), ey=round(z['ey'], 4), nm=f(j['nm']), nm_land=f(j['nm_land']), amps=f(j['amps']), rms=f(j['rms']), one_w=round(z['one_w'], 1), over=f(j['capped_s']), trip=int(j['trip'].max()),
                foot=round(max(z['fz_l'], z['fz_r'])), impact=round(float(imp[:, 1].max()), 3) if len(imp) else 0., back_w=round(z['back_w'], 1), leg_w=round(z['leg_w'], 1), leg_j=round(z['leg_j'], 2), back_j=round(z['back_j'], 2), in_j=round(z['in_j'], 1), w_mean=round(float(p.mean()), 1), w_top=round(float(p.max()), 1))


def table(pool, scans, units, start):
    jobs = [(u, merge(start, kw)) for _, kw in scans for u in units]; r = pool.map(one, jobs, chunksize=1); n = len(units); out = {}
    for i, (name, _) in enumerate(scans):
        z = r[i * n:i * n + n]; ok = [x for x in z if x['good']]; out[name] = dict(robots=n, good=len(ok), up=sum(x.get('up', False) for x in z), failed=[u[1] for u, x in zip(units, z) if not x['good']], **{k: round(float(np.median([x[k] for x in ok])), 4) for k in ('tilt', 'ex', 'ey', 'foot', 'impact', 'back_w', 'w_mean', 'w_top') if ok}, **{k: [round(float(q), 1) for q in np.max([x[k] for x in ok], 0)] for k in ('nm', 'nm_land', 'amps', 'rms') if ok}, one_w_worst=max([x['one_w'] for x in ok], default=None), back_w_worst=max([x['back_w'] for x in ok], default=None), leg_w_worst=max([x['leg_w'] for x in ok], default=None), leg_j_worst=max([x['leg_j'] for x in ok], default=None), back_j_worst=max([x['back_j'] for x in ok], default=None), trips=sorted({x.get('trip', -1) for x in z} - {0}))
    return out


# ---- one leg drive goes silent mid step ------------------------------------------------------------------------------
RULES = {'carry on': 0, 'freeze every joint': 1, 'undo or finish, whichever is nearer': 2, 'always finish': 3, 'always undo': 4}
WAYS = {'hold where it is (10)': 10, 'brake to stop (12)': 12, 'short the windings (15)': 15, 'go limp (0)': 0}
PHASES = {'weight shifting': .75, 'foot rising': .2, 'foot at the top': .5, 'foot coming down': .8}     # share of the shift before, or of the lift itself
def moment(w, move, phase, rest1): a, b = w.moves[move][:2]; both = a - (w.moves[move - 1][1] if move else 0); return rest1 + (a - .25 * both if phase == 'weight shifting' else a + PHASES[phase] * (b - a))
def drop(a):
    """One robot, one joint, one moment: every rule tried from the same instant."""
    u, kw, joint, move, phase, ways, rules, after = a; g = GAINS | kw.get('gains', {}); w = Walk(u, **kw); t = moment(w, move, phase, g['rest1']); out = []
    if not w.go(t - .004): return []
    w.L.st_save(w.h); lifted = w.moves[move][2]; side = NAMES.index(joint) // 6; role = 'lifted leg' if side == lifted else 'carrying leg'
    for way in ways:
        for rule in rules:
            w.L.st_back(w.h); w.L.st_rule(w.h, RULES[rule]); w.event(0., 6, joint, WAYS[way]); w.event(t, 'bus', joint)
            try: ok = w.go(t + after)
            except RuntimeError: ok = False
            z = w.state(); out.append(dict(unit=u[1], joint=joint.split('_', 1)[1], role=role, phase=phase, move=move, way=way, rule=rule, up=bool(ok), tilt=round(z['tilt_max'], 3), fell_after=round(z['fell'] - t, 2) if z['fell'] >= 0 else None, foot=round(max(z['fz_l'], z['fz_r'])), trip=int(w.joints()['trip'].any())))
    return out
def drops(pool, units, ways, rules, start, moves=(5,), after=5.):
    J = [(u, start, f'{s}_{j}', m, p, ways, rules, after) for u in units for s in ('left', 'right') for j in LEG for m in moves for p in PHASES]; r = [x for z in pool.map(drop, J, chunksize=2) for x in z]; T = {}
    for way in ways:
        for rule in rules:
            z = [x for x in r if x['way'] == way and x['rule'] == rule]; k = {}
            for x in z: k.setdefault(x['unit'], []).append(x['up'])
            T[f'{way} | {rule}'] = dict(robots=len(k), trials=len(z), up=sum(x['up'] for x in z), robots_never_fell=sum(all(v) for v in k.values()), worst_robot=round(min(np.mean(v) for v in k.values()), 3) if k else None, best_robot=round(max(np.mean(v) for v in k.values()), 3) if k else None, by_robot={a: f'{sum(v)}/{len(v)}' for a, v in k.items()}, by_joint={f'{j}, {ro}': f"{sum(x['up'] for x in z if x['joint'] == j and x['role'] == ro)}/{sum(1 for x in z if x['joint'] == j and x['role'] == ro)}" for j in LEG for ro in ('carrying leg', 'lifted leg')}, by_phase={p: f"{sum(x['up'] for x in z if x['phase'] == p)}/{sum(1 for x in z if x['phase'] == p)}" for p in PHASES})
    return T


def retuned():
    """The best settings that tune.py found for the sensor on the motor (tune3, carried on in tune5 with ten robots) and for a soft floor (tune4), searched on development robots 1-10 and 1-6."""
    from .tune import split
    b = {n: dict(zip(('gains', 'steps'), split(json.loads((OUT / f'tune{n}.json').read_text())['best']))) for n in (5, 4)}; m = dict(err=dict(after_gear=0.)); return [('sensor on the motor only, settings as before', m), ('sensor on the motor only, its own settings', b[5] | m)] + [(f'{x} kN/m, settings for a soft floor', b[4] | dict(law=dict(k=x * 1e3))) for x in (10, 14, 20)]
def _latch(a):
    u, joint, move, phase = a; w = Walk(u, who='reve', rule=2); w.event(moment(w, move, phase, GAINS['rest1']), 'off', joint); ok = w.go(); return dict(up=bool(ok), joint=joint)
def latch(pool):
    """One Revision E leg drive stops itself in mid walk, as its reader at e77d0b5 does after a single bad angle reading, and lets go. One joint and one moment for each robot, dealt out in turn."""
    J = [(u, f'{s}_{j}', 5 + i % 2, p) for i, (u, (s, j), p) in enumerate(zip(REV, [(s, j) for s in ('left', 'right') for j in LEG] * 2, list(PHASES) * 6))]; r = pool.map(_latch, J, chunksize=1)
    return {'one leg drive lets go': dict(robots=len(r), up=sum(x['up'] for x in r), survived=[x['joint'] for x in r if x['up']])}


HEAD = dict(retuned='Settings searched again', floor='Drive, stiffness under each corner of the sole', zero='Spread of the angle zeros, 1 sigma', bend='Crookedness of the joint sensor', mount='Tilt of the body sensor in its mount, 1 sigma', loss='Drive, messages', together='All small errors together', delay='Extra delay on every order', rate='Orders a second', gain='Torque scale error, 1 sigma', offset='Constant torque error, 1 sigma', friction='Gear friction', play='Gear play', peak='Peak torque and current', ratio='Leg gear', wander='Slow current error, 1 sigma', noise='Torque noise on each order, 1 sigma', stops='The drive stops itself at this error', sensor='Where the joint angle is read', lift='Foot lift', tilt='Tilt filter memory', pace='Pace', length='Step length', measure='After a foot lands', who='Drive and orders a second', confirm='24 new robots')
def markdown(n):
    """The report's table, made from the saved file."""
    r = json.loads((OUT / f'{n}.json').read_text())['result']
    if 'drop' in n:
        ways, rules = [list(dict.fromkeys(k.split(' | ')[i] for k in r)) for i in (0, 1)]; t = [f'| Rule | {" | ".join(ways)} |', '|---|' + '---:|' * len(ways)]
        return '\n'.join(t + [f'| {q[0].upper() + q[1:]} | ' + ' | '.join(f"{r[f'{w} | {q}']['up']}/{r[f'{w} | {q}']['trials']}" for w in ways) + ' |' for q in rules]) + '\n'
    return '\n'.join([f'| {HEAD[n]} | Robots that finished |', '|---|---:|'] + [f"| {k} | {x['good']} of {x['robots']} |" for k, x in r.items()]) + '\n'


def fill():
    """Put the saved tables into the report."""
    import re; p = HERE.parents[3] / 'docs/independent-commercial/topics/STEPPING.md'; p.write_text(re.sub(r'(<!-- table (\w+) -->\n).*?(<!-- end -->)', lambda m: m[1] + markdown(m[2]) + m[3], p.read_text(), flags=re.S))


def save(name, r, **k):
    OUT.mkdir(exist_ok=True); (OUT / f'{name}.json').write_text(json.dumps(dict(command=f'bin/heavy python3 -B -m independent.commercial.studies.stepping.study {name}', written=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), code=version(), pin='no Revision E code run; its numbers read at e77d0b5', **k, result=r), indent=1) + '\n')
FIRST = '0b5760c56eca'      # the version before the review of 2026-12-22. It only gained sensor errors that are off by default. `confirm` (144 walks) was run again and came out identical to the last digit (results/before), so the older scans stand
def names(u): return f'{u[0][0]} {u[0][1]}-{u[-1][1]}'


def part(pool, name):
    t = time.time()
    if name in SCANS: r = table(pool, SCANS[name], SEL, base()); save(name, r, units=names(SEL))
    elif name in REVIEW: r = table(pool, REVIEW[name], REV, base()); save(name, r, units=names(REV))
    elif name == 'retuned': r = table(pool, retuned(), REV, base()); save(name, r, units=names(REV))
    elif name == 'latch': r = latch(pool); save(name, r, units=names(REV))
    elif name == 'confirm':
        r = table(pool, [('moteus, 12:1', {}), ('moteus, 15:1', dict(ratio=15.)), ('moteus, 12:1, sensor on the motor only', dict(err=dict(after_gear=0.))), ('Revision E, 12:1', dict(who='reve')), ('Revision E at 250 Hz', dict(who='reve', hz=250.)), ('moteus at 1000 Hz', dict(hz=1000.))], CONF, base())
        save(name, r, units=names(CONF))
    elif name == 'drop': r = drops(pool, SEL[:4], ['hold where it is (10)'], list(RULES), base(), after=5.); save(name, r, units=names(SEL[:4]))
    elif name == 'dropconfirm': r = drops(pool, CONF[:6], ['hold where it is (10)', 'brake to stop (12)', 'go limp (0)'], ['carry on', 'undo or finish, whichever is nearer'], base(), moves=(6,), after=5.); save(name, r, units=names(CONF[:6]))
    else: raise SystemExit(f'unknown part {name}. Parts: {PARTS}')
    print(f'--- {name} {time.time() - t:.0f} s'); [print(f'{k:60}', {a: v for a, v in x.items() if a in ('robots', 'good', 'up', 'trials', 'robots_never_fell', 'tilt', 'nm', 'back_w_worst')}, flush=True) for k, x in r.items()]
PARTS = [*SCANS, 'confirm', 'drop', 'dropconfirm', *REVIEW, 'latch', 'retuned']
if __name__ == '__main__':
    if sys.argv[1:] == ['report']: fill(); raise SystemExit
    with Pool(4) as pool:
        for n in sys.argv[1:] or PARTS: part(pool, n)
