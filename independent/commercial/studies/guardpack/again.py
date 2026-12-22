"""Runs added after an independent review of GUARDPACK.md. SPDX-License-Identifier: MIT       again.sh PART SLICES. Raw rows go to build/guardpack/again.PART.N.jsonl

OUR SIMULATION, with the maker's or the project's control code in the loop, as in study.py.
  margins  healthy heavy joints on 16 development machines: how close does each drive come to the limits on its own? This sets each drive's own limits (`own_limits`).
  score    the same faults, at random moments of fast and slow moves, on fresh machines, with the shared limits and with each drive's own.
  speed    slips of 46 electrical degrees at random moments, for the table of stops against joint speed.
  loose    the elbow runs where only the maker's own rules had acted, again with everything acting and those rules out of reach; then the same question on fresh arms.
  brake    a frozen program with brakes that need 20 to 32 ms (STOPBOARD.md expects 24 to 32).
  long     three seconds of lifting and lowering after a slip of 46 degrees or a frozen angle.
  walk     the position-error limit PACKAGE.md gives for walking, 0.6 rad at the joint, against the 0.22 of every other run here; and fet_junction_hot_start 1.
The volts a phase loses to dead time are dead time x switching rate x supply. The x1's dead time is not published. The maker's heat model holds .7 uV s of diode loss, "raised from
the fitted 0.33" (vendor/moteus/fw/moteus_hw.cc:600, dfd74db). At .8 V per diode (our estimate) that is 875 ns, or 412 ns from the fit. The setting itself, 50 ns, is already the
shortest the driver chip offers (fw/drv8323.cc:339). Revision E: 100 ns is GUARD's choice, 180 ns the project's own placeholder for silicon switches (reve/lab/learn.py, e77d0b5).
"""
import json, os, sys
import numpy as np
from independent.commercial.studies.guardpack import sim as S, study as Y, tables as T
from independent.commercial.studies.guard.study import hand
DRIVES = {'x1': dict(who='moteus', dead=875e-9, soft=1), 'x1, fitted dead time': dict(who='moteus', dead=412.5e-9, soft=1), 'x1, loss measured': dict(who='moteus', dead=875e-9, soft=1, known=.8), 'x1, softer correction': dict(who='moteus', dead=875e-9, soft=6),
          'Revision E': dict(who='reve', dead=100e-9, soft=1), 'Revision E, 180 ns': dict(who='reve', dead=180e-9, soft=1), 'Revision E, 400 ns': dict(who='reve', dead=400e-9, soft=1), 'Revision E, loss measured': dict(who='reve', dead=100e-9, soft=1, known=.8)}
# known: the share of each board's own unknown dead-time volts that a set-up measurement removes. Every board starts with .15 V unknown, 1 sigma; .8 leaves .03 V. softer correction: fades in over 6 A instead of 1 A
FAULTS = {'none': None, 'slip 23': dict(type='enc_jump', value=.4 / 20), 'slip 46': dict(type='enc_jump', value=.8 / 20), 'resistance x2.5': dict(type='resistance', value=2.5), 'resistance x4': dict(type='resistance', value=4.), 'magnets 75%': dict(type='magnet', value=.75), 'magnets 50%': dict(type='magnet', value=.5), 'current reads half': dict(type='phase_gain', value=.5), 'current offset 3 A': dict(type='phase_offset', value=3.), 'angle freezes': dict(type='enc_freeze')}


def limits(c, name, scale):
    """Another drive's dead time, and its limits as shares of the shared ones: winding (volts, speed share and resistance room alike) and the three-current sum."""
    D = DRIVES[name]; w, s = scale
    for j in c['joints']:
        old = 100e-9 if D['who'] == 'reve' else S.M83['dead']; j['bridge']['deadtime_s'] = D['dead']; j['check_dead_v'] = 1 + (j['check_dead_v'] - 1) * old / D['dead'] * (1 - D.get('known', 0))      # the unknown part stays the same number of volts
        j['check_emf'] *= w; j['check_emf_fast'] *= w; j['check_r_tol'] *= w; j['check_sum_a'] *= s
    return c
