"""Every fault run behind GUARDPACK.md. SPDX-License-Identifier: MIT       run.sh lists the parts. Raw rows go to build/guardpack/PART.N.jsonl, results/ holds what the page quotes.

OUR SIMULATION, with the maker's or the project's control code in the loop. Each fault is run twice on the same machine:
  dry: nothing outside the drive's own program acts. Every check writes down when it would have stopped the joint. This says who notices, alone.
  act: everything acts together, the drive checks with the NEW limits and the card with GUARD's rules f. This says how far the joint and hand go.
"""
import json, math, sys
import numpy as np
from independent.commercial.studies.guardpack import sim as S
from independent.commercial.studies.guard.study import hand, path
END = .5
e = lambda x, pp: x / pp                       # electrical rad to rad at the motor shaft
FAULTS = {'none': None, 'angle freezes': dict(type='enc_freeze'), **{f'angle slips {x:g}': dict(type='enc_jump', value=x) for x in (.2, .4, .8, 1.57, 3.14)}, **{f'angle flips {x:g}': dict(type='enc_flick', value=x, n=50) for x in (.8, 3.14)},
          'current reads zero': dict(type='phase_sensor'), 'current stuck at last value': dict(type='phase_stuck'), 'current reads half': dict(type='phase_gain', value=.5), **{f'current offset {x} A': dict(type='phase_offset', value=float(x)) for x in (3, 6, 12)},
          **{f'resistance x{x:g}': dict(type='resistance', value=x) for x in (1.5, 2.5, 4)}, **{f'magnets {x:.0%}': dict(type='magnet', value=x) for x in (.9, .75, .5)}, 'open phase': dict(type='open_phase'), 'program freezes': dict(type='hang')}
SLOW = [f for f in FAULTS if f == 'none' or f.split()[0] in ('current', 'resistance', 'magnets', 'open') or f in ('angle slips 0.2', 'angle slips 0.4')]
ARM = ['none', 'angle freezes', 'angle slips 0.8', 'angle slips 3.14', 'current reads zero', 'current reads half', 'current offset 12 A', 'resistance x4', 'magnets 50%', 'open phase', 'program freezes']      # on the whole arm, to save time
NOTES = 'note_jump note_emf note_emf_old note_sum note_sum_old note_volts own_t gates_off_t'.split()


def when(u, motion, t): return t + 8e-3 * np.random.default_rng([u['seed'], round(1e4 * t), len(motion)]).random()
def plant(f, u, joint, t, pp):
    if FAULTS.get(f) is None: return [dict(type='none', t=t)]
    z = dict(FAULTS[f], joint=joint, t=t)
    if f.startswith('angle') and 'value' in z: z['value'] = e(z['value'], pp) * (1 if u['index'] % 2 else -1)      # half the machines each way
    if f.startswith('current offset'): z['value'] *= 1 if u['index'] % 2 else -1
    return [z]


def one(mode, who, kind, i, motion, t, fault, joint, stream, ref={}):
    u = S.unit(stream, i, kind); tt = when(u, motion, t); pp = S.KINDS[kind]['joints'][joint]['pp']; end = 3.4 if motion == 'work' else tt + END; tag = dict(mode=mode, who=who, kind=kind, unit=i, motion=motion, t=t, fault=fault, joint=joint)
    if mode == 'act':
        key = (who, kind, i, motion, t, stream)
        if key not in ref: r = S.run(S.case(kind, who, u, S.PLANS[kind][motion], end, faults=[dict(type='none', t=tt)], sup=dict(plant_pause_t=tt, arrangement=4, rules=S.G.bit('limit')))); assert not r.err and r['trip_t'] is not None, r.err; ref[key] = hand(kind, r, tt)[1], turned(r, tt)
    r = S.run(S.case(kind, who, u, S.PLANS[kind][motion], end, dry=mode == 'dry', faults=plant(fault, u, joint, tt, pp)))
    if r.err: return dict(tag, error=r.err)
    ms = lambda x: None if x is None else 1e3 * (x - tt)
    z = dict(tag, i_peak=r['i_peak_a'][joint], volts=max(r['bus_max_v'], r['drive_v_max']), own_code=r['own_code'][joint])
    if mode == 'dry': return dict(z, **{k: ms(r[k][joint]) for k in NOTES}, other_joint=any(r[k][j] is not None for k in ('note_jump', 'note_emf', 'note_sum') for j in range(len(r['own_t'])) if j != joint), **{'rule_' + k: ms(x) for k, x in zip(S.RULE, r['rule_t'])}, off_path_mm=hand(kind, r, tt)[0])
    off, went = hand(kind, r, tt); q = r.tr['q'][r.tr['t'] > r.tr['t'][-1] - .05]; seen = r['trip_t'] is not None
    return dict(z, notice_ms=ms(r['trip_t']), why=r['trip_why'], drive_check=r['dc_fault'][joint], off_path_mm=off, moved_mm=went, extra_mm=max(0., went - ref[key][0]) if seen else off, extra_deg=max(0., turned(r, tt)[joint] - ref[key][1][joint]) if seen else float(np.degrees(np.abs(r.tr['q'] - r.tr['qplan'])[r.tr['t'] >= tt][:, joint].max())), still=bool(np.ptp(q, axis=0).max() < .004))
def turned(r, t): q = r.tr['q'][r.tr['t'] >= t]; return np.degrees(np.abs(q - q[0]).max(0))


