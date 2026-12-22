"""Every run behind GUARD.md. SPDX-License-Identifier: MIT        from the repository root: studies/guard/run.sh lists the parts

OUR SIMULATION. `hours` and `join` use the reduced arm (count.cpp); `faults` runs the maker's or the project's control code (sim.py).
Streams: rules and limits were settled on development machines (21), and counted once on fresh ones (23). `card` is the accelerated count (24).
"""
import json, math, os, subprocess as sp, sys
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.stats import chi2, beta, gamma
from independent.commercial.studies.guard import sim as S
STREAM = dict(development=21, confirmation=23, accelerated=24, sweep=25, heavy=26)
CAUSE = {-1: 'nothing near', 0: 'host pause', 1: 'bus blocked', 2: 'push', 3: 'new load', 4: 'card sensor glitch', 5: 'fault-wire glitch'}
WHY = {**{i: x for i, x in enumerate('ok,off command,too fast,overspeed,angles disagree,drive silent,drive fault,supply voltage,supply current,own sensor,joint limit,host silent'.split(','))},
       **{20 + i: x for i, x in enumerate('ok,off command,too fast,overspeed,angles disagree,not doing as told,drive silent,drive fault,own sensor,joint limit,host silent,fault wire'.split(','))}}
NAMES = {'old': 'watcher as first tested', 'a': 'watcher with the known mistakes fixed', 'b': 'checks inside the drive, card on wires only', 'c': 'output angle sensor only', 'd': 'graded card, all rules', 'f': 'graded card plus checks inside the drive'}
FASTER = {-1: 0, 0: 1, 1: 1, 2: 1, 3: 0, 4: 1, 5: 1}       # which causes the `faster` switch speeds up
FIELD = 't cause why joint removed before_grip removed_ms more fall pause_travel removed_dead'.split()
PARTS = S.WORK / os.environ.get('FRESH', 'fresh4')


def upper(k, hours, conf=.95): return 500 * chi2.ppf(conf, 2 * (k + 1)) / 2 / hours
def rate(k, hours): return dict(count=int(k), hours=float(hours), per_500h=500 * k / hours, upper_95=upper(k, hours))
def clustered(per_machine, hours, worst=1):
    """Upper 95 % limit on a rate when a badly matched machine fails again and again. per_machine: events on each machine that had any. worst: events in one
    go that the next, unseen machine might bring. Fay and Feuer 1997, gamma method, each machine one draw whose size is its count. All counts 1: the plain Poisson limit."""
    y = sum(per_machine) / hours; v = sum(x * x for x in per_machine) / hours**2; w = max([worst, *per_machine]) / hours; return 500 * gamma.ppf(.95, (y + w)**2 / (v + w * w), scale=(v + w * w) / (y + w))
def share(k, n): return float(beta.ppf(.95, k + 1, n - k))      # k bad machines among n: at most this share of all machines is bad, 95 % (Clopper and Pearson)
def weighted(counts, hours):
    """Events that were made to come faster count for more hours. counts: {speed-up: events}. Upper limit after Fay and Feuer 1997, gamma method."""
    y = sum(k / f for f, k in counts.items()) / hours; v = sum(k / f**2 for f, k in counts.items()) / hours**2; w = 1 / min(counts) / hours
    return dict(count=int(sum(counts.values())), hours=float(hours), per_500h=500 * y, upper_95=500 * gamma.ppf(.95, (y + w)**2 / (v + w * w), scale=(v + w * w) / (y + w)))


def hours(name, stream, kind, unit0, units, each, faster, *more):
    a = dict(arm=int(kind == 'arm'), stream=STREAM[stream], unit0=unit0, units=units, hours=each, faster=faster); a.update(x.split('=') for x in more)
    p = sp.run([str(S.WORK / f'count_{kind}'), *(f'{k}={v}' for k, v in a.items())], capture_output=True, text=True)
    if p.returncode: raise RuntimeError(p.stderr)
    PARTS.mkdir(parents=True, exist_ok=True); f = PARTS / f'{name}.{int(unit0):05d}.jsonl'; t = f.with_suffix('.tmp'); t.write_text(p.stdout); t.replace(f)


