"""Runs the holding faults, the handover's safety list, healthy stops and the joint's whole fault list on any way of holding. SPDX-License-Identifier: MIT

    QTIMEOUT=3000 independent/commercial/bin/heavy python3 -B -m independent.commercial.studies.holdarm.study WHAT --stream development --machines 8 --first 0 [--ways 'A;B'] [--part 0/2]
WHAT: hold (faults that break the holding part), window (drive faults inside a handover, old board against new), stops (healthy planned stops), all (every fault of the joint's list), work (healthy work)
Rows are added to results/WHAT-STREAM.jsonl, one a line. A row that is there already is not run again. OUR SIMULATION around the maker's executed drive program."""
import argparse, concurrent.futures as cf, copy, hashlib, json, multiprocessing as mp, sys, time
from dataclasses import replace
from pathlib import Path
import numpy as np, types
from ...joint import native
from ...joint.cases import CASES, level1, play, scoring, work
from ...joint.cases.faults import F, Case, Spread
from ...joint.parts import Fault
from . import hold, parts
HERE = Path(__file__).resolve().parent; OUT = HERE / 'results'; AFTER = .80      # s watched after the fault
FELL_MM = scoring.FELL_MM                                          # 100 mm at the hand, as joint/cases/scoring.py
OLD = 'old board'                                                  # no handover, nothing after the gears
NEW = 'handover only'
PICK = 'second gear with its own brake'
NAMES = {OLD: ('nothing after the gears', False), NEW: ('nothing after the gears', True), **{k: (k, True) for k in parts.WAYS if k != 'nothing after the gears' and not k.startswith('counter')}}
HOLDING = ['brake does not grip', 'brake weak', 'gear slips', 'coupling broken', 'stop board stuck at run', 'frozen, stop board stuck at run', 'frozen, brake does not grip', 'gear slips, joint angle sensor frozen', 'drive supply wire cut, brake weak']
_g = lambda n, *f, ask=play.NAN: Case(n, 'what we added', f, 'studies/holdarm', ask)
ADDED = {c.name: c for c in (_g('second holder does not close', F('board', 'holder_dead'), ask=.05), _g('second holder closes by itself', F('board', 'holder_shut')), _g('spring breaks', F('board', 'spring_breaks')), _g('board and robot computer cannot talk', F('board', 'radio_dead'), ask=.05), _g("robot computer's permission stuck", F('board', 'permit_stuck'), ask=.05),
                             _g('coupling broken, second holder does not close', F('drive', 'gear_broken'), F('board', 'holder_dead')), _g('brake and second holder do not close', F('brake', 'no_grip'), F('board', 'holder_dead'), ask=.05))}
WINDOW = {n: CASES[n].faults for n in ('drive program frozen', 'program frozen at full voltage', 'strong wrong voltage', 'weak wrong voltage', 'motor angle sensor frozen', 'motor angle sensor slipped', 'current limit lost and wild orders', 'one current sensor stuck near its end', 'current sensors read too little', 'drive main loop stuck', 'drive answers nothing', 'robot computer silent')}
WHEN = (.10, .23, .32)                                                  # s after the planned stop: waiting, in the ramp, and (with a brake that does not grip) while the drive keeps the arm. Before 45 ms both boards do the same, and after 45 ms the old board's drive is already off, so its yardstick is the healthy stop
def sha():
    """Hash of the files of joint/ that this program really uses: its modules in memory and its C parts. joint/ is still being worked on beside us."""
    used = {Path(m.__file__) for n, m in sys.modules.items() if '.commercial.joint' in n and getattr(m, '__file__', None)} | {p for p in native.HERE.rglob('*') if p.suffix in ('.cpp', '.c', '.hpp', '.h') and 'results' not in p.parts}; return hashlib.sha256(b''.join(p.read_bytes() for p in sorted(used) if p.name != '__init__.py')).hexdigest()[:12]

mine = lambda: hashlib.sha256(b''.join((HERE / f).read_bytes() for f in ('hold.py', 'parts.py'))).hexdigest()[:12]


def strikes(stream, n, first):
    """Moments drawn as the joint's own table draws them; machines from `first` on, so that a scoring set can be new."""
    return [replace(s, unit=s.unit + first) for s in play.strikes(stream, n)]


