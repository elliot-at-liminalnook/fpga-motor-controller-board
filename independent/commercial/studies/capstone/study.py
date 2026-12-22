"""All stages of the integrated-arm study. SPDX-License-Identifier: MIT
From the repository root:
    independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.capstone.study all
    ... study STAGE[:drive or stack] ...    tune press window select | normal fault pause nuisance cells variant stopline guard | after the review: cross sweep split pause20 wrong lash late settle
Short version, one thread, about a minute a line, on SELECTION units, so the confirmation units stay unseen:
    independent/commercial/bin/light python3 -B -m independent.commercial.studies.capstone.study pilot STAGE[:drive or stack]
Development units set gains, windows and thresholds; selection units check them; confirmation units are reported once.
Each stage writes results/STAGE.json. OUR SIMULATION; the maker's control code runs inside the moteus rows."""
import json, math, sys, time
import numpy as np
from independent.commercial.studies.capstone import sim as S, tasks as T
RES = S.HERE / 'results'; PILOT = False; ONLY = ''
def UNITS(stream, n):
    if PILOT and stream == 'confirmation': stream = 'selection'
    return [(f'{stream[:4]}{i}', S.unit(stream, i)) for i in n]
# name: (drive, options). The supervisor, its encoders, the clamp and the brakes are the same parts in every supervised row.
STACK = {'ideal drive': ('ideal', {}), 'bought, as shipped, alone': ('moteus', dict(sup=False, setup=False, clamp=False)), 'bought, set up, alone': ('moteus', dict(sup=False)),
         'bought + supervisor': ('moteus', {}), 'Revision E + gate stop': ('reve', {})}


def save(name, d):
    RES.mkdir(exist_ok=True); p = RES / f'{name}.json'
    if ONLY and p.exists(): old = json.loads(p.read_text()); new = {r.get('stack', r.get('drive')) for r in d['rows']}; d = dict(d, rows=[r for r in old['rows'] if r.get('stack', r.get('drive')) not in new] + d['rows'])
    (RES / f'{name}.json').write_text(json.dumps(dict(label='our simulation; vendor control code executed in moteus rows, project code in Revision E rows', **d), indent=0, default=float).replace('\n', '\n') + '\n'); print(name, 'saved', time.strftime('%H:%M:%S', time.gmtime()), flush=True)


def batch(jobs, score, trace=True):
    """jobs: list of (tag dict, case). Returns tag + score rows."""
    r = S.many([c for _, c in jobs], lambda c, r: score(r), trace); return [dict(**a, **b) for (a, _), b in zip(jobs, r)]


def tune():
    U = UNITS('development', range(2)); G = [(k, d) for k in (.6, 1.2, 1.8) for d in (.6, 1.2, 1.8)]; out = {}; best = {}
    for who in ('ideal', 'moteus', 'reve'):
        rows = batch([(dict(gain=g, unit=n), T.reach(u, who, dry=True, scale=g)) for g in G for n, u in U], T.motion); table = []
        for g in G:
            z = [a for a in rows if a['gain'] == g]; bad = sum('error' in a or bool(a['drive_fault']) for a in z); m = lambda k: float(np.mean([a.get(k, 1e3) for a in z])); table.append(dict(gain=g, faults=bad, err_rms_mm=m('err_rms_mm'), rest_mm=m('rest_mm'), shake_mm_s=m('shake_mm_s'), cost=m('err_rms_mm') + .1 * m('shake_mm_s') + 1e3 * bad))
        table.sort(key=lambda a: a['cost']); out[who] = table; best[who] = table[0]['gain']
    save('tune', dict(chosen=best, table=out)); S.settings()


def press():
    U = UNITS('development', range(3)); G = [(k, c) for k in (8., 20., 40.) for c in (0., 1.)]; out = {}; best = {}
    for who in ('ideal', 'moteus', 'reve'):
        jobs = []
        for ki, c in G:
            S.PRESS[who] = dict(ki=ki, comp=c); jobs += [(dict(ki=ki, comp=c, unit=n), T.press(u, who, dry=True, cells=True)) for n, u in (U if who != 'reve' else U[:1])]
        rows = batch(jobs, T.pressing); cost = lambda g: float(np.mean([a.get('worst_n', 99) + a.get('ripple_n', 99) + 50 * a.get('lost', 1) for a in rows if (a['ki'], a['comp']) == g])); g = min(G, key=cost)
        best[who] = dict(ki=g[0], comp=g[1]); S.PRESS[who] = best[who]; out[who] = [dict(ki=h[0], comp=h[1], cost=cost(h)) for h in G]
    save('press', dict(chosen=best, table=out))


