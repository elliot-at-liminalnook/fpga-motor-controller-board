"""Every run behind WATCHER.md. SPDX-License-Identifier: MIT

    bin/light python3 -B -m independent.commercial.studies.watcher.study PART        from the repository root; run.sh lists the parts

OUR SIMULATION. `life` parts are the reduced model (life.cpp); the rest run the maker's or the project's control code (sim.py).
Streams: limits were chosen on development units, looked at on selection units, and reported once on confirmation units.
Corrected 2026-12-22 after review: life.cpp now follows each stop to its end and counts it once. Results of the first count are kept as results/old_count_*.json.
"""
import hashlib, json, math, os, subprocess as sp, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from scipy.stats import chi2, beta
from independent.commercial.studies.watcher import sim as S
WHY = 'ok,off command,too fast,overspeed,angles disagree,drive silent,drive fault,supply voltage,supply current,own sensor,joint limit,host silent'.split(',')
STREAM = dict(development=11, selection=12, confirmation=13, sweep=14)
TIMES = {250: dict(snap_ms=1.12, back_ms=1.54), 500: dict(snap_ms=.83, back_ms=1.18), 1000: dict(snap_ms=.60, back_ms=.92)}      # medians of sim.link, checked in test_watcher
# Chosen on development units (part `dev`): `track`, `fast` and `cross` sit above the bulk of healthy readings, `amps` at twice the largest.
CHOSEN = {'arm': dict(track=[.08, .10, .12], fast=[1.2, 2., 2.5], over=[9., 11., 11.], cross=[.017, .018, .021], amps=30., silent_n={'250': 3, '500': 4, '1000': 6}),
          'heavy': dict(track=[.10], fast=[1.5], over=[10.], cross=[.020], amps=22., silent_n={'250': 3, '500': 4, '1000': 6})}


FIX = dict(calm=.04, settle=.1)      # looked at on selection units: `too fast` cannot strengthen a pause for 40 ms, and joints get 100 ms to come to rest


def rate(k, hours):
    """Events per 500 h and the one-sided 95 % lower and upper limits (together a 90 % interval) for events that come at random (exact Poisson)."""
    return dict(count=int(k), hours=float(hours), per_500h=500 * k / hours, lower_95=500 * chi2.ppf(.05, 2 * k) / 2 / hours if k else 0., upper_95=500 * chi2.ppf(.95, 2 * (k + 1)) / 2 / hours)


def share(k, n): return float(beta.ppf(.95, k + 1, n - k)) if k < n else 1.


EVENTS = dict(block_h=1, pause_h=4, bump_h=20, spike_h=1, bad_h=1, glitch_h=1)      # life.cpp's defaults, per hour


def life(kind, stream, unit0, units, hours, hz=250, limits=True, faster=1, **k):
    """faster: every random event that many times as often, and the hours counted that many times. Events last under a second and stay minutes or
    many seconds apart, so they rarely meet; test_watcher checks that the counted rate does not change."""
    L = CHOSEN[kind]; a = dict(arm=int(kind == 'arm'), stream=STREAM[stream], unit0=unit0, units=units, hours=hours, hz=hz, **TIMES[hz])
    if limits: a.update({x: ','.join(map(str, L[x])) for x in ('track', 'fast', 'over', 'cross')}, amps=L['amps'], silent_n=L['silent_n'][str(hz)])
    else: a['silent_n'] = 99
    if faster != 1: k = {**{x: y * faster for x, y in {**EVENTS, **{q: k[q] for q in EVENTS if q in k}}.items()}, 'loss': k.get('loss', 1e-4) * faster, **{q: y for q, y in k.items() if q not in EVENTS and q != 'loss'}}
    a.update({x: ','.join(map(str, y)) if isinstance(y, (list, tuple)) else y for x, y in k.items()})
    p = sp.run([str(S.compile_('life')), *(f'{x}={y}' for x, y in a.items())], capture_output=True, text=True)
    if p.returncode: raise RuntimeError(p.stderr)
    return [dict(r, hours=r['hours'] * faster, simulated=r['hours']) for r in map(json.loads, p.stdout.splitlines())]


def spread(jobs):
    w = int(os.environ.get('OMP_NUM_THREADS', 1)); S.compile_('life')
    with ThreadPoolExecutor(w) as ex: return list(ex.map(lambda j: life(*j[0], **j[1]), jobs))


