"""The leg's runs. SPDX-License-Identifier: MIT

    LEG_BITS=mine QTHREADS=1 independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.wholeleg.study parts fault confirmation 100 16      every fault on 16 fresh legs, in parts of about a minute
    LEG_BITS=mine python3 -B -m independent.commercial.studies.wholeleg.study gather fault confirmation faults                                              joins them -> results/faults.json
    ... parts well STREAM FIRST N    healthy jobs        ... parts load STREAM FIRST N    a leg that carries the whole body        ... parts drop development 0 4    how hard may a healthy leg land
    ... parts again confirmation 0 24    the healthy legs of the first round that were stopped, watched long enough        ... waits    how long to wait with the cut, on development legs. The tables: page.py
results/fault-confirmation.json, well-confirmation.json, drop-development.json and left_on.json are the FIRST ROUND, made by older files of this folder. Its healthy runs ended too soon to see a stopped leg fall.

One leg does one job. At a random moment the whole process is copied (fork), so every fault and every way of stopping starts from exactly the same leg, and the run up to there is done once.
OUR SIMULATION around level 1 drives (vendor control source executed with our additions)."""
import hashlib, json, math, multiprocessing as mp, os, pickle, sys, time, zlib
from dataclasses import replace
from pathlib import Path
import numpy as np
from ...bench import bm
from ...joint import native
from ...joint.cases import CASES, play
from ...joint.cases.faults import WEAK, Case, F, Spread
from . import body as B, rig as R
HERE = Path(__file__).resolve().parent; OUT = HERE / 'results'; COLS = ('body.z', 'body.tilt', 'toe.x', 'toe.z', 'j0.q', 'j1.q', 'j2.q')
AFTER = 3.0; SPAN = {'stand': (.30, .9), 'crouch': (.45, 1.40), 'step down': (.50, 1.0), 'swing': (.45, 1.0)}      # s watched after a fault; when it may strike
HELD_ON = 'weak wrong voltage, output stage ignores off, reset lead broken'      # joint/cases/backups.py: the fault that only the branch cut can end
IGNORES = F('drive', 'stage_ignores_off', 1.)      # Seen: joint/cases/faults.py plants it with value 0, and joint/cases/more.cpp takes 0 as 'not broken'. The first round of this study therefore never had a stage that ignores off
ALL = {**CASES, HELD_ON: Case(HELD_ON, 'three', (WEAK, IGNORES, F('drive', 'reset_broken')), 'joint/cases/backups.py')}
EACH = ('drive program frozen', 'strong wrong voltage', HELD_ON, 'motor angle sensor slipped', 'gear slips', 'brake does not grip')      # one joint at a time, in each of the three
WHOLE = ('robot computer silent', 'battery lost')                       # hit the whole leg
SHORT = ('drive program frozen', 'strong wrong voltage', HELD_ON); LOADS = {100: 'all of the body', 124: 'body and the other leg'}      # percent of what sits above the hips. 7 kg of the other leg on 29.6 kg


def tries():
    """[(case, joint, stop)] for one leg."""
    return [(c, j, s) for s in ('as the joint', 'cut later') for c in EACH for j in range(3)] + [(c, 0, s) for s in ('as the joint', 'cut later') for c in WHOLE] + [(c, j, 'never cut') for c in (SHORT[0], HELD_ON) for j in range(3)] + [(SHORT[0], j, 'let go') for j in range(3)]


def moment(stream, unit, jobs=tuple(R.JOBS)):
    """Which job this leg does and when it is struck. Four legs do the four jobs; the moment is drawn over the whole job."""
    g = np.random.default_rng([bm.SEEDS[stream], unit, 0x1e6]); job = jobs[unit % len(jobs)]; a, b = SPAN[job]; return job, round(float(g.uniform(a, b)), 4)