MOTIONS = {'reach': T.reach, 'carry': T.carry, 'hard': T.hard, 'press': T.press}
def signals(r): return dict(error=r.err) if r.err else {k: r[k] for k in ('window_pos_rad', 'window_vel_rad_s', 'window_over_rad_s', 'host_err_rad', 'host_residual_nm', 'trip_why', 'trip_joint', 'drive_fault', 'i_peak_a', 'bus_max_v', 'arm_energy_residual_j', 'joint_energy_residual_j', 'energy_scale_j')}
MARGIN = 3.          # 1.6 was tried first: on 2 development units it gave windows that stopped 1 of 3 healthy selection units. See results/pilot_first.json
def window():
    """Supervisor windows and contact thresholds: MARGIN times the largest value seen on healthy development units, any host rate. Contact thresholds: twice, because a false alarm there costs a gentle retreat, not a stop."""
    jobs = [(dict(unit=n, motion=m, hz=hz), f(u, 'moteus', dry=True, hz=hz)) for n, u in UNITS('development', range(2 if PILOT else 6)) for m, f in MOTIONS.items() for hz in ((250, 500) if m == 'hard' and not PILOT else (500,))]
    rows = batch(jobs, signals, False); top = lambda k: (MARGIN * np.max([r[k] for r in rows], axis=0)).round(4).tolist(); w = dict(pos_rad=top('window_pos_rad'), vel_rad_s=top('window_vel_rad_s'), over_rad_s=top('window_over_rad_s')); free = [r for r in rows if r['motion'] != 'press']
    c = dict(pos_rad=(2 * np.max([r['host_err_rad'] for r in free], axis=0)).round(4).tolist(), cell_nm=(2 * np.max([r['host_residual_nm'] for r in free], axis=0)).round(3).tolist()); save('window', dict(window=w, contact=c, rows=rows)); PILOT or S.settings()


def select():
    """Do the development settings hold on unseen units? Changes nothing by itself."""
    rows = batch([(dict(unit=n, motion=m, drive=who), f(u, who)) for n, u in UNITS('selection', range(4)) for who in ('ideal', 'moteus') for m, f in MOTIONS.items()], signals, False); save('select', dict(rows=rows, trips=sum(bool(r.get('trip_why')) for r in rows)))


def normal(n=8, slow=4):
    rows = []; U = UNITS('confirmation', range(n))
    for who in ('ideal', 'moteus', 'reve'):
        if ONLY and who != ONLY: continue
        V = U if who != 'reve' else U[:slow]; z = lambda **k: [(dict(drive=who, unit=a, **k), u) for a, u in V]
        few = PILOT and who == 'reve'                                       # the Revision E model needs six times the computing time
        rows += batch([(dict(task='reach', **t), T.reach(u, who)) for t, u in z()], T.motion); rows += batch([(dict(task='carry', **t), T.carry(u, who)) for t, u in z()], lambda r: T.motion(r, T.CARRY_STOPS))
        for kit, k in (('plain', dict(calibrated=False)), ('friction model', {}), ('load cells', dict(cells=True)))[few:]: rows += batch([(dict(task='press', kit=kit, **t), T.press(u, who, **k)) for t, u in z()], T.pressing)
        for kit, k in (('nothing', {}), ('drive position', dict(notice=True)), ('load cells', dict(notice=True, cells=True)))[:1 if few else 3]: rows += batch([(dict(task='collide', kit=kit, **t), T.collide(u, who, **k)) for t, u in z()], T.collision)
        print(who, len(rows), flush=True)
    save('normal', dict(units=dict(ideal=n, moteus=n, reve=slow), rows=rows))


