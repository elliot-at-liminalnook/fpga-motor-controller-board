"""The leg's runs. SPDX-License-Identifier: MIT

    LEG_BITS=mine independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.wholeleg.study parts fault confirmation 0 16      every fault on 16 fresh legs, in parts of about a minute
    LEG_BITS=mine python3 -B -m independent.commercial.studies.wholeleg.study gather fault confirmation                                             joins them -> results/fault-confirmation.json
    ... parts well STREAM FIRST N    healthy jobs        ... parts drop development 0 4    how hard may a healthy leg land        ... show    prints the tables of topics/WHOLELEG.md

One leg does one job. At a random moment the whole process is copied (fork), so every fault and every way of stopping starts from exactly the same leg, and the run up to there is done once.
OUR SIMULATION around level 1 drives (vendor control source executed with our additions)."""
import hashlib, json, math, multiprocessing as mp, os, pickle, sys, time, zlib
from dataclasses import replace
from pathlib import Path
import numpy as np
from scipy.stats import beta
from ...bench import bm
from ...joint import native
from ...joint.cases import CASES, play
from ...joint.cases.faults import Case, F, Spread
from . import body as B, rig as R
HERE = Path(__file__).resolve().parent; OUT = HERE / 'results'; COLS = ('body.z', 'body.tilt', 'toe.x', 'toe.z', 'j0.q', 'j1.q', 'j2.q')
AFTER = 3.0; SPAN = {'stand': (.30, .9), 'crouch': (.45, 1.40), 'step down': (.50, 1.0), 'swing': (.45, 1.0)}      # s watched after a fault; when it may strike
EACH = ('drive program frozen', 'strong wrong voltage', 'motor angle sensor slipped', 'gear slips', 'brake does not grip', 'strong wrong voltage, output stage ignores off')      # one joint at a time, in each of the three
WHOLE = ('robot computer silent', 'battery lost')                       # hit the whole leg
WAYS = ('never cut', 'all brakes, never cut'); SHORT = ('drive program frozen', 'strong wrong voltage', 'strong wrong voltage, output stage ignores off')


def tries():
    """[(case, joint, stop)] for one leg."""
    out = [(c, j, 'as the joint') for c in EACH for j in range(3)] + [(c, 0, 'as the joint') for c in WHOLE] + [(c, j, s) for s in WAYS for c in SHORT for j in range(3)] + [(SHORT[0], j, 'let go') for j in range(3)]; return out


def moment(stream, unit):
    """Which job this leg does and when it is struck. Four legs do the four jobs; the moment is drawn over the whole job."""
    g = np.random.default_rng([bm.SEEDS[stream], unit, 0x1e6]); job = list(R.JOBS)[unit % 4]; a, b = SPAN[job]; return job, round(float(g.uniform(a, b)), 4)