class Bay:
    def __init__(self, stream, strike): self.s, self.stream = strike, stream; self.m = play.machine(stream, strike.unit, strike.state); self.near = work.NEAR.get(strike.state); self.kept = {}
    def go(self, name=OLD, faults=(), stop=None, end=None):
        way, hand = NAMES[name]; w = parts.WAYS[way]; return hold.run(work.JOBS[self.s.job], [self.m], end or self.s.t + AFTER, way=w, unit=hold.draw(w, self.stream, self.s.unit), handover=hand, faults=faults, stop_at=stop, near=self.near)
    def old(self, stop=None):
        if stop not in self.kept:                                  # made once for a machine and kept on disk, because pieces of work are short
            f = native.TOP / 'build/holdarm' / f'{self.stream}-{self.s.unit}-{self.s.job}-{self.s.t}-{stop}-{AFTER}-{sha()}.npz'.replace(' ', '_')
            if not f.exists():
                r = self.go(stop=stop); f.parent.mkdir(parents=True, exist_ok=True); q = f.with_name(f'{mp.current_process().pid}.npz'); np.savez_compressed(q, stopped=r.stopped_t is not None and stop is None, **{k: r.trace[k] for k in ('t', 'j0.q')}); q.rename(f)
            z = np.load(f); self.kept[stop] = types.SimpleNamespace(trace=z, spoiled=bool(z['stopped']))
        return self.kept[stop]

    def play(self, name, case):
        """One row. t0: the fault. The healthy planned stop of the OLD board on this machine at the same moment is the yardstick for every way of holding."""
        s = self.s; t0 = s.t if np.isnan(case.at) else case.at; ask = None if np.isnan(case.ask_stop) else t0 + case.ask_stop; row = dict(way=name, case=case.name, group=case.group, machine=s.unit, job=s.job, state=s.state, t=t0)
        fs = play.aim(case, replace(s, t=t0), self.stream); row['values'] = [f.value for f in fs]; free, good = self.old(), self.old(ask if ask else t0); err = None
        if free.spoiled: return dict(row, outcome='spoiled', why='the old board stopped the healthy run')
        try: r = self.go(name, fs, ask); T, log, link, states, told = r.trace, r.log, r.link, r.states, r.told
        except KeyError as e: return dict(row, outcome='not possible', why=str(e))
        except RuntimeError as e:
            w = getattr(e, 'rig', None); err = str(e)[-160:]
            if w is None or w.t < t0 + .01: return dict(row, outcome='error', why=err)
            T, log, link, states, told = w.trace.table(), w.sb.log, w.link, w.sb.state, w.hc.told
        z = measure(T, free.trace, good.trace, t0, log, err); ta = z['seen_ms'] and t0 + 1e-3 * z['seen_ms']; k = (T['t'] >= t0) & (T['t'] <= (ta or t0)); early = 1e3 * parts.HAND * float(np.abs(T['j0.q'][k] - np.interp(T['t'][k], free.trace['t'], free.trace['j0.q'])).max(initial=0.))
        if ask is None and z['seen_ms'] and z['seen_ms'] > 5. and early < 20. and z['beyond_mm'] > 20.:                          # the idea of joint/cases/play.py: the hand was within 20 mm of its plan until somebody noticed, so its way counts from then, and never less than what it was off before
            z2 = measure(T, free.trace, self.old(round(ta, 3)).trace, ta, log, err); row['beyond_from_fault_mm'] = z['beyond_mm']; z['beyond_mm'] = max(early, z2['beyond_mm']); z['outcome'] = z2['outcome'] if z['outcome'] == 'falls' else z['outcome']
        if ask and told is not None and z['outcome'] == 'works on': z['outcome'] = 'held'            # it stands still because the robot computer stopped its plan
        if ask and told is None and z['outcome'] != 'falls': z['outcome'] = 'carries on'            # a stop was ordered and the arm went on with its work: nothing fell, nothing stopped
        return dict(row, why=err, **z, held_by=states[0], holder_peak_nm=link.top, holder_broken='holder' in link.broken, holder_work_j=-link.worked)


def at_rest(t, q, t0):
    """In its last 0.1 s the hand goes no lower and no higher than it had been before. An arm that still rings on its gear passes, one that sinks slowly does not."""
    b = t > t[-1] - .1; a = (t >= t0 - 1e-9) & ~b; mm = 1e3 * parts.HAND; return bool(a.any() and mm * (q[a].min() - q[b].min()) < 1. and mm * (q[b].max() - q[a].max()) < 1.)