def total(rows):
    """Adds units up. drops: a reset was sent, so the joint lost its motor. holds: brakes closed, motor kept holding."""
    H = sum(r['hours'] for r in rows); d = np.sum([r['stops'] for r in rows], 0); h = np.sum([r['holds'] for r in rows], 0); bad = sum(sum(r['stops']) > 0 for r in rows)
    L = [dict(unit=r['unit'], at_s=x[0], rule=WHY[x[1]], began=('', 'pause', 'brake first', 'at once')[x[2]], cause='still moving after the brakes' if x[3] < 0 else WHY[x[3]] if x[3] else WHY[x[1]], reset_ms=x[4], joint=x[5], since_push_s=x[6]) for r in rows for x in r['drops']]
    return dict(drops_list=L, drops_near_a_push=sum(x['since_push_s'] < .5 for x in L), drops_that_began_as_a_pause=sum(x['began'] == 'pause' for x in L), planted=np.sum([r['planted'] for r in rows], 0).tolist(), stopped_share=sum(r['stopped_s'] for r in rows) / 3600 / H, units=len(rows), hours=H, simulated_hours=sum(r['simulated'] for r in rows), moves=sum(r['moves'] for r in rows), drops=rate(d.sum(), H), holds=rate(h.sum(), H), drops_by={WHY[i]: int(x) for i, x in enumerate(d) if x}, holds_by={WHY[i]: int(x) for i, x in enumerate(h) if x},
                units_with_a_drop=bad, units_with_a_drop_upper_95=share(bad, len(rows)), top={k: np.max([r['top'][i] for r in rows], 0).tolist() for i, k in enumerate(('track', 'fast', 'over', 'cross'))}, amps=max(r['amps'] for r in rows), volts=max(r['volts'] for r in rows), missed=max(r['missed'] for r in rows),
                drive_limit_passed={k: rate(sum(r['self'][i] for r in rows), H) for i, k in enumerate(('1x', '1.5x', '2x', '3x'))}, during={WHY[i]: x for i, x in enumerate(np.sum([r['during'] for r in rows], 0).tolist()) if any(x)})


def above(rows, rule, joint, x):
    """10-second stretches whose largest reading passed x, from the logged histogram (edges 12 % apart; rounded towards more events)."""
    e = [1e-3 * 10**(i / 20) for i in range(80)]; i = max(0, np.searchsorted(e, x, 'right') - 1); return int(sum(np.array(r['hist']).reshape(4, 3, 80)[('track', 'fast', 'over', 'cross').index(rule), joint, i:].sum() for r in rows))


def dev():
    out = {}
    for kind, n in (('heavy', 64), ('arm', 32)):
        rows = sum(spread([((kind, 'development', i, 4, 1.), dict(hz=hz, limits=False)) for hz in (250, 500) for i in range(0, n, 4)]), []); t = total(rows)
        t['ladder_events_per_h'] = {f'{r} joint {j}': {f'{x:.3g}': above(rows, r, j, x) / t['hours'] for x in (np.array([.5, .7, 1., 1.4, 2.]) * CHOSEN[kind][r][j])} for r in ('track', 'fast', 'over', 'cross') for j in range(len(CHOSEN[kind]['track']))}; out[kind] = t; print(kind, json.dumps(t)[:900], flush=True)
    S.save('dev', out); S.save('limits', dict(chosen=CHOSEN, note='our choice from results/dev.json'))


PART = tuple(map(int, os.environ.get('PART', '0/1').split('/'))); PARTS = S.WORK / f"parts-{hashlib.sha256(b''.join((S.HERE / f).read_bytes() for f in ('watcher.c', 'watcher.h', 'arm.cpp', 'life.cpp', 'joint.hpp', 'sim.py'))).hexdigest()[:12]}"      # slices made by an older program are never mixed in


def have(name):
    """True when this slice was already finished by the same program, so an interrupted run carries on where it stopped."""
    return (PARTS / f'{name}.{PART[0]}.{PART[1]}.json').exists()


def keep(name, rows, **more):
    """PART=i/n runs one slice of a study, so that it fits in a short job. The last slice to finish joins them."""
    PARTS.mkdir(parents=True, exist_ok=True); i, n = PART; t = PARTS / f'{name}.{i}.{n}.tmp'; t.write_text(json.dumps(rows, default=float)); os.replace(t, PARTS / f'{name}.{i}.{n}.json'); f = [PARTS / f'{name}.{k}.{n}.json' for k in range(n)]
    if not all(x.exists() for x in f): return None
    rows = sum((json.loads(x.read_text()) for x in f), []); [x.unlink(missing_ok=True) for x in f]; return rows