def edge(c): return float(np.minimum(c - R.FOOT[0], R.FOOT[1] - c).min())      # mm. Smallest distance from the centre of mass (path c, from the middle of the sole's joint) to heel or toe. Negative: past it
def child(rig, set_up, end):
    """Play on in a copy of this process -> dict of the trace from now on, the board's log and what happened."""
    r, w = os.pipe(); pid = os.fork()
    if pid == 0:
        try:
            os.close(r); t0 = rig.t; out = dict(error=None)
            try: set_up(rig); rig.run(end, settled=t0 + .25 + (rig.board.inner.wait if math.isfinite(rig.board.inner.wait or 0.) and rig.board.inner.wait else 0.))
            except (B.Fell, RuntimeError, KeyError) as e: out['error'] = f'{type(e).__name__}: {str(e)[-160:]}'
            T = rig.trace.table(); k = np.nonzero(T['t'] >= t0 - 1e-9)[0]; amps = lambda a, b: [float(np.sqrt(np.mean(x[(T['t'] > a) & (T['t'] <= b)] ** 2))) if rig.t >= b - 1e-9 else None for x in iq]; iq = [T[f'j{i}.iq_a'] for i in range(3)]; ohm = [m['joint']['motor']['r_ohm'] for m in rig.m]; c = 1e3 * (T['com.x'] - T['toe.x'])[k]; g = rig.link.g; s = rig.link.sums()
            out.update(t=T['t'][k], **{c: T[c][k] for c in COLS}, log=[x for x in rig.board.log if x[0] >= t0 - 1e-9 and x[2] != 'started'], fell=rig.fell, end=rig.t, peak_v=float(rig.supply.top), peak_a=float(max(T[f'j{i}.peak_a'][k].max() for i in range(3))), amps_before_cut=amps(t0 + .5, t0 + .95), amps_end=amps(rig.t - .25, rig.t), heat_j=[1.5 * r * float((x[k] ** 2).sum() * 1e-3) for r, x in zip(ohm, iq)], com=s['cx'] - s['sole_x'], floor=g.load[0] + g.load[1], brake=[float(b.now) for b in rig.brakes], gates=[float(d.truth()['gates']) for d in rig.drives], speed=float(max(map(abs, g.v[:]))), reach=rig.reach(), edge=edge(c), slid=float(T['toe.x'][k][-1] - T['toe.x'][k][0]))
            with os.fdopen(w, 'wb') as f: pickle.dump(out, f)
        except BaseException as e: print('child', repr(e), file=sys.stderr, flush=True)
        finally: os._exit(0)
    os.close(w)
    with os.fdopen(r, 'rb') as f: b = f.read()
    os.waitpid(pid, 0)
    if not b: raise RuntimeError('a copy of the run died without an answer')
    return pickle.loads(b)


def gap(a, b):
    """Furthest that path a goes from every point of path b, mm. Paths are (x, z) of the foot. Distance along the path counts as well: b ends where b ends."""
    P = np.stack([a['toe.x'], a['toe.z']], 1); Q = np.stack([b['toe.x'], b['toe.z']], 1); return 1e3 * float(np.sqrt(((P[:, None] - Q[None]) ** 2).sum(2)).min(1).max())


def drift(x):
    """How much the body's mean lean changed between the last quarter second and the one half a second earlier, degrees. Ringing on the gears averages out, slow tipping does not."""
    t, a = x['t'], np.degrees(x['body.tilt']); m = lambda hi: a[(t > hi - .25) & (t <= hi)]; p, q = m(t[-1]), m(t[-1] - .5); return float(abs(p.mean() - q.mean())) if len(p) and len(q) else 0.


def score(x, good, free, job, t0):
    """Against the same leg's planned stop from the same moment (good) and against its undisturbed run (free)."""
    z = 1e3 * x['body.z']; low = 1e3 * min(free['body.z'].min(), free['body.z'][0]); o = dict(fell=x['fell'] is not None, fell_ms=None if x['fell'] is None else 1e3 * (x['fell'] - t0), error=x['error'], amps_before_cut=x['amps_before_cut'], amps_end=x['amps_end'], heat_j=x['heat_j'], reach_mm=x['reach'], drift_deg=drift(x), noticed_ms=1e3 * (x['log'][0][0] - t0) if x['log'] else None, by=x['log'][0][2] if x['log'] else None,
        cut=any(w == 'supply cut' or 'contactor' in w for _, _, w in x['log']), contactor=any('contactor' in w for _, _, w in x['log']), peak_v=x['peak_v'], peak_a=x['peak_a'], slid_mm=1e3 * x['slid'], com_mm=1e3 * x['com'], edge_mm=x['edge'], end_tilt_deg=float(np.degrees(x['body.tilt'][-1])), tilt_beyond_deg=float(np.degrees(max(0, x['body.tilt'].max() - good['body.tilt'].max(), good['body.tilt'].min() - x['body.tilt'].min()))), log=[[round(1e3 * (a - t0), 1), i, w] for a, i, w in x['log']][:12])
    if job == 'swing': o.update(foot_beyond_stop_mm=gap(x, good), foot_off_plan_mm=gap(x, free))
    else: o.update(sunk_mm=float(z[0] - z.min()), below_plan_mm=float(max(0., low - z.min())), below_stop_mm=float(max(0., 1e3 * good['body.z'].min() - z.min())), rose_mm=float(z.max() - z[0]))
    o['others_moved_mrad'] = [1e3 * float(max(0., x[f'j{i}.q'].max() - max(good[f'j{i}.q'].max(), free[f'j{i}.q'].max()), min(good[f'j{i}.q'].min(), free[f'j{i}.q'].min()) - x[f'j{i}.q'].min())) for i in range(3)]; return o