def rows(name): return [json.loads(l) for f in sorted(PARTS.glob(f'{name}.*.jsonl')) for l in f.read_text().splitlines()]


def total(R):
    H = sum(r['hours'] for r in R); f = R[0]['faster']; out = dict(machines=len(R), hours=H, faster=f, moves=sum(r['moves'] for r in R), pushes=sum(r['bumps'] for r in R), arrangements={})
    for a in NAMES:
        I = [dict(zip(FIELD, x), m=i) for i, r in enumerate(R) for x in r['incidents'][a]]
        def r_(z): n = Counter(x['m'] for x in z); return dict(rate(len(z), H), upper_95=float(clustered(list(n.values()), H)), machines=len(n), worst_machine=max(n.values(), default=0), share_of_machines_upper_95=share(len(n), len(R))) if f == 1 else weighted({1: sum(not FASTER[x['cause']] for x in z), f: sum(FASTER[x['cause']] for x in z)}, H)
        off = [x for x in I if x['removed']]; loose = [x for x in off if x['before_grip']]; on = [x for x in I if not x['removed']]
        by = lambda z, k, n: {n[c]: sum(x[k] == c for x in z) for c in sorted({x[k] for x in z})}
        out['arrangements'][a] = dict(name=NAMES[a], torque_removed=r_(off), of_those_before_the_brake_grips=r_(loose), pauses=r_(on), machines_with_a_removal=len({i for i, r in enumerate(R) if any(x[4] for x in r['incidents'][a])}), removed_by=by(off, 'why', WHY), removed_during=by(off, 'cause', CAUSE), paused_by=by(on, 'why', WHY), paused_during=by(on, 'cause', CAUSE),
            # what each false stop did to the arm, compared with a plain hold: with a good brake, and with every brake dead
            moved_over_10deg_with_good_brakes=r_([x for x in I if x['more'] > math.radians(10)]), falls_if_brakes_dead=r_([x for x in I if x['removed_dead'] and x['fall'] > math.radians(10)]), slips_over_10deg_but_held_if_brakes_dead=r_([x for x in I if not x['removed_dead'] and x['fall'] > math.radians(10)]), worst_more_deg=math.degrees(max([x['more'] for x in I], default=0)))
    out['top'] = {k: np.max([np.array(r['top'])[i] for r in R], 0).tolist() for i, k in enumerate('track fast over cross law quiet'.split())}; out['top_winding_gap'] = np.max([r['gap'] for r in R], 0).tolist()
    if 'share' in R[0]: out['winding_gap_as_share_of_limit'] = dict(highest=np.max([r['share'] for r in R], 0).tolist(), median=np.median([r['share'] for r in R], 0).tolist())
    return out


def join(name):
    d = total(rows(name)); S.save(name, dict(label='our simulation, reduced arm model', **d)); show(d)


KEEP = {'third_all': ('old', *'abcdf'), 'third_bf': 'bf', 'third_joint': ('old', *'abcdf')}      # an arrangement that was not run also shows no events: never report it
def jointhird():
    for n, k in KEEP.items():
        d = total(rows(n)); d['arrangements'] = {x: d['arrangements'][x] for x in k}; S.save(n, dict(label='our simulation, reduced arm model, third design', **d)); print(n); show(d)
    R = rows('third_all') + rows('third_bf'); d = total(R); H = d['hours']; n = d['machines']; x = {k: d['arrangements'][k] for k in 'bf'}
    S.save('third_sum', dict(label='our simulation, reduced arm model, third design: b and f on all fresh arm machines', **{**d, 'arrangements': x},
        rate_limit_if_one_bad_machine_removes={str(c): float(clustered([], H, c)) for c in (1, 3.3, 8)}, per_branch_factor=dict(by_watched_joints=24 / 6 / 3, by_loaded_joints=16 / 6 / 3))); print('sum', n, {k: (v['torque_removed'], v['pauses']['count']) for k, v in x.items()})