def hours(stream, kind, hz, units, each, faster=1, first=0, way='published'):
    """units machines, `each` simulated hours apiece, from machine number `first`. Results of a sped-up count carry its factor in their name."""
    hz, units, each, faster, first = int(hz), int(units), float(each), float(faster), int(first); name = f'hours_{stream}_{kind}_{hz}' + (f'_times{faster:g}' if faster != 1 else '') + (f'_{way}' if way != 'published' else ''); more = dict(published={}, fixed=FIX, first_count=dict(count=0))[way]
    if PART[1] > 1 and have(name): return
    rows = keep(name, sum(spread([((kind, stream, i, 1, each), dict(hz=hz, hist=0, faster=faster, **more)) for i in range(first, first + units)[PART[0]::PART[1]]]), []))
    if rows: t = total(rows); S.save(name, dict(t, faster=faster, first=first)); print(stream, kind, hz, json.dumps(t), flush=True)


SWEEP = {'as assumed': {}, 'no pushes': dict(bump_h=0), 'pushes 5 times as often': dict(bump_h=100), 'pushes twice as hard': dict(bump_n=20, bump_max=120), 'no messages lost': dict(loss=0, block_h=0), '1 in 100 messages lost': dict(loss=.01), 'bus blocked 20 times an hour': dict(block_h=20), 'bus blocks 5 times as long': dict(block_ms=20),
         'host pauses 20 times an hour': dict(pause_h=20), 'host pauses 5 times as long': dict(pause_ms=50), 'wrong load told half the time': dict(wrong_load=.5), '1.5 times the load': dict(load_max=1.5), 'friction 3 times when cold': dict(cold=3.), 'false angle readings 60 an hour': dict(spike_h=60, bad_h=60), 'angle noise 10 times': dict(noise=1e-3)}


def sweep(kind, n=100):
    n = int(n); jobs = [((kind, 'sweep', 3000 + i, 1, 1.), dict(hist=0, **k), name) for name, k in SWEEP.items() for i in range(n)][PART[0]::PART[1]]; R = keep(f'sweep_{kind}', [dict(z[0], case=j[2]) for z, j in zip(spread([j[:2] for j in jobs]), jobs)])
    if not R: return
    S.save(f'sweep_{kind}', dict(rows={name: total([r for r in R if r['case'] == name]) for name in SWEEP})); print({k: (v['drops']['per_500h'], v['holds']['per_500h'], v['drops_by']) for k, v in S.load(f'sweep_{kind}')['rows'].items()})


# ---- does a pause stay a pause? The same random moves as life.cpp, but with the maker's code
def random_move(g, kind):
    """One move drawn the way life.cpp draws them: targets, speed, and time stretched until the planned torque fits."""
    Z = S.KINDS[kind]; L = Z['links']; J = Z['joints']; l = L['l']
    def target():
        if kind == 'heavy': return np.array([g.uniform(-.7, .7)])
        r, a, ph = g.uniform(.28, .62), g.uniform(-.9, .9), g.uniform(-.5, .5); q2 = -math.acos((r * r - l[0]**2 - l[1]**2) / (2 * l[0] * l[1])); q1 = a - math.atan2(l[1] * math.sin(q2), l[0] + l[1] * math.cos(q2)); return np.array([q1, q2, ph - q1 - q2])
    vmax, amax = ((5, 7, 6), (30, 60, 60)) if kind == 'arm' else ((6.5,), (60,)); a, b = target(), target(); D = b - a; f = g.uniform(.3, 1.); T = max(.15, *(1.875 * abs(D) / vmax / f), *(np.sqrt(5.77 * abs(D) / amax) / f)); load = 0. if kind == 'heavy' or g.random() < .4 else g.uniform(0, 1)
    for _ in range(12):
        ok = True
        for u in np.arange(.1, .95, .1):
            q, v, c = a + D * u**3 * (10 - 15 * u + 6 * u * u), D * 30 * u * u * (1 - u)**2 / T, D * 60 * u * (1 - u) * (1 - 2 * u) / T**2
            ok &= all(abs(h + x['jm'] * 64 * y) < .8 * x['kt'] * x['i_max'] * 8 for h, x, y in zip(torque(L, load, q, v, c), J, c))
        if ok: break
        T *= 1.15
    return a, b, float(T), float(load)