def leg(a, note=print, share=.5, jobs=tuple(R.JOBS)):
    """One leg: the run up, the undisturbed run, the planned stop, every fault -> rows. A leg that is stopped before its moment gives one row, 'run up', with what became of it."""
    stream, unit, only = a; job, t0 = moment(stream, unit, jobs); t = time.time(); rows = []; J = R.JOBS[job]; longer = 0 if job == 'swing' else R.CUT_LATER_S; end = t0 + (AFTER if job != 'swing' else .5); until = lambda s: end + (longer if s == 'cut later' else 0)
    with R.Rig(J, R.machines((stream, unit), share=share), h=STEP, tape=False) as g:
        while g.t < t0 - 1e-9 and g.fell is None: g.step()
        base = dict(leg=unit, stream=stream, job=job, t=t0, share=share)
        if g.fell is not None: return [dict(base, case='run up', stop='', joint=None, fell=True, fell_ms=1e3 * (g.fell - t0), error=None, reach_mm=g.reach(), log=[[round(1e3 * (x[0] - t0), 1), *x[1:]] for x in g.board.log if x[2] != 'started'])]      # Seen: a heavy leg, stopped for no reason, was down before its moment came, and there was nothing left to copy
        free = child(g, lambda r: None, end)
        if g.board.first is not None or g.fell is not None: return [dict(base, case='run up', stop='', joint=None, **{**score(free, free, free, job, t0), 'log': [[round(1e3 * (x[0] - t0), 1), *x[1:]] for x in g.board.log if x[2] != 'started']})]
        stops = {}
        for s in dict.fromkeys(x[2] for x in only): stops[s] = child(g, lambda r: (r.choose(s), setattr(r, 'stop_at', t0)), until(s))
        rows.append(dict(base, case='undisturbed', stop='', joint=None, **score(free, free, free, job, t0))); rows += [dict(base, case='planned stop', stop=s, joint=None, **score(x, stops['as the joint'] if 'as the joint' in stops else x, free, job, t0)) for s, x in stops.items()]
        for name, joint, s in only:
            c = ALL[name]; fs = [replace(f, joint=joint) for f in play.aim(c, play.Strike(3 * unit + joint, job, '', t0), stream)]; ask = not math.isnan(c.ask_stop)
            def go(r): r.choose(s); [r.strike(f) for f in fs]; r.stop_at = t0 + c.ask_stop if ask else None
            x = child(g, go, until(s)); rows.append(dict(base, case=name, stop=s, joint=joint if name in EACH else None, values=[f.value for f in fs], **score(x, stops[s], free, job, t0)))
    note(f'leg {unit} {job} at {t0}: {len(rows)} runs, {time.time() - t:.0f} s', flush=True) if note else None; return rows


STEP = 1e-4                                                           # s. test_wholeleg compares it with 50 us


def state_of():
    files = [*sorted(p for p in HERE.glob('*.py') if p.name != 'page.py'), HERE / 'leg.c', *sorted(p for p in native.HERE.rglob('*') if p.suffix in ('.py', '.cpp', '.c', '.rs', '.patch') and 'results' not in p.parts)]
    return {str(p.relative_to(native.TOP)): hashlib.sha256(p.read_bytes()).hexdigest()[:16] for p in files}


def tidy(x):
    if isinstance(x, float): return None if not math.isfinite(x) else float(f'{x:.5g}')
    if isinstance(x, dict): return {k: tidy(v) for k, v in x.items()}
    return [tidy(v) for v in x] if isinstance(x, (list, tuple)) else x.item() if isinstance(x, np.generic) else x