def fault(n=3, slow=2):
    rows = []; ang = [i * math.tau / 6 for i in range(6)]; full = [0., math.pi]
    for name, (who, k) in STACK.items():
        if who == 'ideal' or (ONLY and name != ONLY): continue
        jobs = []; few = PILOT and name != 'bought + supervisor'
        for a, u in UNITS('confirmation', range(n if who != 'reve' else slow)):
            for mv in (True,) if few else (True, False):
                for j in range(3):
                    t = dict(stack=name, unit=a, moving=mv, joint=j)
                    jobs += [(dict(fault='processor frozen', ang=x, **t), T.faulted(u, who, 'hang', joint=j, moving=mv, ang=x, **k)) for x in (ang[:1] if few else ang if mv else [None])]
                    jobs += [(dict(fault='frozen at full voltage', ang=x, sign=s, **t), T.faulted(u, who, 'hang_full', joint=j, moving=mv, ang=x, value=s, **k)) for s in ((1,) if few and who == 'reve' else (1, -1)) for x in (full[:1] if few else full if mv else [None])]
                    jobs += [(dict(fault='motor encoder frozen', **t), T.faulted(u, who, 'enc_freeze', joint=j, moving=mv, **k)), (dict(fault='motor encoder slipped', **t), T.faulted(u, who, 'enc_jump', joint=j, moving=mv, value=math.pi / 7, **k)), (dict(fault='supply branch cut', **t), T.faulted(u, who, 'branch_cut', joint=j, moving=mv, **k))]
            jobs += [(dict(fault='communication cable cut', stack=name, unit=a, moving=True, joint=j), T.cable(u, who, j, **k)) for j in ((0,) if few and who == 'reve' else (0, 1, 2))]
        rows += batch(jobs, T.after_fault); print(name, len(rows), flush=True)
    save('fault', dict(units=dict(moteus=n, reve=slow), rows=rows))


def pause(n=3, slow=1):
    rows = []
    for name, (who, k) in STACK.items():
        if name == 'bought, set up, alone' or (ONLY and name != ONLY): continue
        jobs = [(dict(stack=name, unit=a, gap_ms=1e3 * g, restart='jump' if q else 'gentle'), T.paused(u, who, g, q, **k)) for a, u in UNITS('confirmation', range(n if who != 'reve' else slow)) for g in (.01, .02, .05, .1, .2) for q in (False, True)]
        rows += batch(jobs, lambda r: T.after_fault(r)); print(name, flush=True)
    save('pause', dict(rows=rows))


def nuisance(n=24):
    """Healthy arms, unseen units, hard motions. Any trip is a false one."""
    jobs = [(dict(unit=a, motion=m, hz=hz, link=l), f(u, 'moteus', hz=hz, adapter=l)) for a, u in UNITS('confirmation', range(n)) for m, f in MOTIONS.items() for hz, l in (((250, 'mjcanfd'), (500, 'mjcanfd'), (1000, 'pcie')) if m == 'hard' else ((500, 'mjcanfd'),))]
    rows = batch(jobs, signals, False); w = S.WINDOW; good = [r for r in rows if 'error' not in r]
    save('nuisance', dict(units=n, runs=len(rows), errors=len(rows) - len(good), supervisor_trips=[{k: r[k] for k in ('unit', 'motion', 'hz', 'trip_why', 'trip_joint')} for r in good if r['trip_why']], drive_faults=sum(bool(r['drive_fault']) for r in good),
         false_contacts={k: sum(any(np.array(r[s]) > S.CONTACT[k]) for r in good if r['motion'] != 'press') for k, s in (('pos_rad', 'host_err_rad'), ('cell_nm', 'host_residual_nm'))}, free_runs=sum(r['motion'] != 'press' for r in good),
         closest={k: float(max(max(np.array(r[f'window_{k}']) / w[k]) for r in good)) for k in ('pos_rad', 'vel_rad_s', 'over_rad_s')}, energy_residual_worst=float(max((abs(r['arm_energy_residual_j']) + abs(r['joint_energy_residual_j'])) / r['energy_scale_j'] for r in good)), rows=rows))


def cells(n=8, slow=4):
    """Pressing again after the load-cell law was corrected, on units nobody has looked at (8 and up). The first version slid along the wall and was stopped by the supervisor."""
    rows = []
    for who in ('ideal', 'moteus', 'reve'):
        V = UNITS('confirmation', range(8, 8 + (n if who != 'reve' else slow))); rows += batch([(dict(task='press', kit=kit, drive=who, unit=a), T.press(u, who, **k)) for kit, k in (('plain', dict(calibrated=False)), ('friction model', {}), ('load cells', dict(cells=True))) for a, u in V], T.pressing); print(who, flush=True)
    save('cells', dict(units=dict(ideal=n, moteus=n, reve=slow), rows=rows))