def torque(L, tip, q, v, c):
    """Joint torques of a planar arm in a vertical plane, by adding up each link's own force and moment."""
    n = len(q); a, w, e = np.cumsum(q), np.cumsum(v), np.cumsum(c); joint, acc, bodies = np.zeros(2), np.array([0., 9.81]), []; at = []
    for i in range(n):
        d, s = np.array([math.cos(a[i]), math.sin(a[i])]), np.array([-math.sin(a[i]), math.cos(a[i])]); at.append(joint); A = lambda r: acc + r * (e[i] * s - w[i]**2 * d)
        bodies.append((i, joint + L['c'][i] * d, L['m'][i] * A(L['c'][i]), L['i'][i] * e[i])); joint, acc = joint + L['l'][i] * d, A(L['l'][i])
    bodies.append((n - 1, joint, tip * acc, 0.)); return [sum((p[0] - at[k][0]) * F[1] - (p[1] - at[k][1]) * F[0] + m for i, p, F, m in bodies if i >= k) for k in range(n)]


def pauses(kind, n=120):
    """Maker's code: a healthy pause planted at a random moment of a random move, with the published rules and with FIX. How often does it end in a reset?
    Beside it the reduced model, same kind of moves, pauses planted the same way. No other disturbance in either."""
    n = int(n); jobs = []
    for i in list(range(n))[PART[0]::PART[1]]:
        g = np.random.default_rng([31, i]); a, b, T, load = random_move(g, kind); at = .2 + T * float(g.random())
        for way, k in (('published', {}), ('fixed', dict(calm_s=FIX['calm'], settle_s=FIX['settle']))):
            jobs.append((dict(unit=i, way=way, T=T, load=load, into=(at - .2) / T, up=float(b[0] - a[0])), S.case(kind, 'moteus', S.unit('selection', 300 + i, kind), dict(joint_space=1, start=a.tolist(), moves=[dict(t=.2, dur=T, to=b.tolist())]), at + .4, payload=load, loss=0, sup=dict(plant_pause_t=at, **k))))
    R = S.many([c for _, c in jobs], trace=0); rows = keep(f'pauses_{kind}', [dict(z, error=r.err or None, why=r.get('trip_why'), reset_ms=None if r.err or r['reset_t'] is None else 1e3 * (r['reset_t'] - r['trip_t']), later=None if r.err else r['later'], drive_fault=None if r.err else r['drive_fault']) for (z, _), r in zip(jobs, R)])
    if not rows: return
    out = {}
    for way, k in (('published', {}), ('fixed', FIX)):
        z = [r for r in rows if r['way'] == way and not r['error'] and r['why'] == 'joint limit']; bad = sum(r['reset_ms'] is not None for r in z); q = dict(bump_h=0, pause_h=0, block_h=0, spike_h=0, bad_h=0, glitch_h=0, wrong_load=0, loss=0, force_h=120, hist=0, **k)
        if kind == 'heavy': q['load_max'] = 1
        m = total(sum(spread([((kind, 'selection', 700 + u, 4, .5), q) for u in (0, 4, 8, 12)]), [])); out[way] = dict(makers_code=dict(pauses=len(z), became_a_reset=bad, share=bad / len(z), upper_95=share(bad, len(z)), lower_95=float(beta.ppf(.05, bad, len(z) - bad + 1)) if bad else 0.), reduced_model=dict(pauses=m['planted'][0], became_a_reset=m['planted'][1], share=m['planted'][1] / m['planted'][0]))
    S.save(f'pauses_{kind}', dict(rows=rows, summary=out)); print(json.dumps(out))