def child(rig, set_up, end):
    """Play on in a copy of this process -> dict of the trace from now on, the board's log and what happened."""
    r, w = os.pipe(); pid = os.fork()
    if pid == 0:
        try:
            os.close(r); t0 = rig.t; out = dict(error=None)
            try: set_up(rig); rig.run(end, settled=t0 + .25)
            except (B.Fell, RuntimeError, KeyError) as e: out['error'] = f'{type(e).__name__}: {str(e)[-160:]}'
            T = rig.trace.table(); k = np.nonzero(T['t'] >= t0 - 1e-9)[0]; c = 1e3 * (T['com.x'] - T['toe.x'])[k]; g = rig.link.g; s = rig.link.sums()
            out.update(t=T['t'][k], **{c: T[c][k] for c in COLS}, log=[x for x in rig.board.log if x[0] >= t0 - 1e-9 and x[2] != 'started'], fell=rig.fell, end=rig.t, peak_v=float(rig.supply.top), peak_a=float(max(T[f'j{i}.peak_a'][k].max() for i in range(3))), still=rig.t - rig.quiet > .05, com=s['cx'] - s['sole_x'], floor=g.load[0] + g.load[1], brake=[float(b.now) for b in rig.brakes], gates=[float(d.truth()['gates']) for d in rig.drives], speed=float(max(map(abs, g.v[:]))), reach=rig.reach(), edge=float(np.minimum(c - R.FOOT[0], R.FOOT[1] - c).min()), slid=float(T['toe.x'][k][-1] - T['toe.x'][k][0]))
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
    z = 1e3 * x['body.z']; low = 1e3 * min(free['body.z'].min(), free['body.z'][0]); o = dict(fell=x['fell'] is not None, fell_ms=None if x['fell'] is None else 1e3 * (x['fell'] - t0), error=x['error'], still=bool(x['still']), reach_mm=x['reach'], drift_deg=drift(x), noticed_ms=1e3 * (x['log'][0][0] - t0) if x['log'] else None, by=x['log'][0][2] if x['log'] else None,
        cut=any(w == 'supply cut' or 'contactor' in w for _, _, w in x['log']), contactor=any('contactor' in w for _, _, w in x['log']), peak_v=x['peak_v'], peak_a=x['peak_a'], slid_mm=1e3 * x['slid'], com_mm=1e3 * x['com'], edge_mm=x['edge'], end_tilt_deg=float(np.degrees(x['body.tilt'][-1])), tilt_beyond_deg=float(np.degrees(max(0, x['body.tilt'].max() - good['body.tilt'].max(), good['body.tilt'].min() - x['body.tilt'].min()))), log=[[round(1e3 * (a - t0), 1), i, w] for a, i, w in x['log']][:12])
    if job == 'swing': o.update(foot_beyond_stop_mm=gap(x, good), foot_off_plan_mm=gap(x, free))
    else: o.update(sunk_mm=float(z[0] - z.min()), below_plan_mm=float(max(0., low - z.min())), below_stop_mm=float(max(0., 1e3 * good['body.z'].min() - z.min())), rose_mm=float(z.max() - z[0]))
    o['others_moved_mrad'] = [1e3 * float(max(0., x[f'j{i}.q'].max() - max(good[f'j{i}.q'].max(), free[f'j{i}.q'].max()), min(good[f'j{i}.q'].min(), free[f'j{i}.q'].min()) - x[f'j{i}.q'].min())) for i in range(3)]; return o


def leg(a, list_=None, note=print):
    """One leg: the run up, the undisturbed run, the planned stop, every fault -> rows."""
    stream, unit, only = a; job, t0 = moment(stream, unit); t = time.time(); rows = []; J = R.JOBS[job]; end = t0 + (AFTER if job != 'swing' else .5)
    with R.Rig(J, R.machines((stream, unit)), h=STEP, tape=False) as g:
        while g.t < t0 - 1e-9: g.step()
        if g.board.first is not None: return [dict(leg=unit, job=job, t=t0, case='run up', outcome='spoiled', log=[list(map(str, x)) for x in g.board.log if x[2] != 'started'])]
        free = child(g, lambda r: None, end); stops = {}
        for s in dict.fromkeys(x[2] for x in only): stops[s] = child(g, lambda r: (r.choose(s), setattr(r, 'stop_at', t0)), end)
        base = dict(leg=unit, stream=stream, job=job, t=t0); rows.append(dict(base, case='undisturbed', stop='', joint=None, **score(free, free, free, job, t0))); rows += [dict(base, case='planned stop', stop=s, joint=None, **score(x, stops['as the joint'] if 'as the joint' in stops else x, free, job, t0)) for s, x in stops.items()]
        for name, joint, s in only:
            c = CASES[name]; fs = [replace(f, joint=joint) for f in play.aim(c, play.Strike(3 * unit + joint, job, '', t0), stream)]; ask = not math.isnan(c.ask_stop)
            def go(r): r.choose(s); [r.strike(f) for f in fs]; r.stop_at = t0 + c.ask_stop if ask else None
            x = child(g, go, end); rows.append(dict(base, case=name, stop=s, joint=joint if name in EACH else None, values=[f.value for f in fs], **score(x, stops[s], free, job, t0)))
    note(f'leg {unit} {job} at {t0}: {len(rows)} runs, {time.time() - t:.0f} s', flush=True) if note else None; return rows


STEP = 1e-4                                                           # s. test_wholeleg compares it with 50 us