def history():
    """The two earlier counts, by machine. Their raw files are in build/guard; the counter had two mistakes then (GUARD.md)."""
    global PARTS; out = {}; keep = PARTS
    for name, where, file in (('first', 'fresh2', 'fresh_arm'), ('second', 'fresh3', 'second_arm')):
        PARTS = S.WORK / where; R = rows(file); H = sum(r['hours'] for r in R); f = [sum(bool(x[4]) for x in r['incidents']['f']) for r in R]; hit = [x for x in f if x]; g = np.random.default_rng(1); f = np.array(f)
        out[name] = dict(machines=len(R), hours=H, removals_f=int(f.sum()), per_machine=sorted(hit, reverse=True), per_500h=500 * f.sum() / H, limit_if_independent=float(upper(f.sum(), H)), limit_by_machine=float(clustered(hit, H)), limit_by_redrawing_machines=float(np.percentile([500 * g.choice(f, len(f)).sum() / H for _ in range(4000)], 95)), share_of_machines_upper_95=share(len(hit), len(R)), limit_if_a_bad_machine_removes={str(c): float(clustered(hit, H, c)) for c in (1, 3.3, 8)})
    PARTS = keep; S.save('history', dict(label='our simulation, earlier designs', **out)); print(json.dumps(out, indent=1))


STRESS = 'hard loss1 loss3 loss10 block cold brake wire5 wire20 hot60 hot100'.split()
def joinstress():
    out = {}
    for n in STRESS: d = total(rows(f'stress_{n}')); out[n] = dict(machines=d['machines'], hours=d['hours'], winding_gap_as_share_of_limit=d['winding_gap_as_share_of_limit'], arrangements={k: {q: d['arrangements'][k][q] for q in ('torque_removed', 'pauses', 'removed_by', 'falls_if_brakes_dead')} for k in 'abf'}); print(n, d['machines'], {k: (v['torque_removed']['count'], v['torque_removed']['machines'], v['pauses']['count'], v['removed_by']) for k, v in out[n]['arrangements'].items()}, out[n]['winding_gap_as_share_of_limit']['highest'])
    S.save('third_stress', dict(label='our simulation, reduced arm model, third design', conditions=out))


# ---- the maker's own code on healthy arms: do the checks that the hour count leaves out come near their limits?
def margins(part, parts, first=20, count=20):
    """f armed, selection machines, full payload. A push of 40 or 110 N, 1 message in 100 lost, or a motor whose copper has 1.4 times the resistance that set-up measured."""
    f = PARTS / f'margins.{int(part):05d}.jsonl'; J = [(i, mo, w) for i in range(int(first), int(first) + int(count)) for mo in S.PLANS['arm'] for w in ('calm', 'push 40 N', 'push 110 N', '1 in 100 lost', 'hot motor')][int(part)::int(parts)]; PARTS.mkdir(parents=True, exist_ok=True)
    with f.open('w') as o:
        for i, mo, w in J:
            u = S.unit('selection', i, 'arm')
            if w == 'hot motor':
                for x in u['joints']: x['dev']['moteus']['config']['r_err'] = 1 / 1.4 - 1
            r = S.run(S.case('arm', 'moteus', 'f', u, S.PLANS['arm'][mo], .9, payload=1., loss=.01 if 'lost' in w else 1e-4, push=dict(t=.45, dur=.12, n=float(w.split()[1]), angle=(-1.2, 1.9)[i % 2]) if 'push' in w else None), trace=0)
            o.write(json.dumps(dict(unit=i, motion=mo, what=w, error=r.err, why=r.get('trip_why'), drive_check=r.get('dc_fault'), winding=r.get('dc_share'), current_sum=[x / (S.CHECK['sum'] * j['i_max']) for x, j in zip(r.get('dc_sum', []), S.KINDS['arm']['joints'])], speed=r.get('m_over'), volts=r.get('drive_v_max'), law=r.get('m_law')), default=float) + '\n'); o.flush()