# ---- does the reduced model see what the real code sees?
def match():
    """Same motions, same kinds of unit, no disturbances: largest supervisor readings with the maker's code, and with the reduced model. The reduced
    model stretches a move until its planned torque fits the joints. The capstone's fast lift with 1 kg does not fit, so runs that reached a joint's current limit are kept apart."""
    top = {'arm': (60, 30, 20), 'heavy': (60,)}; jobs = []; tag = []
    for kind in ('arm', 'heavy'):
        for i in range(6):
            for mo in ('lift', 'lower'):
                for pay in ((0., .5, 1.) if kind == 'arm' else (0.,)): jobs.append(S.case(kind, 'moteus', S.unit('development', i, kind), S.PLANS[kind][mo], 1.1, payload=pay, sup=dict(watch_only=1, on=0))); tag.append((kind, i, mo, pay))
    R = S.many(jobs, trace=0); out = {}; K = ('track', 'fast', 'over', 'cross')
    for kind in ('arm', 'heavy'):
        z = [dict(unit=t[1], motion=t[2], payload_kg=t[3], err=r.err, at_limit=bool(max(i / l for i, l in zip(r['i_peak_a'], top[kind])) > .98) if not r.err else None, drive_switched_itself_off=bool(r['drive_fault']), amps=r['amps'], volts=r['volts'], **{k: list(r['m_' + k]) for k in K}) for r, t in zip(R, tag) if t[0] == kind]
        if any(r['err'] for r in z): raise RuntimeError([r['err'] for r in z if r['err']][0])
        L = sum(spread([((kind, 'development', 100 + i, 1, .25), dict(limits=False, hist=0, bump_h=0, pause_h=0, block_h=0, spike_h=0, bad_h=0, glitch_h=0, wrong_load=0, load_max=1)) for i in range(12)]), [])
        def largest(y): return dict(runs=len(y), drive_switched_itself_off=sum(r['drive_switched_itself_off'] for r in y), cases=sorted({f"{r['motion']} {r['payload_kg']:g} kg" for r in y}), amps=max(r['amps'] for r in y), volts=max(r['volts'] for r in y), **{k: np.max([r[k] for r in y], 0).tolist() for k in K}) if y else None
        out[kind] = dict(vendor_within_torque=largest([r for r in z if not r['at_limit']]), vendor_at_current_limit=largest([r for r in z if r['at_limit']]), reduced=dict({k: np.max([r['top'][i] for r in L], 0).tolist() for i, k in enumerate(K)}, hours=sum(r['hours'] for r in L), amps=max(r['amps'] for r in L), volts=max(r['volts'] for r in L)))
    S.save('match', out); print(json.dumps(out))


def quiet(who='moteus', n=24):
    """Real drive code, healthy, supervisor armed, moves back to back: does it ever stop?"""
    n = int(n); g = np.random.default_rng([7, 1]); jobs = []
    for kind in ('arm', 'heavy'):
        for i in range(n):
            u = S.unit('confirmation', i, kind); mv = []; t = .2
            if kind == 'arm':
                pts = [S.B, S.C_, S.LOW, S.HOME]; k = list(g.permutation(4)); p0 = pts[k[0]]
                for a in k[1:]: d = float(g.uniform(.4, .7)); mv.append(dict(t=t, dur=d, to=pts[a])); t += d + float(g.uniform(0, .15))
                plan = dict(start=p0, moves=mv)
            else:
                for a in g.uniform(-.6, .6, 4): d = float(g.uniform(.3, .5)); mv.append(dict(t=t, dur=d, to=[float(a)])); t += d + float(g.uniform(0, .15))
                plan = dict(joint_space=1, start=[0.], moves=mv)
            jobs.append((kind, S.case(kind, who, u, plan, t + .1, hz=250, payload=float(g.uniform(0, 1)) if kind == 'arm' else 0., loss=1e-3)))
    R = S.many([c for _, c in jobs], trace=0); out = {}
    for kind in ('arm', 'heavy'):
        z = [(r, c) for r, (k, c) in zip(R, jobs) if k == kind]; L = S.limits(kind); ok = [r for r, _ in z if not r.err]; h = sum(c['duration_s'] for _, c in z) / 3600; k = sum(bool(r['trip_why']) for r in ok)
        out[kind] = dict(units=len(z), errors=len(z) - len(ok), stopped=k, why=sorted({r['trip_why'] for r in ok}), drive_faults=sum(bool(r['drive_fault']) for r in ok), units_upper_95=share(k, len(ok)), rate=rate(k, h), closest={x: float(np.max([np.array(r['m_' + x]) / np.array(L[x]) for r in ok])) for x in ('track', 'fast', 'over', 'cross')})
    S.save(f'quiet_{who}', out); print(who, json.dumps(out))