def go(c, soft=1): os.environ['DC_SOFT'] = str(soft); r = S.run(c, exe='arm' if soft == 1 else 'arm_soft'); assert not r.err, r.err; return r
def motions(i, stream, n=3):
    """The four stock moves, two slow ones, and n random ones of this machine."""
    g = np.random.default_rng([S.STREAM[stream], i, 5]); P = {m: S.PLANS['heavy'][m] for m in ('lift', 'lower', 'move', 'hold')}
    for m in ('lift', 'lower'): a, b = (-.5, .5) if m == 'lift' else (.5, -.5); P['slow ' + m] = S.seq('h', [a], (.2, 1., [b]), joint_space=1)
    for k in range(n): a = float(g.uniform(-2.2, .6)); b = float(np.clip(a + g.choice([-1, 1]) * g.uniform(.3, 1.2), -2.4, .9)); P[f'random {k}'] = S.seq('h', [a], (.2, float(g.uniform(.3, 1.2)), [b]), joint_space=1)
    return P
def end(p): m = p['moves'][0]; return m['t'] + m['dur']


def margins(name, i):
    D = DRIVES[name]; u = S.unit('development', i, 'heavy')
    for m, p in motions(i, 'development').items():
        r = go(limits(S.case('heavy', D['who'], u, p, end(p) + .25, faults=[dict(type='none', t=.3)]), name, (1, 1)), D['soft']); yield dict(drive=name, unit=i, motion=m, share=r['dc_share'][0], sum_a=r['dc_sum'][0], stopped=r['trip_t'] is not None)


def own_limits():
    """One rule: each drive's largest healthy value on the 16 development machines sits at the same share of its limit as the x1's does. The x1 keeps the shared limits."""
    R = rows('margins'); top = {d: (max(r['share'] for r in q), max(r['sum_a'] for r in q)) for d in DRIVES if (q := [r for r in R if r['drive'] == d])}
    return top, {d: (a / top['x1'][0], b / top['x1'][1]) for d, (a, b) in top.items()}


def score(name, which, i):
    D = DRIVES[name]; u = S.unit('fresh', i, 'heavy'); sc = own_limits()[1][name] if which == 'own' else (1, 1)
    for m, p in motions(i, 'fresh', 0).items():
        t = .2 + (end(p) - .2) * float(np.random.default_rng([u['seed'], len(m), 9]).uniform(.15, .85)) if m != 'hold' else .4
        for f, x in FAULTS.items():
            x = dict(x or dict(type='none'), joint=0, t=t)
            if f.split()[0] == 'slip' or 'offset' in f: x['value'] *= 1 if i % 2 else -1
            r = go(limits(S.case('heavy', D['who'], u, p, t + .5, faults=[x]), name, sc), D['soft']); yield dict(drive=name, limits=which, unit=i, motion=m, fault=f, speed=float(abs(r.tr['qd'][np.searchsorted(r.tr['t'], t), 0])), stopped=r['trip_t'] is not None and r['trip_t'] >= t, early=r['trip_t'] is not None and r['trip_t'] < t, ms=None if r['trip_t'] is None else 1e3 * (r['trip_t'] - t), off_path_mm=hand('heavy', r, t)[0], share=r['dc_share'][0], sum_a=r['dc_sum'][0])


def speed(i):
    u = S.unit('fresh', i, 'heavy'); g = np.random.default_rng([u['seed'], 77])
    for m, p in motions(i, 'fresh').items():
        if m == 'hold': continue
        for k in range(4):
            t = .2 + (end(p) - .2) * float(g.uniform(.05, .95)); v = .8 / 20 * (1 if k % 2 else -1); r = go(S.case('heavy', 'moteus', u, p, t + .5, faults=[dict(type='enc_jump', joint=0, t=t, value=v)])); yield dict(unit=i, motion=m, k=k, value=v, speed=float(abs(r.tr['qd'][np.searchsorted(r.tr['t'], t), 0])), stopped=r['trip_t'] is not None, off_path_mm=hand('heavy', r, t)[0])


RULES = {'package': {}, 'speed rule off': {'servo.fault_velocity_error': 1e6}, 'both rules off': {'servo.fault_velocity_error': 1e6, 'servo.fault_position_error': 1e6}}
def _opt(c, o):
    for j in c['joints']: j['options'].update(o)
    return c