def stopline(n=2):
    """Which part of the stop does the work: how soon the transistors open, or how soon the brakes hold? Bought drives, moving arm."""
    V = {'2 us, brakes at 20 ms': (2e-6, .02), '20 us, brakes at 20 ms': (20e-6, .02), '1 ms, brakes at 20 ms': (1e-3, .02), '5 ms, brakes at 20 ms': (5e-3, .02), '20 us, brakes at 50 ms': (20e-6, .05), '20 us, no brakes': (20e-6, 99.)}
    rows = batch([(dict(stop=k, unit=a, fault=f + ' ' + S.JOINTS[j]['name'], moving=True), T.faulted(u, 'moteus', f, joint=j, value=v, ang=0., sup_more=dict(gate_s=g, brake_s=b, all_off_s=min(b, .05) + .005))) for k, (g, b) in V.items() for a, u in UNITS('confirmation', range(n)) for f, j, v in (('hang', 1, 0), ('hang_full', 1, 1), ('hang_full', 2, 1))], T.after_fault); save('stopline', dict(rows=rows))


def guard(n=2):
    """The bought drive with the firmware patch of docs/independent-commercial/topics/WATCHDOG.md, which opens the transistors 0.2 ms after the program
    freezes. Only that delay is modelled here; the patch itself was run in studies/watchdog. Same units, joints and angles as the Revision E rows."""
    jobs = [(dict(stack='bought + supervisor + firmware guard', unit=a, moving=True, joint=j, sign=s, ang=x, fault='frozen at full voltage'), T.faulted(u, 'moteus', 'hang_full', joint=j, ang=x, value=s)) for a, u in UNITS('confirmation', range(n)) for j in range(3) for s in (1, -1) for x in (0., math.pi)]
    for _, c in jobs:
        for j in c['joints']: j['watch_s'] = 200e-6
    save('guard', dict(rows=batch(jobs, T.after_fault)))


def variant(n=4):
    """What moves the answer: gear friction and play, gear stiffness, host rate, transistor charge."""
    V = {'as studied': {}, 'no friction or play': dict(gear=dict(fric_fixed_nm=0, fric_load=0, backlash_rad=0), calibrated=False), 'all gears 1,614 N.m/rad': dict(gear=dict(k_nm_rad=1614.)), 'host 250 Hz': dict(hz=250), 'host 1000 Hz, PCIe card': dict(hz=1000, adapter='pcie'), 'transistor charge included': dict(node=True)}
    rows = []
    for name, k in V.items():
        U = UNITS('confirmation', range(n)); rows += batch([(dict(variant=name, drive=w, unit=a), T.reach(u, w, **k)) for w in ('ideal', 'moteus') for a, u in U if not (w == 'ideal' and 'node' in k)], T.motion)
        rows += batch([(dict(variant=name, drive=w, unit=a, task='press'), T.press(u, w, cells=True, **k)) for w in ('ideal', 'moteus') for a, u in U if not (w == 'ideal' and 'node' in k)], T.pressing)
    save('variant', dict(rows=rows))


# ---- added after the independent review -------------------------------------------------------------------------
FRESH = range(24, 26)                                                       # confirmation arms no earlier stage used
def cross_limit(): return json.loads((S.HERE / 'results' / 'cross.json').read_text())['cross_rad']


def cross(n=12):
    """An extra supervisor check: each drive's reported motor angle against the output encoder. Limit: MARGIN times the largest healthy difference on the six development arms. Then healthy unseen arms with the limit on."""
    top = batch([(dict(unit=a, motion=m), f(u, 'moteus', dry=True)) for a, u in UNITS('development', range(6)) for m, f in MOTIONS.items()], lambda r: dict(window_cross_rad=r['window_cross_rad']), False)
    lim = (MARGIN * np.max([r['window_cross_rad'] for r in top], axis=0)).round(4).tolist()
    rows = batch([(dict(unit=a, motion=m), f(u, 'moteus', sup_more=dict(cross_rad=lim))) for a, u in UNITS('confirmation', range(24, 24 + n)) for m, f in MOTIONS.items()], lambda r: dict(error=r.err) if r.err else {k: r[k] for k in ('window_cross_rad', 'trip_why', 'trip_joint', 'drive_fault')}, False)
    save('cross', dict(cross_rad=lim, units=n, runs=len(rows), errors=sum('error' in r for r in rows), trips=sum(bool(r.get('trip_why')) for r in rows), closest=float(max(max(np.array(r['window_cross_rad']) / lim) for r in rows if 'error' not in r)), development=top, rows=rows))