# ---- faults
SLIP = math.pi / 7      # half an electrical turn, 7 pole pairs
FAULTS = {'encoder slipped': dict(type='enc_jump', value=SLIP), 'encoder frozen': dict(type='enc_freeze'), 'processor frozen': dict(type='hang'), 'stuck at full voltage': dict(type='hang_full', value=1), 'stuck at full voltage, reversed': dict(type='hang_full', value=-1), 'drive supply wire cut': dict(type='branch_cut'), 'one current reading dead': dict(type='phase_sensor'), 'bus cable cut': 'cable', 'host stops': 'host'}
WHEN = {'arm': {'lift': (.32, .42), 'lower': (.30, .38, .46, .54), 'hold': (.5,)}, 'heavy': {'lift': (.30, .38), 'lower': (.26, .32, .38, .44), 'hold': (.5,)}}
END = .55


def broken(kind, who, u, motion, t, fault, joint, hz=250, **k):
    """The fault comes up to 8 ms after t, at a moment fixed by unit, motion and t, so that it does not always meet the same point of the poll cycle."""
    late = 8e-3 * np.random.default_rng([u['seed'], round(1e4 * t), len(motion)]).random(); t += late; f = FAULTS.get(fault); fs = [dict(type='none', t=t)]; h = {}; s = dict(k.pop('sup', {}))
    if 'dies_t' in s: s['dies_t'] += late
    if f == 'cable': h = dict(comms_cut_t=t, comms_cut_from=joint)
    elif f == 'host': h = dict(pause_t=t, pause_s=9.)
    elif fault == 'healthy stop': s.update(false_stop_t=t, false_stop_joint=joint)
    elif fault != 'nothing': fs = [dict(f, joint=joint, t=t)]
    return S.case(kind, who, u, S.PLANS[kind][motion], t + END, hz=hz, faults=fs, sup=s, host=h, **k)


def score(kind, c, r, joint, t):
    """outside: how far past the range the healthy plan would still have covered. travel: all movement after the fault. hand: distance off the planned curve."""
    if r.err: return dict(error=r.err)
    T = r.tr; k = T['t'] >= t; q, p = T['q'][k], T['qplan'][T['t'] >= t - .012]; plan_end = c['host']['plan']['moves'][-1]['to']; out = []
    for j in range(q.shape[1]): e = [p[:, j].min(), p[:, j].max()] + ([plan_end[j]] if kind == 'heavy' else []); out.append(max(0., min(e) - q[:, j].min(), q[:, j].max() - max(e)))
    if kind == 'arm': P = np.c_[T['xp'], T['yp']][::8]; X = np.c_[T['x'], T['y']][k][::4]; hand = float(1e3 * np.sqrt(((X[:, None] - P[None])**2).sum(2).min(1)).max())
    else: hand = 400 * out[0]
    z = T['t'] > T['t'][-1] - .05; off = r['gates_off_t'][joint]
    return dict(outside_deg=math.degrees(out[joint]), travel_deg=math.degrees(np.abs(q[:, joint] - q[0, joint]).max()), hand_mm=hand, notice_ms=None if r['trip_t'] is None else 1e3 * (r['trip_t'] - t), torque_off_ms=None if off is None else 1e3 * (off - t), why=r['trip_why'], drive_said_ms=None if r['drive_fault_t'] is None else 1e3 * (r['drive_fault_t'] - t), vmax=max(r['bus_max_v'], r['drive_v_max']), i_peak=r['i_peak_a'][joint], still=bool(np.ptp(q[z[k]] if False else T['q'][z], axis=0).max() < .004))


def batch(jobs):
    """jobs: (tags, arguments for broken)."""
    jobs = jobs[PART[0]::PART[1]]
    cs = [(tag, a, broken(*a[0], **a[1])) for tag, a in jobs]; R = S.many([c for *_, c in cs], lambda c, r: (c, r) if r.err else (c, score('heavy' if len(c['joints']) == 1 else 'arm', c, r, r_joint(c), r_time(c)))); out = []
    for (tag, a, c), (_, s) in zip(cs, R):
        if hasattr(s, 'err') and s.err: s = dict(error=s.err)
        out.append(dict(tag, **s))
    return out


def r_joint(c): return c['_j'] if '_j' in c else c['supervisor'].get('false_stop_joint', c['host'].get('comms_cut_from', c['faults'][0].get('joint', 0)))
def r_time(c): return c['faults'][0]['t']