def jobs(part):
    """heavy: 6 machines with moteus and 4 with Revision E, one fault at a time. arm: 3 machines and 1, fault in shoulder or elbow. work: three seconds of lifting and lowering, for faults that need time."""
    name, st = part.split('_'); w = S.WHEN; F = ARM if name == 'arm' else list(FAULTS); st = dict(dev='development', con='confirmation')[st]; n = {'heavy': 6, 'arm': 3, 'work': 6, 'armwork': 2}[name]; n = 2 if st == 'development' else n
    kind = 'arm' if name.startswith('arm') else 'heavy'; J = (0, 1) if kind == 'arm' else (0,)
    if 'work' in name: return [('dry', who, kind, i, 'work', .75, f, j, st) for i in range(n) for who in ('moteus', 'reve')[:1] for f in SLOW for j in J]
    less = {'heavy': 4, 'arm': 1}[kind] if st != 'development' else 1      # Revision E runs take four times as long: fewer machines, and on the arm no dry runs
    return [(m, who, kind, i, mo, t, f, j, st) for i in range(n) for mo, ts in w[kind].items() for t in ts for who in ('moteus', 'reve') for m in ('dry', 'act') for f in F for j in J if (f != 'none' or not j or m == 'dry') and not (who == 'reve' and (i >= less or (kind == 'arm' and m == 'dry')))]


def go(part, k, of):
    p = S.WORK / f'{part}.{int(k):02d}.jsonl'; J = jobs(part)[int(k)::int(of)]; done = {tuple(r[x] for x in ('mode', 'who', 'kind', 'unit', 'motion', 't', 'fault', 'joint')) for r in rows(part)}
    with p.open('a') as o:
        for j in J:
            if j[:8] not in done: o.write(json.dumps(one(*j), default=float) + '\n'); o.flush()


def rows(part):
    """Each run once. A part restarted with another job list can hold the same run in two files; the simulation is repeatable, so the two must agree."""
    d = {}
    for r in (json.loads(l) for f in sorted(S.WORK.glob(f'{part}.*.jsonl')) for l in f.read_text().splitlines()):
        k = tuple(r[x] for x in ('mode', 'who', 'kind', 'unit', 'motion', 't', 'fault', 'joint')); assert d.setdefault(k, r) == r, ('two different answers to one run', k)
    return list(d.values())


# ---- a few bad readings, against a healthy twin of the same machine
SIZES = (.04, .0785, .157, .5, 1.415)      # rad at the motor shaft. The first three are 0.8, 1.57 and 3.14 electrical rad. 1.415 is also half an electrical turn off, after four whole ones
BAD = [(n, x) for n in (1, 2, 3, 5, 9, 12) for x in SIZES]
def bad(part, k, of):
    """n wrong angle readings in a row. The wrong torque is the motor's true torque less that of the same machine without the fault: identical up to the fault, since every random stream is the same.
    loose: moteus with the maker's velocity-error fault raised out of reach (the factory has it off). Everything else as recommended."""
    st = dict(dev='development', con='confirmation')[part.split('_')[1]]; p = S.WORK / f'{part}.{int(k):02d}.jsonl'
    J = [(who, i, mo, t) for i in range(2 if st == 'development' else 6) for mo, ts in S.WHEN['heavy'].items() for t in ts for who in ('moteus', 'loose', 'reve')][int(k)::int(of)]
    with p.open('w') as o:
        for who, i, mo, t in J:
            u = S.unit(st, i, 'heavy'); tt = when(u, mo, t)
            def mk(f, **k_):
                c = S.case('heavy', 'reve' if who == 'reve' else 'moteus', u, S.PLANS['heavy'][mo], tt + .35, faults=f, **k_)
                if who == 'loose': c['joints'][0]['options']['servo.fault_velocity_error'] = 1e6
                return S.run(c, trace=20000)
            h = mk([dict(type='none', t=tt)]); s = mk([dict(type='none', t=tt)], sup=dict(plant_pause_t=tt, arrangement=4, rules=S.G.bit('limit')))
            for n, x in dict(moteus=BAD, loose=[(n, x) for n in (1, 3, 9, 12) for x in SIZES[3:]], reve=[(1, x) for x in SIZES] + [(9, .157)])[who]:
                r = mk([dict(type='enc_bad', joint=0, t=tt, n=n, value=x * (1 if i % 2 else -1))]); T = r.tr; m = min(len(T['t']), len(h.tr['t'])); a = T['t'][:m] >= tt; dt = (T['tm'][:m] - h.tr['tm'][:m])[:, 0]; d = dt[a]; ta = T['t'][:m][a] - tt; w = ta < 5e-3; q = np.degrees((T['q'][:m] - h.tr['q'][:m])[a][:, 0])
                o.write(json.dumps(dict(who=who, unit=i, motion=mo, t=t, n=n, size=x, before=float(np.abs(dt[~a]).max()), stopped=r['trip_t'] is not None, notice_ms=None if r['trip_t'] is None else 1e3 * (r['trip_t'] - tt), own=r['own_t'][0] is not None, own_code=r['own_code'][0], check=r['dc_fault'][0],
                    wrong_torque_nm=float(15 * np.abs(d[w]).max()), impulse_nms=float(15 * np.trapezoid(d[w], ta[w])), i_peak=r['i_peak_a'][0], i_peak_healthy=h['i_peak_a'][0],
                    moved_deg=float(np.abs(q).max()), hand_mm=float(400 * np.radians(np.abs(q).max())), beyond_pause_deg=float(max(0, turned(r, tt)[0] - turned(s, tt)[0]))), default=float) + '\n'); o.flush()


if __name__ == '__main__': globals()[sys.argv[1]](*sys.argv[2:])