def save(name, rows, **more):
    OUT.mkdir(exist_ok=True); d = dict(what='one leg of three joints, studies/wholeleg', label='level 1: vendor control source executed with our additions; everything else our simulation', made_utc=time.strftime('%Y-%m-%d %H:%M', time.gmtime()), joint_ready=(native.TOP / 'build/JOINT_READY').exists(), step_s=STEP, files=state_of(), **more, rows=tidy(rows)); (OUT / f'{name}.json').write_text(json.dumps(d, indent=None, separators=(',', ':')).replace('{"leg"', '\n{"leg"') + '\n'); print('saved', name, len(rows))


WATCH = 3.                                                             # s watched after a healthy leg was stopped, or has landed from `drop`. Seen: runs ended 0.15 s after the job, and a leg that needs 2 s to topple was written down as standing
def well(a, floor=True):
    """A leg with nothing broken does its job: is it stopped, does the stop throw it over, and how near does it come to the watcher's limits? floor False: the floor is exactly where the robot computer believes."""
    stream, unit, job, drop = a; J = R.JOBS[job]; ms = R.machines((stream, unit)) if unit is not None else R.machines()
    if drop: land = R.T0 + math.sqrt(2 * drop / B.G); J = replace(J, lift=drop, lands_at=land, moves=R.moves((land, .35, .50))); ms[0]['board']['off'] = ('motion',)      # motion limits off, to see how far a landing goes
    if drop or not floor: ms[0]['floor_m'] = 0.
    if job == 'stand': J = replace(J, end=4.)                              # long enough to see a leg rock itself over
    end = J.lands_at + WATCH if drop else J.end + .15; base = dict(leg=unit, job=job, drop_mm=1e3 * drop, floor_mm=1e3 * ms[0]['floor_m'] if math.isfinite(J.lands_at) else None)
    try:
        with R.Rig(J, ms, h=STEP, tape=False) as g:
            r = g.run(end, settled=J.end if drop else math.inf); at = g.board.first
            if at is not None and not J.held or at is not None and not g.link.g.held: r = g.run(max(end, at + WATCH), settled=max(end, at + .25))
            T, log = r.trace, [x for x in r.log if x[2] != 'started']; seen = np.array(r.board.seen()); late = T['t'] > .15; c = 1e3 * (T['com.x'] - T['toe.x'])[T['t'] > (J.lands_at if J.held and math.isfinite(J.lands_at) else 0.)]
            return [dict(base, stopped=bool(log), why=log[0][2] if log else None, stopped_at=log[0][0] if log else None, seconds=r.steps * STEP, fell=r.fell is not None, fell_ms=None if r.fell is None or not log else 1e3 * (r.fell - log[0][0]), error=None, held=bool(g.link.g.held), reach_mm=0. if g.link.g.held else g.reach(), drift_deg=drift(T), edge_mm=None if g.link.g.held else edge(c), most_track=seen[:, 0].max(), most_fast=seen[:, 1].max(), most_cross=seen[:, 3].max(), tilt_deg=float(np.degrees(np.abs(T['body.tilt']).max())), floor_n=float(T['floor'].max()), gear_nm=[float(np.abs(T[f'j{i}.gear'][late]).max()) for i in range(3)], peak_a=[float(T[f'j{i}.peak_a'].max()) for i in range(3)], peak_v=r.peak_v,
                         off_plan_mrad=[float(1e3 * np.abs(T[f'j{i}.q'] - T[f'j{i}.plan'])[late].max()) for i in range(3)], unexplained=max(abs(r.audit['link']), abs(r.audit['hand_over']), *(abs(x) for x in r.audit['drive'])) / r.audit['moved'])]
    except (B.Fell, RuntimeError) as e: return [dict(base, stopped=True, why='error', error=str(e)[-150:], fell=True, seconds=J.end)]


def stopped_before():
    """The healthy legs of the first round that were stopped for no reason: [(leg, job)]."""
    return [(r['leg'], r['job']) for r in json.loads((OUT / 'well-confirmation.json').read_text())['rows'] if r['stopped']]