def faults(who, kind, hz=250, units=3, **k):
    hz, units = int(hz), int(units); J = range(3) if kind == 'arm' else (0,); jobs = []
    for i in range(units):
        u = S.unit('confirmation', 40 + i, kind)
        for mo, ts in WHEN[kind].items():
            for t in ts:
                for f in (*FAULTS, 'healthy stop'):
                    for j in J:
                        if f == 'host stops' and j: continue
                        jobs.append((dict(unit=i, motion=mo, t=t, fault=f, joint=j), ((kind, who, u, mo, t, f, j, hz), dict(k))))
    finish(f'faults_{who}_{kind}_{hz}', batch(jobs))


def finish(name, rows, by=('fault', 'motion')):
    rows = keep(name, rows)
    if rows: S.save(name, dict(rows=rows)); show(rows, by)


def show(rows, by=('fault', 'motion')):
    g = {}
    for r in rows: g.setdefault(tuple(r[b] for b in by), []).append(r)
    for k, z in g.items():
        e = [r for r in z if 'error' in r]; z = [r for r in z if 'error' not in r]
        if not z: print(k, 'errors', e[0]['error']); continue
        n = [r['notice_ms'] for r in z if r['notice_ms'] is not None]; print(f"{' | '.join(map(str, k)):52s} n={len(z)} noticed={len(n)} notice {np.median(n) if n else -1:5.1f}/{max(n, default=-1):5.1f} ms outside {max(r['outside_deg'] for r in z):6.1f} travel {max(r['travel_deg'] for r in z):6.1f} hand {max(r['hand_mm'] for r in z):6.1f} v {max(r['vmax'] for r in z):5.1f} still {sum(r['still'] for r in z)} err {len(e)} {sorted({r['why'] for r in z})}")


def brakes(who, units=2):
    """Heavy joint caught while lowering: brake time, rotor inertia, same supervisor."""
    jobs = []
    for i in range(int(units)):
        u = S.unit('confirmation', 60 + i, 'heavy')
        for jm in (3.1e-4, 4.5e-4, 5.9e-4):
            for tb in (.010, .020, .028, .040, .060):
                for f in ('healthy stop', 'encoder slipped', 'encoder frozen', 'processor frozen', 'stuck at full voltage, reversed'):
                    for t in (.32, .38, .44): jobs.append((dict(unit=i, rotor=jm, brake_ms=1e3 * tb, fault=f, t=t), (('heavy', who, u, 'lower', t, f, 0), dict(rotor=jm, sup=dict(brake_s=tb, grip_s=tb)))))
    finish(f'brakes_{who}', batch(jobs), ('fault', 'rotor', 'brake_ms'))


WAYS = {'as designed': dict(), 'reset at once, always': dict(sup=dict(reset_at_once=1)), 'no angle comparison': dict(sup=dict(cross=[1e9] * 3)), "drive's own error limits off": dict(own_limits=False), 'reset lead dead': dict(sup=dict(reset_fails=[1, 1, 1])), 'brake dead': dict(sup=dict(brake_fails=[1, 1, 1])), 'supervisor dies 5 ms before': 'dies', 'supervisor dead, brake dead': 'dies2', 'supervisor dead, timers together': 'race'}


def ways(kind, who='moteus', units=2):
    """The same faults with one thing in the stop changed or broken. Timer values are the slowest of order.timers()."""
    jobs = []
    for i in range(int(units)):
        u = S.unit('confirmation', 80 + i, kind)
        for name, w in WAYS.items():
            for f in ('nothing', 'healthy stop', 'encoder slipped', 'encoder frozen', 'processor frozen', 'stuck at full voltage', 'stuck at full voltage, reversed'):
                for mo, t in (('lower', .32), ('lower', .44 if kind == 'heavy' else .46), ('hold', .5)):
                    if w in ('dies', 'dies2', 'race'): k = dict(sup=dict(dies_t=t - .005, lapse_s=7.8e-3, chain_reset_s=.047, **(dict(brake_fails=[1, 1, 1]) if w == 'dies2' else {}), chain_cut_s=3.7e-3)); k['sup'].update(dict(chain_reset_s=0., chain_cut_s=0.) if w == 'race' else {})
                    elif f == 'nothing': continue
                    else: k = json.loads(json.dumps(w))
                    if 'sup' in k: k['sup'] = {a: b[:1] if isinstance(b, list) and kind == 'heavy' else b for a, b in k['sup'].items()}
                    jobs.append((dict(unit=i, way=name, fault=f, motion=mo, t=t), ((kind, who, u, mo, t, f, 0), k)))
    finish(f'ways_{who}_{kind}', batch(jobs), ('way', 'fault'))