def state_of():
    files = [*sorted(HERE.glob('*.py')), HERE / 'leg.c', *sorted(p for p in native.HERE.rglob('*') if p.suffix in ('.py', '.cpp', '.c', '.rs', '.patch') and 'results' not in p.parts)]
    return {str(p.relative_to(native.TOP)): hashlib.sha256(p.read_bytes()).hexdigest()[:16] for p in files}


def tidy(x):
    if isinstance(x, float): return None if not math.isfinite(x) else float(f'{x:.5g}')
    if isinstance(x, dict): return {k: tidy(v) for k, v in x.items()}
    return [tidy(v) for v in x] if isinstance(x, (list, tuple)) else x.item() if isinstance(x, np.generic) else x


def save(name, rows, **more):
    OUT.mkdir(exist_ok=True); d = dict(what='one leg of three joints, studies/wholeleg', label='level 1: vendor control source executed with our additions; everything else our simulation', made_utc=time.strftime('%Y-%m-%d %H:%M', time.gmtime()), joint_ready=(native.TOP / 'build/JOINT_READY').exists(), step_s=STEP, files=state_of(), **more, rows=tidy(rows)); (OUT / f'{name}.json').write_text(json.dumps(d, indent=None, separators=(',', ':')).replace('{"leg"', '\n{"leg"') + '\n'); print('saved', name, len(rows))


def well(a):
    """A leg with nothing broken does its job: is it stopped, and how near does it come to the watcher's limits?"""
    stream, unit, job, drop = a; J = R.JOBS[job]; ms = R.machines((stream, unit)) if unit is not None else R.machines()
    if drop: land = R.T0 + math.sqrt(2 * drop / B.G); J = replace(J, lift=drop, lands_at=land, moves=R.moves((land, .35, .50))); ms[0]['board']['off'] = ('motion',)      # motion limits off, to see how far a landing goes
    r = None
    try: r = R.run(J, ms, end=J.end + .15, h=STEP, tape=False)
    except (B.Fell, RuntimeError) as e: return [dict(leg=unit, job=job, drop_mm=1e3 * drop, stopped=True, why='error: ' + str(e)[-150:], seconds=J.end)]
    T, log = r.trace, [x for x in r.log if x[2] != 'started']; seen = np.array(r.board.seen()); late = T['t'] > .15
    return [dict(leg=unit, job=job, drop_mm=1e3 * drop, stopped=bool(log), why=log[0][2] if log else None, seconds=r.steps * STEP, fell=r.fell is not None, most_track=seen[:, 0].max(), most_fast=seen[:, 1].max(), most_cross=seen[:, 3].max(), tilt_deg=float(np.degrees(np.abs(T['body.tilt']).max())), floor_n=float(T['floor'].max()), gear_nm=[float(np.abs(T[f'j{i}.gear'][late]).max()) for i in range(3)], peak_a=[float(T[f'j{i}.peak_a'].max()) for i in range(3)], peak_v=r.peak_v,
                 off_plan_mrad=[float(1e3 * np.abs(T[f'j{i}.q'] - T[f'j{i}.plan'])[late].max()) for i in range(3)], hold_nm=[float(T[f'j{i}.gear'][-1]) for i in range(3)], unexplained=max(abs(r.audit['link']), abs(r.audit['hand_over']), *(abs(x) for x in r.audit['drive'])) / r.audit['moved'])]