def joinmargins():
    R = rows('margins'); out = {}
    for w in dict.fromkeys(r['what'] for r in R):
        z = [r for r in R if r['what'] == w]; ok = [r for r in z if not r['error']]; top = lambda k: np.max([r[k] for r in ok], 0).round(3).tolist()
        out[w] = dict(runs=len(z), errors=len(z) - len(ok), stops=sum(bool(r['why']) for r in ok), stopped_by=dict(Counter(r['why'] for r in ok if r['why'])), drive_checks_tripped=sum(any(r['drive_check']) for r in ok), winding_share_of_limit=top('winding'), current_sum_share_of_limit=top('current_sum'), joint_speed_rad_s=top('speed'), torque_gap_nm=top('law'), highest_drive_v=max(r['volts'] for r in ok))
    S.save('margins', dict(label="our simulation, maker's control code executed, arrangement f armed, healthy arms", machines=len({r['unit'] for r in R}), motions=len(S.PLANS['arm']), limits_v=dict(check=S.KINDS['arm']['v'] + 8, resistor_across_the_supply_from=S.KINDS['arm']['v'] + 5), conditions=out)); print(json.dumps(out, indent=1))


def voltage():
    """The drive's own voltage setting against our check at battery + 8 V, when the drive's supply wire is cut while it lowers a load."""
    out = []; case = S.case
    for over in (10., 6.4):
        def with_(*a, **k):
            c = case(*a, **k)
            for j in c['joints']: j['options']['servo.max_voltage'] = S.KINDS['heavy']['v'] + over
            return c
        S.case = with_
        for i in range(3):
            for t in WHEN['heavy']['lower']: x = one('f', 'heavy', i, 'lower', t, 'drive supply wire cut', 0, stream='development', ref={}); out.append(dict(setting_above_battery_v=over, unit=i, t=t, **{k: x[k] for k in ('notice_ms', 'volts', 'extra_mm', 'off_path_mm')}))
    S.case = case; g = lambda o, k: max(x[k] for x in out if x['setting_above_battery_v'] == o)
    d = {str(o): dict(notice_worst_ms=g(o, 'notice_ms'), highest_v=g(o, 'volts'), off_the_plan_mm=g(o, 'off_path_mm'), beyond_a_planned_pause_mm=g(o, 'extra_mm')) for o in (10., 6.4)}; S.save('voltage', dict(label="our simulation, maker's control code executed, three development machines, heavy joint at 42 V", worst=d, runs=out)); print(d)


def accel():
    """servo.default_accel_limit, turns/s2: how gently the maker's code stops by itself. The factory's 50 made moteus look worse than Revision E after a cut cable or a dead host."""
    out = {}; keep = S.ACCEL
    for S.ACCEL in (50., 400., 2000.):
        R = [(f, m, one('f', 'heavy', i, m, t, f, 0, stream='development', ref={})) for i in range(2) for m, T in WHEN['heavy'].items() for t in T for f in ('bus cable cut', 'host stops')]
        out[f'{S.ACCEL:g}'] = {f: {m: max(r['extra_mm'] for g, n, r in R if (g, n) == (f, m)) for m in WHEN['heavy']} for f in ('bus cable cut', 'host stops')} | dict(peak_current_a=[min(r['i_peak'] for *_, r in R), max(r['i_peak'] for *_, r in R)])
    S.ACCEL = keep; S.save('accel', dict(label="our simulation, maker's control code executed, arrangement f, two development machines, heavy joint. Worst travel beyond a planned pause, mm", limits=out)); print(json.dumps(out, indent=1))


def show(d):
    print(f"{d['machines']} machines, {d['hours']:.0f} h, x{d['faster']}, {d['pushes']} pushes, top {d['top']} gap {d['top_winding_gap']}")
    for a, x in d['arrangements'].items(): q = lambda k: f"{x[k]['count']:4d} {x[k]['per_500h']:7.2f} ({x[k]['upper_95']:6.2f})"; print(f"  {a:4s} removed {q('torque_removed')} loose {q('of_those_before_the_brake_grips')} pauses {q('pauses')} >10deg {q('moved_over_10deg_with_good_brakes')} fall|dead {q('falls_if_brakes_dead')}  {x['removed_by']} {x['removed_during']} | {x['paused_by']} {x['paused_during']}")