OWN = ('processor frozen', 'stuck at full voltage', 'stuck at full voltage, reversed', 'healthy stop')      # faults that Revision E's own watch circuit sees


def wire(kind='heavy', units=4):
    """A fault wire from the drive to the brakes: the brakes are ordered 0.1 ms after the drive shuts itself off, not when the supervisor misses its replies. Fresh units."""
    jobs = []
    for i in range(int(units)):
        u = S.unit('confirmation', 120 + i, kind)
        for name, who, k in (('Revision E', 'reve', {}), ('Revision E with a fault wire', 'reve', dict(sup=dict(fault_wire_s=1e-4))), ('moteus', 'moteus', {})):
            for mo, ts in WHEN[kind].items():
                for t in ts:
                    for f in OWN:
                        for j in (range(3) if kind == 'arm' else (0,)): jobs.append((dict(unit=i, way=name, fault=f, motion=mo, t=t, joint=j), ((kind, who, u, mo, t, f, j), json.loads(json.dumps(k)))))
    finish(f'wire_{kind}', batch(jobs), ('way', 'fault'))


def dies(units=3):
    """The supervisor dies 5 ms before the fault. Reset timer at both ends of its spread: as designed for a 20 ms brake, and scaled to the brake that is fitted."""
    jobs = []; lo, hi = .027, .047
    for i in range(int(units)):
        u = S.unit('confirmation', 140 + i, 'heavy')
        for tb in (.020, .040, .060):
            for name, x in (('timer for a 20 ms brake', 1.), *((('timer scaled to the brake', tb / .02),) if tb > .02 else ())):
                for end, tr in (('fast', lo * x), ('slow', hi * x)):
                    for f in ('nothing', 'encoder slipped', 'encoder frozen', 'processor frozen', 'stuck at full voltage', 'stuck at full voltage, reversed'):
                        for t in (.32, .38, .44): jobs.append((dict(unit=i, brake_ms=1e3 * tb, timer=name, end=end, fault=f, t=t), (('heavy', 'moteus', u, 'lower', t, f, 0), dict(sup=dict(dies_t=t - .005, lapse_s=7.8e-3 if end == 'slow' else 5e-3, chain_reset_s=tr, chain_cut_s=3.7e-3, brake_s=tb, grip_s=tb)))))
    finish('dies', batch(jobs), ('brake_ms', 'timer'))


def fixcheck(kind='heavy', units=3):
    """What does the calmer rule cost? The same real faults with the published rules and with FIX: alone, and beginning 5 or 20 ms after a healthy pause."""
    jobs = []
    for i in range(int(units)):
        u = S.unit('confirmation', 160 + i, kind)
        for way, k in (('published', {}), ('fixed', dict(calm_s=FIX['calm'], settle_s=FIX['settle']))):
            for early in (None, 5, 20):
                for mo, t in ((('lift', .32), ('lower', .32), ('lower', .44)) if kind == 'heavy' else (('lift', .36), ('lower', .38), ('lower', .46))):
                    for f in ('encoder slipped', 'encoder frozen', 'processor frozen', 'stuck at full voltage', 'stuck at full voltage, reversed', 'drive supply wire cut'):
                        for j in ((0, 1) if kind == 'arm' else (0,)): jobs.append((dict(unit=i, way=way, pause='none' if early is None else f'{early} ms before', fault=f, motion=mo, t=t, joint=j), ((kind, 'moteus', u, mo, t, f, j), dict(sup=dict(k, **({} if early is None else dict(plant_pause_t=t - 1e-3 * early)))))))
    finish(f'fixcheck_{kind}', batch(jobs), ('way', 'pause', 'fault'))


if __name__ == '__main__':
    mark = PARTS / f"{'_'.join(sys.argv[1:])}.{PART[0]}.{PART[1]}.{hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:8]}.done"      # a slice finished by this very program is not run twice
    if PART[1] == 1 or not mark.exists():
        globals()[sys.argv[1]](*sys.argv[2:]); PARTS.mkdir(parents=True, exist_ok=True); mark.touch()