def measure(T, free, good, t0, log, err=None):
    """falls: further than FELL_MM beyond a healthy stop, or at the end still going somewhere, or the motor model gave up on a falling arm. works on: nobody noticed and it followed its plan. held: the rest."""
    mm = 1e3 * parts.HAND; t, q = T['t'], T['j0.q']; k = t >= t0 - 1e-9; q0 = float(np.interp(t0, t, q)); g = good['j0.q'][good['t'] >= t0 - 1e-9]; end = t[-1]; b = q[t > end - .1]
    beyond = mm * float(max(0., min(g.min(), q0) - q[k].min(), q[k].max() - max(g.max(), q0))); off = mm * float(np.abs(q[k] - np.interp(t[k], free['t'], free['j0.q'])).max()); swing = mm * float(np.ptp(b))
    x = [(1e3 * (u - t0), w) for u, _, w in log if u >= t0 - 1e-9 and w != 'started']; gates = T['j0.gates'][k] > .5; out = np.nonzero(~gates)[0]
    calm = err is None and at_rest(t, q, t0); how = 'works on' if off < 5. and not x and gates[-1] else 'held' if calm and beyond <= FELL_MM else 'falls'
    return dict(outcome=how, powered=bool(gates[-1]), beyond_mm=beyond, swing_mm=swing, off_path_mm=off, moved_mm=mm * float(np.abs(q[k] - q0).max()), seen_ms=next((m for m, w in x if 'planned' not in w and 'handover: the arm stays' not in w), None), off_ms=1e3 * float(t[k][out[0]] - t0) if len(out) else None, gear_peak_nm=float(np.abs(T['j0.gear'][k]).max()), log=[[round(m, 2), w] for m, w in x][:12])


def window(b, names=(), only=None):
    """A drive fault at three moments of a planned stop. Old board against the handover, the same fault and value."""
    out = []; ts = b.s.t
    for n, w in ([(n, w) for n in WINDOW for w in WHEN] if only is None else [only]):
        f = WINDOW[n]
        if True:
            c = Case(f'{n}, {1e3 * w:.0f} ms into a planned stop', 'inside a handover', f, 'studies/holdarm', -w); fs = play.aim(c, replace(b.s, t=ts + w), b.stream); row = dict(case=n, into_ms=round(1e3 * w), machine=b.s.unit, job=b.s.job, state=b.s.state, t=ts, values=[x.value for x in fs]); free = b.old()
            keeps = w > .3; fs = fs + ([Fault('no_grip', ts - .01, 'brake', 'no_grip')] if keeps else [])
            for name in ((NEW, PICK) if keeps else (NEW,)):
                good = b.old(ts)
                try: r = b.go(name, fs, ts, end=ts + w + .3); T, log, err = r.trace, r.log, None
                except RuntimeError as e: T, log, err = e.rig.trace.table(), e.rig.sb.log, str(e)[-160:]
                m = measure(T, free.trace, good.trace, ts + w, log, err); row[name] = {k: m[k] for k in ('outcome', 'powered', 'beyond_mm', 'moved_mm', 'off_ms', 'seen_ms', 'gear_peak_nm', 'log')}
            out.append(row)
    return out


def stops(b, names):
    """Healthy planned stops: does the handover end well, how long does it take, does the hand go further?"""
    out = []
    for n in names:
        r = b.go(n, stop=b.s.t); m = measure(r.trace, b.old().trace, b.old(b.s.t).trace, b.s.t, r.log); out.append(dict(way=n, machine=b.s.unit, job=b.s.job, state=b.s.state, t=b.s.t, **m, held_by=r.states[0]))
    return out


def healthy(stream, unit, names, job):
    out = []
    for n in names:
        way, hand = NAMES[n]; w = parts.WAYS[way]
        for x in [x for x in work.shifts(unit) if x.job == job]:
            j = work.JOBS[x.job]; r = hold.run(j, [play.machine(stream, unit, x.state)], j.end, way=w, unit=hold.draw(w, stream, unit), handover=hand, near=work.NEAR.get(x.state)); T = r.trace; k = T['t'] > .15
            out.append(dict(way=n, machine=unit, job=x.job, state=x.state, seconds=float(T['t'][-1]), stopped=r.stopped_t is not None, why=[w for _, _, w in r.log if w != 'started'][:3], off_plan_mm=1e3 * parts.HAND * float(np.abs(T['j0.q'] - T['j0.plan'])[k].max()), peak_a=float(T['j0.peak_a'].max())))
    return out