def sweep():
    """The same faults at 26 moments of four motions instead of one, same arms and moments for both drives. Moments chosen before any run of this stage."""
    BAD = [('motor encoder frozen', 'enc_freeze', 0., 1), ('frozen at full voltage', 'hang_full', 1., 1), ('frozen at full voltage', 'hang_full', -1., 1), ('processor frozen', 'hang', 0., 2), ('motor encoder slipped', 'enc_jump', math.pi / 7, 2), ('supply branch cut', 'branch_cut', 0., 2)]
    SETS = {'bought + supervisor': ('moteus', {}, 0, lambda f: True), 'Revision E + gate stop': ('reve', {}, 0, lambda f: True),
            'bought + supervisor + angle check': ('moteus', dict(sup_more=dict(cross_rad=cross_limit())), 0, lambda f: f.startswith('enc')), 'Revision E + gate stop + angle check': ('reve', dict(sup_more=dict(cross_rad=cross_limit())), 0, lambda f: f.startswith('enc')),
            'bought + firmware guard 0.2 ms': ('moteus', {}, 200e-6, lambda f: f == 'hang_full'), 'bought + firmware guard 1.06 ms': ('moteus', {}, 1.06e-3, lambda f: f == 'hang_full')}
    rows = []
    for name, (who, k, watch, keep) in SETS.items():
        if ONLY and name != ONLY: continue
        jobs = [(dict(stack=name, fault=label, unit=a, joint=j, sign=v, motion=m, at_s=t), T.broken_at(u, who, mv, t, f, j, v, **k)) for a, u in UNITS('confirmation', FRESH) for label, f, v, skip in BAD if keep(f) for m, mv, ts in T.TIMES for t in ts[::skip] for j in range(3)]
        if watch:
            for _, c in jobs:
                for j in c['joints']: j['watch_s'] = watch
        rows += batch(jobs, T.after_fault); print(name, len(jobs), time.strftime('%H:%M:%S', time.gmtime()), flush=True); save('sweep', dict(units=len(FRESH), rows=rows))


def settle():
    """Runs that ended while the arm was still moving, run again for a second longer. Same case up to that point, so only the ending can change."""
    d = json.loads((RES / 'sweep.json').read_text()); name = {'motor encoder frozen': 'enc_freeze', 'frozen at full voltage': 'hang_full', 'processor frozen': 'hang', 'motor encoder slipped': 'enc_jump', 'supply branch cut': 'branch_cut'}; mv = {m: x for m, x, _ in T.TIMES}; n = 0
    for i, r in enumerate(d['rows']):
        if r.get('stopped', True) or r.get('longer'): continue
        c = T.broken_at(S.unit('confirmation', int(r['unit'][4:])), 'reve' if r['stack'].startswith('Rev') else 'moteus', mv[r['motion']], r['at_s'], name[r['fault']], r['joint'], r['sign'], **(dict(sup_more=dict(cross_rad=cross_limit())) if 'angle check' in r['stack'] else {})); c['duration_s'] += 1.
        for j in c['joints']: j['watch_s'] = 200e-6 if 'guard 0.2' in r['stack'] else 1.06e-3 if 'guard 1.06' in r['stack'] else j.get('watch_s', 0)
        a = T.after_fault(S.run(c)); assert a['detect_ms'] == r['detect_ms'] or r['detect_ms'] is None; d['rows'][i] = dict({k: r[k] for k in ('stack', 'fault', 'unit', 'joint', 'sign', 'motion', 'at_s')}, longer=1, **a); n += 1
    print(n, 'runs lengthened'); (RES / 'sweep.json').write_text(json.dumps(d, indent=0) + '\n')


def late():
    """A shoulder sensor that freezes near the end of the plain reach, every 10 ms. Two arms the reviewer used and the two sweep arms. Runs until 1.9 s."""
    rows = []
    for name, who, k in (('bought + supervisor', 'moteus', {}), ('Revision E + gate stop', 'reve', {}), ('bought + supervisor + angle check', 'moteus', dict(sup_more=dict(cross_rad=cross_limit())))):
        jobs = [(dict(stack=name, fault='motor encoder frozen', unit=a, joint=0, at_s=t), T.broken_at(u, who, T.OUT, t, 'enc_freeze', 0, **k)) for a, u in UNITS('confirmation', (0, 1, *FRESH)) for t in (.50, .51, .52, .53, .54, .55, .56, .58, .60)]
        for _, c in jobs: c['duration_s'] = 1.9
        rows += batch(jobs, T.after_fault)
    save('late', dict(rows=rows))