# ---- faults, real drive code
SLIP = math.pi / 7      # half an electrical turn of a 7 pole-pair motor
WRONG = {'arm': (-15., -6., -2.), 'heavy': (-20.,)}
FAULTS = {'motor angle sensor slips': dict(type='enc_jump', value=SLIP), 'motor angle sensor freezes': dict(type='enc_freeze'), 'processor freezes': dict(type='hang'), 'stuck at full voltage': dict(type='hang_full', value=1), 'stuck at full voltage, reversed': dict(type='hang_full', value=-1), 'program runs but adds wrong torque': 'wrong',
          'one current reading dead': dict(type='phase_sensor'), 'drive supply wire cut': dict(type='branch_cut'), 'bus cable cut': 'cable', 'host stops': 'host', "card's own sensor slips": dict(type='own_jump', value=.1), "card's own sensor freezes": dict(type='own_freeze'), 'fault wire breaks': 'wire'}
WHEN = {'arm': {'lift': (.38,), 'lower': (.34, .46), 'hold': (.5,)}, 'heavy': {'lift': (.30, .38), 'lower': (.28, .34, .42), 'hold': (.5,)}}
END = .5


def broken(arr, kind, u, motion, t, fault, joint, **k):
    """The fault comes up to 8 ms after t, at a moment fixed by machine, motion and t, so every arrangement meets it at the same instant."""
    who = 'reve' if arr == 'e' else 'moteus'; t = t + 8e-3 * np.random.default_rng([u['seed'], round(1e4 * t), len(motion)]).random(); f = FAULTS.get(fault); fs = [dict(type='none', t=t)]; h = {}; s = dict(k.pop('sup', {}))
    if fault == 'planned pause': s.update(plant_pause_t=t, arrangement=4, rules=S.bit('limit'), graded=1)
    elif f == 'wire': s.update(wire_breaks_t=t)      # the wire alone, at the first joint. The drive is healthy
    elif f == 'cable': h = dict(comms_cut_t=t, comms_cut_from=joint)
    elif f == 'host': h = dict(pause_t=t, pause_s=9.)
    elif f == 'wrong': fs = [dict(type='wrong_torque', value=WRONG[kind][joint], joint=joint, t=t)]
    elif f: fs = [dict(f, joint=joint, t=t)]
    return S.case(kind, who, arr, u, S.PLANS[kind][motion], t + END, faults=fs, sup=s, host=h, **k), t


def hand(kind, r, t):
    T = r.tr; k = T['t'] >= t
    if kind == 'heavy': q = T['q'][:, 0]; p = T['qplan'][T['t'] >= t - .012, 0]; off = 400 * max(0., p.min() - q[k].min(), q[k].max() - p.max()); return off, 400 * float(np.abs(q[k] - q[k][0]).max())
    P = np.c_[T['xp'], T['yp']][::8]; X = np.c_[T['x'], T['y']][k][::4]; return float(1e3 * np.sqrt(((X[:, None] - P[None])**2).sum(2).min(1)).max()), float(1e3 * np.hypot(*(X - X[0]).T).max())


def path(kind, r, t):
    """Where the hand was after t, mm."""
    T = r.tr; k = T['t'] >= t; q = T['q'][k][:, 0]; return 400 * np.c_[np.cos(q), np.sin(q)] if kind == 'heavy' else 1e3 * np.c_[T['x'], T['y']][k]


def one(arr, kind, i, motion, t, fault, joint, stream='confirmation', ref={}, **k):
    u = S.unit(stream, i, kind); key = (arr == 'e', kind, i, motion, t, stream)
    if key not in ref: c, tt = broken('e' if arr == 'e' else 'd', kind, u, motion, t, 'planned pause', 0); r = S.run(c); assert not r.err, r.err; assert r['trip_t'] is not None; ref[key] = hand(kind, r, tt)[1], path(kind, r, tt)
    c, tt = broken(arr, kind, u, motion, t, fault, joint, **k); r = S.run(c); tag = dict(arrangement=arr, joint_kind=kind, unit=i, motion=motion, t=t, fault=fault, joint=joint)
    if r.err: return dict(tag, error=r.err)
    off, went = hand(kind, r, tt); T = r.tr; ms = lambda x: None if x is None else 1e3 * (x - tt); q = T['q'][T['t'] > T['t'][-1] - .05]; dq = T['q'][T['t'] >= tt][:, joint]
    return dict(tag, notice_ms=ms(r['trip_t']), drive_check_ms=ms(r['dc_t'][joint]), torque_off_ms=ms(r['gates_off_t'][joint]), why=r['trip_why'], off_path_mm=off, moved_mm=went, planned_pause_mm=ref[key][0], apart_mm=float(np.hypot(*(path(kind, r, tt) - ref[key][1]).T).max()), extra_mm=max(0., went - ref[key][0]) if r['trip_t'] is not None else off, joint_travel_deg=math.degrees(np.abs(dq - dq[0]).max()), i_peak=r['i_peak_a'][joint], still=bool(np.ptp(q, axis=0).max() < .004), alarm=r['alarm'], volts=max(r['bus_max_v'], r['drive_v_max']))