def share_of(x, i, n): return x[i * len(x) // n:(i + 1) * len(x) // n]      # neighbours in the list share their way of stopping, so each part needs few planned stops
PARTS = 7
def parts(kind, stream, first=0, n=4, jobs=4):
    """Many legs through bit(), each part in a process of its own, for bin/heavy. A part that is there already is not run again, so a stopped job goes on where it was."""
    first, n = int(first), int(n); us = range(first, first + n); xs = [(kind, stream, u, d, 0) for d in (1, 5, 10, 20, 30, 50) for u in us] if kind == 'drop' else [(kind, stream, u, i, k) for k in [PARTS if kind == 'fault' else 2] for i in range(k) for u in us]
    with mp.Pool(int(jobs), maxtasksperchild=1) as p: [p.apply_async(bit, x, error_callback=lambda e, x=x: print('part failed', x, repr(e), flush=True)) for x in xs]; p.close(); p.join()
    print('missing', [x for x in xs if not (BITS / f'{x[0]}-{x[1]}-{x[2]}-{x[3]}of{x[4]}.json').exists()])


BITS = B.WORK / os.environ.get('LEG_BITS', 'bits')              # a new folder for each round, so nothing old is overwritten
def bit(kind, stream, unit, i=0, n=1):
    """A part that fits into about a minute, for bin/light: every n-th try of one leg, one healthy leg's jobs, or one landing from i mm. gather() joins them."""
    unit, i, n = int(unit), int(i), int(n); f = BITS / f'{kind}-{stream}-{unit}-{i}of{n}.json'
    if f.exists(): return
    rows = leg((stream, unit, share_of(tries(), i, n)), None) if kind == 'fault' else well((stream, unit, 'step down', 1e-3 * i)) if kind == 'drop' else [r for j in list(R.JOBS)[i::n] for r in well((stream, unit, j, 0.))]; BITS.mkdir(parents=True, exist_ok=True); t = f.with_suffix(f'.{os.getpid()}'); t.write_text(json.dumps(dict(files=state_of(), rows=tidy(rows)))); t.rename(f)
def gather(kind, stream, name=None):
    """Joins the parts. They must all come from the same files as now."""
    now = state_of(); rows, bad, joint = [], [], set()
    for f in sorted(BITS.glob(f'{kind}-{stream}-*.json')): d = json.loads(f.read_text()); rows += d['rows']; mine = lambda x: {k: v for k, v in x.items() if 'wholeleg' in k}; bad += [f.name] if mine(d['files']) != mine(now) else []; joint.add(hashlib.sha256(json.dumps(d['files'], sort_keys=True).encode()).hexdigest()[:12])
    if bad: raise SystemExit(f'made by other versions of the files: {bad}')
    seen = {}; [seen.setdefault((r['leg'], r['job'], r.get('drop_mm'), r.get('case'), r.get('joint'), r.get('stop')), r) for r in rows]; save(name or f'{kind}-{stream}', sorted(seen.values(), key=lambda r: r['leg']), stream=stream, legs=len({r['leg'] for r in rows}), versions_of_the_joint=len(joint))




def load(name): return json.loads((OUT / f'{name}.json').read_text())
def ended(r):
    """'tipping': not down yet when the run ended, but the centre of mass is on its way past heel or toe, or the lean still grows by over half a degree in half a second."""
    if r['fell'] or (r['error'] and r.get('sunk_mm', 0) > 100): return 'fell'
    if r['error']: return 'error'
    return 'stands' if R.FOOT[0] < r['reach_mm'] < R.FOOT[1] and (r['still'] or r['drift_deg'] < .5) else 'tipping'
def mid(x, d=0): x = sorted(v for v in x if v is not None); return '-' if not x else f'{np.median(x):.{d}f} / {x[-1]:.{d}f}'
def least(bad, n): return 100 * float(beta.ppf(.95, bad + 1, n - bad)) if bad < n else 100.      # exact: the share of legs that is at most bad, 95 % sure
NICE = {'drive program frozen': 'Drive program frozen', 'strong wrong voltage': 'Strong wrong voltage', 'motor angle sensor slipped': 'Motor angle sensor slipped', 'gear slips': 'Gear slips', 'brake does not grip': 'Brake does not grip, then a planned stop', 'strong wrong voltage, output stage ignores off': 'Strong wrong voltage, stage ignores off', 'robot computer silent': 'Robot computer silent', 'battery lost': 'Battery lost', 'planned stop': 'Planned stop, nothing broken'}
SAY = {'as the joint': 'Faulty joint brakes, 10 ms later the branch is cut and all brake', 'never cut': 'Only the faulty joint brakes, the others keep balance', 'all brakes, never cut': 'One wire closes all three brakes', 'let go': 'No brake, only switched off'}


def table(name='fault-confirmation', sound='well-confirmation'):
    """The tables of topics/WHOLELEG.md, from the stored results only -> {marker: text}."""
    R_ = load(name)['rows']; up = [r for r in R_ if r['job'] != 'swing' and r['case'] != 'run up']; out = {}; J = B.JOINTS; legs = lambda x: len({r['leg'] for r in x}); say = lambda x: [str(sum(ended(r) == k for r in x)) for k in ('stands', 'tipping', 'fell')]
    t = ['| Fault | Joint | Legs | Stands | Still tipping after 3 s | Fell | Hip sinks, mm | Body leans, degrees |', '|---|---|---:|---:|---:|---:|---:|---:|']
    for c in ('planned stop', *EACH, *WHOLE):
        for j in range(3) if c in EACH else (None,):
            x = [r for r in up if r['case'] == c and r['joint'] == j and r['stop'] == 'as the joint']; ok = [r for r in x if ended(r) != 'fell']; t.append(f"| {NICE[c]} | {'all' if j is None else J[j]} | {legs(x)} | " + ' | '.join(say(x)) + f" | {mid(r['below_stop_mm'] for r in ok) if c != 'planned stop' else mid(r['below_plan_mm'] for r in ok)} | {mid(abs(r['end_tilt_deg']) for r in ok)} |")
    out['faults'] = '\n'.join(t); t = ['| How it stops | Joint that failed | Runs | Stands | Still tipping after 3 s | Fell | Hip sinks, mm | Body leans, degrees | Closest to the edge of the foot, mm (middle / worst) |', '|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for s in ('as the joint', *WAYS, 'let go'):
        for j in range(3):
            x = [r for r in up if r['case'] in (SHORT if s != 'let go' else SHORT[:1]) and r['joint'] == j and r['stop'] == s]; ok = [r for r in x if ended(r) != 'fell']; edge = sorted(r['edge_mm'] for r in ok); t.append(f"| {SAY[s]} | {J[j]} | {len(x)} | " + ' | '.join(say(x)) + f" | {mid(r['below_stop_mm'] for r in ok)} | {mid(abs(r['end_tilt_deg']) for r in ok)} | " + (f'{np.median(edge):.0f} / {edge[0]:.0f}' if edge else '-') + ' |')
    out['stops'] = '\n'.join(t); sw = [r for r in R_ if r['job'] == 'swing' and r['case'] in (*EACH, *WHOLE) and r['stop'] == 'as the joint']; t = ['| Fault while the leg swings | Runs | Foot past a planned stop, mm |', '|---|---:|---:|']
    for c in (*EACH, *WHOLE): x = [r for r in sw if r['case'] == c]; t.append(f"| {NICE[c]} | {len(x)} | {mid(r['foot_beyond_stop_mm'] for r in x)} |")
    out['swing'] = '\n'.join(t); H = load(sound)['rows']; t = ['| Healthy job | Legs | Stopped | Fell | Hardest gear load, N\u00b7m | Highest current, A | Largest lean, degrees |', '|---|---:|---:|---:|---:|---:|---:|']
    for j in R.JOBS: x = [r for r in H if r['job'] == j]; y = [r for r in x if 'gear_nm' in r]; t.append(f"| {j} | {legs(x)} | {sum(r['stopped'] for r in x)} | {sum(bool(r.get('fell')) for r in x)} | {mid(max(r['gear_nm']) for r in y)} | {mid(max(r['peak_a']) for r in y)} | {mid((r['tilt_deg'] for r in y), 1)} |")
    out['healthy'] = '\n'.join(t); return out


def fill(text, t):
    """The page with the text between <!-- name --> and the next <!-- end --> replaced by table `name`. Every table must have its place."""
    for k, v in t.items():
        a = text.index(f'<!-- {k} -->') + len(f'<!-- {k} -->'); b = text.index('<!-- end -->', a); text = text[:a] + '\n' + v + '\n' + text[b:]
    return text
def page(): p = native.TOP.parents[1] / 'docs/independent-commercial/topics/WHOLELEG.md'; p.write_text(fill(p.read_text(), table()))
def show(*a): [print(f'<!-- {k} -->\n{v}\n<!-- end -->\n') for k, v in table(*a).items()]


if __name__ == '__main__': globals()[sys.argv[1]](*sys.argv[2:])