def split(n=4):
    """Hand error in two parts: a constant error per joint, and what is left while moving. 'learned' takes out the constant error measured on the plain reach from two other motions."""
    rows = []
    for who in ('ideal', 'moteus', 'reve'):
        U = UNITS('confirmation', range(n)); R = S.many([T.reach(u, who) for _, u in U], lambda c, r: (T.offset(r), T.split(r))); known = {a: o for (a, _), (o, _) in zip(U, R)}
        rows += [dict(drive=who, unit=a, task='reach', joint_offset_rad=o.tolist(), **s) for (a, _), (o, s) in zip(U, R)]
        for task, f in (('carry', T.carry), ('hard', T.hard)):
            jobs = [f(u, who) for _, u in U]; off = {id(c): known[a] for c, (a, _) in zip(jobs, U)}
            rows += [dict(drive=who, unit=a, task=task, **s) for (a, _), s in zip(U, S.many(jobs, lambda c, r: T.split(r, off[id(c)])))]
        print(who, flush=True)
    save('split', dict(units=n, rows=rows))


def lash(n=4):
    """Why the hard motion keeps an error that taking out a constant cannot remove: the same motion with the gear play removed."""
    save('lash', dict(units=n, rows=batch([(dict(play=q, unit=a), T.hard(u, 'moteus', **k)) for q, k in (('as studied', {}), ('none', dict(gear=dict(backlash_rad=0)))) for a, u in UNITS('confirmation', range(n))], T.split)))


def pause20(n=3):
    """A 20 ms host pause with the drive's own time-out at 20 ms, as studied, and at 25 ms. Revision E on the same three arms."""
    rows = []
    for name, who, out in (('bought, 20 ms time-out', 'moteus', .02), ('bought, 25 ms time-out', 'moteus', .025), ('Revision E, 20 ms time-out', 'reve', .02)):
        jobs = [(dict(stack=name, unit=a), T.paused(u, who, .02)) for a, u in UNITS('confirmation', range(n))]
        for _, c in jobs:
            for j in c['joints']: j['timeout_s'] = out
        rows += batch(jobs, T.after_fault)
    save('pause20', dict(rows=rows))


def wrong(n=3):
    """The host sends a smooth motion to the wrong place. The supervisor compares the arm with what the host sent, so it has nothing to object to."""
    save('wrong', dict(rows=batch([(dict(unit=a), T.reach(u, 'moteus', sup_more=dict(cross_rad=cross_limit()))) for a, u in UNITS('confirmation', range(n))], lambda r: dict(trip=r['trip_why'], from_intended_mm=float(1e3 * np.hypot(r.tr['x'][-1] - T.B[0], r.tr['y'][-1] - T.B[1]))))))


STAGES = dict(tune=tune, press=press, window=window, select=select, normal=normal, fault=fault, pause=pause, nuisance=nuisance, cells=cells, variant=variant, stopline=stopline, guard=guard, cross=cross, sweep=sweep, split=split, pause20=pause20, wrong=wrong, lash=lash, late=late, settle=settle)
if __name__ == '__main__':
    S.build(); S.settings(); A = sys.argv[1:]
    if A[0] == 'pilot':                                                     # fixed gains 1.2/1.2 for every drive, found by hand on development unit 0
        PILOT = True; RES = RES / 'pilot'; RES.mkdir(parents=True, exist_ok=True); S.SCALE.update({k: (1.2, 1.2) for k in S.SCALE}); w = RES / 'window.json'; stage, _, ONLY = A[1].partition(':')
        if w.exists(): d = json.loads(w.read_text()); S.WINDOW.update(d['window']); S.CONTACT.update(d['contact'])
        SMALL = dict(normal=dict(n=2, slow=1), fault=dict(n=1, slow=1), pause=dict(n=1, slow=1), nuisance=dict(n=3), variant=dict(n=1)); t = time.time(); STAGES[stage](**SMALL.get(stage, {})); print(stage, ONLY, round(time.time() - t), 's'); sys.exit()
    for a in (STAGES if sys.argv[1:] == ['all'] else sys.argv[1:]):          # 'all' carries on where an interrupted run stopped: delete results/ for a fresh start
        if sys.argv[1:] == ['all'] and (RES / f'{a}.json').exists(): print(a, 'already done'); continue
        t = time.time(); n, _, ONLY = a.partition(':'); STAGES[n](); print(a, round(time.time() - t), 's', flush=True)