def jobs(kind, units, arrs='abcdfe', first=0):
    return [(a, kind, i, mo, t, f, j) for i in range(first, first + units) for mo, ts in WHEN[kind].items() for t in ts for a in arrs for f in FAULTS for j in (range(2) if kind == 'arm' else (0,)) if not (f in ('host stops', 'fault wire breaks') and j)]


def faults(name, kind, units, part, parts, stream='confirmation', arrs='abcdfe', first=0):
    J = jobs(kind, int(units), arrs, int(first))[int(part)::int(parts)]; f = PARTS / f'{name}.{int(part):05d}.jsonl'; PARTS.mkdir(parents=True, exist_ok=True); done = {}
    if f.exists(): done = {tuple(r[k] for k in ('arrangement', 'joint_kind', 'unit', 'motion', 't', 'fault', 'joint')) for r in map(json.loads, f.read_text().splitlines())}
    with f.open('a') as o:
        for j in J:
            if j not in done: o.write(json.dumps(one(*j, stream=stream), default=float) + '\n'); o.flush()


def faulttable(R):
    out = {}
    for a in 'abcdfe':
        for f in FAULTS:
            z = [r for r in R if r['arrangement'] == a and r['fault'] == f and 'error' not in r]
            if not z: continue
            n = [r['notice_ms'] for r in z if r['notice_ms'] is not None]; e = lambda m: max([r['extra_mm'] for r in z if r['motion'] == m], default=None)
            out.setdefault(a, {})[f] = dict(runs=len(z), errors=sum('error' in r for r in R if r['arrangement'] == a and r['fault'] == f), noticed=len(n), notice_median_ms=float(np.median(n)) if n else None, notice_worst_ms=max(n, default=None), hold_mm=e('hold'), lift_mm=e('lift'), lower_mm=e('lower'), apart_lift_mm=max([r['apart_mm'] for r in z if r['motion'] == 'lift' and 'apart_mm' in r], default=None), unnoticed_worst_mm=max([r['extra_mm'] for r in z if r['notice_ms'] is None], default=0.), not_still=sum(not r['still'] for r in z), worst_volts=max(r['volts'] for r in z), why=sorted({r['why'] for r in z if r['why']}))
    return out


def joinfaults(name):
    R = rows(name); d = faulttable(R); S.save(name, dict(label='our simulation; maker control code executed in rows a to d and f, project code in row e', machines=len({(r['joint_kind'], r['unit']) for r in R}), errors=[r['error'] for r in R if 'error' in r][:5], table=d, runs=[{k: round(v, 3) if isinstance(v, float) else v for k, v in r.items()} for r in R]))
    for f in FAULTS:
        print(f)
        for a in d:
            if f in d[a]: x = d[a][f]; g = lambda v: '   - ' if v is None else f'{v:5.1f}'; print(f"   {a} {x['noticed']:3d}/{x['runs']:3d} notice {g(x['notice_median_ms'])}/{g(x['notice_worst_ms'])} hold {g(x['hold_mm'])} lift {g(x['lift_mm'])} lower {g(x['lower_mm'])} unnoticed {x['unnoticed_worst_mm']:5.1f} moving {x['not_still']} V {x['worst_volts']:.0f} err {x['errors']} {x['why']}")


if __name__ == '__main__': globals()[sys.argv[1]](*sys.argv[2:])