def task(a):
    what, stream, s, names, cases = a
    try:
        if what == 'work': return healthy(stream, s.unit, names, cases)
        b = Bay(stream, s)
        if what == 'window': return window(b, only=cases)
        if what == 'stops': return stops(b, names)
        return [b.play(names[0], (ADDED | CASES)[c]) for c in cases]
    except Exception as e: return [dict(way=names[0] if names else None, machine=s.unit, case=(cases or [None])[0], outcome='error', why=repr(e)[-300:])]


def main():
    p = argparse.ArgumentParser(); p.add_argument('what'); p.add_argument('--stream', default='development'); p.add_argument('--machines', type=int, default=8); p.add_argument('--first', type=int, default=0); p.add_argument('--ways', default=''); p.add_argument('--part', default='0/1'); p.add_argument('--jobs', type=int, default=4); p.add_argument('--tag', default=''); p.add_argument('--cases', default=''); p.add_argument('--seconds', type=float, default=45., help='start no new piece after this long, so that a part stays about a minute')
    a = p.parse_args(); names = [n for n in a.ways.split(';') if n] or list(NAMES); i, n = map(int, a.part.split('/')); bad = set(names) - set(NAMES)
    if bad: sys.exit(f'no such way: {bad}')
    OUT.mkdir(exist_ok=True); f = OUT / f'{a.what}-{a.stream}{a.tag}.jsonl'; stamp = dict(joint=sha(), ours=mine()); done = {tuple(json.loads(l)['key']) for l in f.read_text().splitlines()} if f.exists() else set(); jobs = []
    for s in strikes(a.stream, a.machines, a.first):
        if a.what in ('hold', 'all'):
            cs = [c for c in a.cases.split(';') if c] or ([*HOLDING, *ADDED] if a.what == 'hold' else list(CASES))
            for w in names:
                c = [x for x in cs if (w, s.unit, x, s.t) not in done]
                jobs += [(a.what, a.stream, s, [w], [x]) for x in c]
        elif a.what == 'window': jobs += [(a.what, a.stream, s, None, (x, w)) for k, (x, w) in enumerate((x, w) for x in WINDOW for w in WHEN) if k % 3 == s.unit % 3 and (x, round(1e3 * w), s.unit, s.t) not in done]
        elif a.what == 'stops': jobs += [(a.what, a.stream, s, [w], None) for w in names if (w, s.unit, 0, s.t) not in done]
        elif a.what == 'work': jobs += [(a.what, a.stream, s, [w], x.job) for w in names for x in work.shifts(s.unit)[s.unit % 3::3] if (w, s.unit, x.job, 0) not in done]
        elif (a.what, s.unit, 0) not in done: jobs.append((a.what, a.stream, s, names, None))
    jobs = [j for j in jobs if (j[2].unit + (len(j[4]) if a.what == 'work' else 0)) % n == i]; t = time.time(); print(len(jobs), 'pieces', stamp, flush=True)
    key = lambda r: [r.get('way'), r['machine'], r['case']] if a.what in ('hold', 'all') else [r['case'], r.get('into_ms'), r['machine']] if a.what == 'window' else [r['way'], r['machine'], r.get('job') if a.what == 'work' else 0]
    at = {s.unit: s.t for s in strikes(a.stream, a.machines, a.first)}; short = key; key = lambda r: [*short(r), 0 if a.what == 'work' else at[r['machine']]]      # the moment belongs to the key: joint/ draws other moments when the number of machines changes
    def save(rows):
        with f.open('a') as o: o.write(''.join(json.dumps(dict(key=key(r), **r, **stamp), default=float) + '\n' for r in rows))
    k = 0
    if a.jobs == 1:
        for j in jobs:
            if time.time() - t > a.seconds: break
            save(task(j)); k += 1
    else:
        with cf.ProcessPoolExecutor(a.jobs, mp_context=mp.get_context('fork')) as ex:
            for g in cf.as_completed([ex.submit(task, j) for j in jobs]): save(g.result()); k += 1
    print('left', len(jobs) - k, flush=True)
    print(f'{time.time() - t:.0f} s')


if __name__ == '__main__': main()