def one_wait(a): u, w = a; R.STOPS['try'] = dict(wait=w); return [dict(r, wait=w) for r in leg(('development', u, [(c, j, 'try') for c in (SHORT[0], HELD_ON) for j in range(3)]), None)]
def waits(jobs=4):
    """How long to wait with the cut. Development legs only."""
    from .page import ended
    with mp.Pool(int(jobs), maxtasksperchild=1) as p: rows = [r for x in p.imap_unordered(one_wait, [(u, w) for w in (.3, 1., 2.) for u in (0, 1, 2, 5)]) for r in x]
    for w in (.3, 1., 2.):
        x = [r for r in rows if r['wait'] == w and r['case'] in SHORT]; print(w, 's:', {j: [sum(ended(r) == e for r in x if r['joint'] == j) for e in ('stands', 'rocks')] + [sum(ended(r) not in ('stands', 'rocks') for r in x if r['joint'] == j)] for j in range(3)}, 'least edge', min(r['edge_mm'] for r in x), 'by moment', [(r['leg'], r['case'][:4], r['joint'], ended(r), round(r['drift_deg'], 2), round(r['edge_mm'])) for r in x if ended(r) != 'stands'], flush=True)
    save('waits-development', rows, stream='development')


def share_of(x, i, n): return x[i * len(x) // n:(i + 1) * len(x) // n]      # neighbours in the list share their way of stopping, so each part needs few planned stops
PARTS = 8
def parts(kind, stream, first=0, n=4, jobs=4):
    """Many legs through bit(), each part in a process of its own, for bin/heavy. A part that is there already is not run again, so a stopped job goes on where it was."""
    first, n = int(first), int(n); us = range(first, first + n); xs = [(kind, stream, u, d, 0) for d in (1, 5, 10, 20, 30, 50) for u in us] if kind == 'drop' else [(kind, stream, u, c, 0) for c in LOADS for u in us] if kind == 'load' else [(kind, stream, u, list(R.JOBS).index(j), 0) for u, j in stopped_before() if u in us] if kind == 'again' else [(kind, stream, u, i, k) for k in [PARTS if kind == 'fault' else 2] for i in range(k) for u in us]
    with mp.Pool(int(jobs), maxtasksperchild=1) as p: [p.apply_async(bit, x, error_callback=lambda e, x=x: print('part failed', x, repr(e), flush=True)) for x in xs]; p.close(); p.join()
    print('missing', [x for x in xs if not (BITS / f'{x[0]}-{x[1]}-{x[2]}-{x[3]}of{x[4]}.json').exists()])


BITS = B.WORK / os.environ.get('LEG_BITS', 'bits')              # a new folder for each round, so nothing old is overwritten
def bit(kind, stream, unit, i=0, n=1):
    """A part that fits into about a minute, for bin/light: every n-th try of one leg, one healthy leg's jobs, or one landing from i mm. gather() joins them."""
    unit, i, n = int(unit), int(i), int(n); f = BITS / f'{kind}-{stream}-{unit}-{i}of{n}.json'
    if f.exists(): return
    rows = leg((stream, unit, share_of(tries(), i, n)), None) if kind == 'fault' else well((stream, unit, 'step down', 1e-3 * i)) if kind == 'drop' else leg((stream, unit, [(SHORT[0], 1, s) for s in ('as the joint', 'cut later')]), None, i / 100, ('stand', 'crouch')) if kind == 'load' else well((stream, unit, list(R.JOBS)[i], 0.), False) if kind == 'again' else [r for j in list(R.JOBS)[i::n] for r in well((stream, unit, j, 0.))]; BITS.mkdir(parents=True, exist_ok=True); t = f.with_suffix(f'.{os.getpid()}'); t.write_text(json.dumps(dict(files=state_of(), rows=tidy(rows)))); t.rename(f)
def gather(kind, stream, name=None):
    """Joins the parts. They must all come from the same files as now."""
    now = state_of(); rows, bad, joint = [], [], set()
    for f in sorted(BITS.glob(f'{kind}-{stream}-*.json')): d = json.loads(f.read_text()); rows += d['rows']; mine = lambda x: {k: v for k, v in x.items() if 'wholeleg' in k}; bad += [f.name] if mine(d['files']) != mine(now) else []; joint.add(hashlib.sha256(json.dumps(d['files'], sort_keys=True).encode()).hexdigest()[:12])
    if bad: raise SystemExit(f'made by other versions of the files: {bad}')
    seen = {}; [seen.setdefault((r['leg'], r['job'], r.get('drop_mm'), r.get('case'), r.get('joint'), r.get('stop'), r.get('share')), r) for r in rows]; save(name or f'{kind}-{stream}', sorted(seen.values(), key=lambda r: r['leg']), stream=stream, legs=len({r['leg'] for r in rows}), versions_of_the_joint=len(joint))




if __name__ == '__main__': globals()[sys.argv[1]](*sys.argv[2:])