def _tell(r, t, j, kind): return dict(ms=None if r['trip_t'] is None else 1e3 * (r['trip_t'] - t), why=r['trip_why'], check=r['dc_fault'][j], off_path_mm=hand(kind, r, t)[0])
def loose(part, i):
    if part == 'same':      # the 23 runs the page used to call "acted alone"
        for r in Y.rows('arm_con'):
            if r['unit'] == i and r['mode'] == 'dry' and r['who'] == 'moteus' and set(T.noticed_by([r])) == {'own'}:
                u = S.unit('confirmation', i, 'arm'); j = r['joint']; t = Y.when(u, r['motion'], r['t']); f = Y.plant(r['fault'], u, j, t, S.KINDS['arm']['joints'][j]['pp'])
                yield dict(part=part, unit=i, motion=r['motion'], fault=r['fault'], joint=j, own_code=r['own_code'], **{k: _tell(go(_opt(S.case('arm', 'moteus', u, S.PLANS['arm'][r['motion']], t + .5, faults=f), o)), t, j, 'arm') for k, o in RULES.items()})
    else:
        u = S.unit('fresh', i, 'arm')
        for m in ('lift', 'lower', 'hold', 'move'):
            for j in (0, 1):
                for f in ('angle freezes', 'angle slips 1.57', 'angle slips 3.14'):
                    t = Y.when(u, m, S.WHEN['arm'][m][0]); x = Y.plant(f, u, j, t, S.KINDS['arm']['joints'][j]['pp']); yield dict(part=part, unit=i, motion=m, fault=f, joint=j, **{k: _tell(go(_opt(S.case('arm', 'moteus', u, S.PLANS['arm'][m], t + .5, faults=x), RULES[k])), t, j, 'arm') for k in ('package', 'speed rule off')})


def brake(who, i):
    u = S.unit('confirmation', i, 'heavy')
    for t0 in S.WHEN['heavy']['lower']:
        t = Y.when(u, 'lower', t0)
        for b in (.020, .024, .028, .032): r = go(S.case('heavy', who, u, S.PLANS['heavy']['lower'], t + .5, faults=[dict(type='hang', joint=0, t=t)], sup=dict(brake_s=b))); yield dict(who=who, unit=i, t=t0, brake_ms=1e3 * b, off_path_mm=hand('heavy', r, t)[0])


def long(kind, i):
    u = S.unit('fresh', i, kind); t = .75
    for j in range(2 if kind == 'arm' else 1):
        pp = S.KINDS[kind]['joints'][j]['pp']
        for f, x in (('none', dict(type='none')), ('slip +46', dict(type='enc_jump', value=.8 / pp)), ('slip -46', dict(type='enc_jump', value=-.8 / pp)), ('angle freezes', dict(type='enc_freeze'))):
            r = go(S.case(kind, 'moteus', u, S.PLANS[kind]['work'], 3.8, faults=[dict(x, joint=j, t=t)])); yield dict(kind=kind, unit=i, joint=j, fault=f, **_tell(r, t, j, kind))


def walk(i):
    u = S.unit('fresh', i, 'heavy')
    for m in ('lift', 'lower', 'move', 'hold'):
        t = S.WHEN['heavy'][m][0]
        for f in ('none', 'angle freezes', 'angle slips 1.57', 'angle slips 3.14'):
            for k, o in {'package': {}, 'walking': {'servo.fault_position_error': .6 * S.N / S.TAU}, **({'hot start 1': {'servo.fet_junction_hot_start': 1}} if f == 'none' else {})}.items():
                a, d = (go(_opt(S.case('heavy', 'moteus', u, S.PLANS['heavy'][m], t + .5, dry=dry, faults=Y.plant(f, u, 0, t, 20)), o)) for dry in (False, True))
                yield dict(unit=i, motion=m, fault=f, setting=k, **_tell(a, t, 0, 'heavy'), share=a['dc_share'][0], alone_ms=None if d['own_t'][0] is None else 1e3 * (d['own_t'][0] - t))


PARTS = dict(margins=[(d, i) for d in DRIVES for i in range(4 if 'softer' in d else 16)],
             score=[(d, w, i) for i in range(8) for d, w in (('x1', 'shared'), ('x1, fitted dead time', 'own'), ('Revision E', 'shared'), ('Revision E', 'own'), ('Revision E, 180 ns', 'own'), ('x1, loss measured', 'own'))],
             speed=[(i,) for i in range(12)], loose=[('same', i) for i in range(3)] + [('fresh', i) for i in range(6)], brake=[('moteus', i) for i in range(6)] + [('reve', i) for i in range(4)], long=[(k, i) for k in ('arm', 'heavy') for i in range(3)] + [('arm', i) for i in range(3, 9)], walk=[(i,) for i in range(6)])
def do(part, k, of):
    f = S.WORK / f'again.{part}.{int(k):02d}.jsonl'; out = []
    for a in PARTS[part][int(k)::int(of)]: out += list(globals()[part](*a))
    t = f.with_suffix(f'.{os.getpid()}'); t.write_text(''.join(json.dumps(x, default=float) + '\n' for x in out)); t.replace(f)
def rows(part): return [json.loads(l) for f in sorted(S.WORK.glob(f'again.{part}.*.jsonl')) for l in f.read_text().splitlines()]


if __name__ == '__main__': do(*sys.argv[1:])
