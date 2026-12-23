"""Strikes one Case in one run of ../core.py. Nothing in core.py is changed: faults that sit BETWEEN parts are put around them here. SPDX-License-Identifier: MIT

What stands around a part passes everything on untouched until its fault begins (test: bit for bit the same as without). A part's own way of doing a fault wins; only what it refuses is done here."""
import copy, math, types, zlib
from dataclasses import dataclass, replace
import numpy as np
from .. import core, outside
from ..outside import data
from ..parts import NAN, DriveOut
from ...bench import bm
from . import layers, level1, scoring, work
LOST_MM = 60.                                                      # a healthy run further than this from its plan did not do its work. OUR CHOICE
AFTER, FROM, LAST, SETTLE = .45, .2, .05, .3                                   # s watched after the fault; strikes begin this long after power-up, end this long before the job's end
TAKES = {'crash', 'lead_cut', 'battery_lost'}                              # faults that end the drive's output by themselves


class Around:
    """Passes on every attribute of the part inside. KINDS here are done around it."""
    OWN = ()
    def __init__(self, inner, *a): self.inner = inner; self.on = {}; self.set_up(*a)
    def set_up(self, *a): pass
    def __getattr__(self, n):
        if n == 'inner': raise AttributeError(n)
        return getattr(self.inner, n)
    def inject(self, kind, on=True, value=0.):
        try: return self.inner.inject(kind, on, value)
        except KeyError:
            if kind not in self.OWN: raise
        if on: self.on[kind] = value; self.begin(kind, value)
        else: self.on.pop(kind, None)
    def begin(self, kind, value): pass


class Drive(Around):
    lead_on = property(lambda s: 'lead_cut' not in s.on and s.inner.lead_on)
    OWN = ('health_stuck', 'health_broken', 'stop_broken', 'stop_stuck', 'reset_broken', 'mute', 'reply_stuck', 'order_misread', 'lead_cut', 'gear_slip', 'gear_broken')
    def set_up(self, m): g = m['joint']['gear']; self.N, self.K = g['ratio'], g['k_nm_rad']; self.slid = 0.; self.edge = -1.; self.last = None
    def command(self, t, c): self.inner.command(t, dict(c, pos_rad=c['pos_rad'] + self.on['order_misread']) if 'order_misread' in self.on and 'pos_rad' in c else c)
    def report(self):
        r = self.inner.report()
        if 'mute' in self.on: return None
        if 'reply_stuck' in self.on: return r and self.last and replace(self.last)
        if r is not None: self.last = replace(r)
        return r
    def advance(self, t_end, x):
        o = self.on
        if o:
            if 'stop_broken' in o: x = replace(x, stop_open=True)
            if 'stop_stuck' in o: x = replace(x, stop_open=False)
            if 'reset_broken' in o: x = replace(x, reset=False)
            if 'lead_cut' in o: x = replace(x, lead=False)
            if 'gear_broken' in o: s = self.inner.truth(); x = replace(x, q=s['rotor_rad'] / self.N, qd=s['rotor_rad_s'] / self.N)      # the motor side turns alone
            elif self.slid or 'gear_slip' in o: x = replace(x, q=x.q + self.slid)
        y = self.inner.advance(t_end, x)
        if not o: self.edge = y.edge_t; return y
        g = y.gear_nm
        if 'gear_broken' in o: g = 0.
        elif 'gear_slip' in o and abs(g) > o['gear_slip']: over = abs(g) - o['gear_slip']; self.slid += math.copysign(over / self.K, g); g = math.copysign(o['gear_slip'], g)      # slides until the spring carries just the limit
        edge = t_end if 'health_stuck' in o else self.edge if 'health_broken' in o else y.edge_t; return DriveOut(g, y.branch_a, y.cap_v, edge)


class Supply(Around):
    OWN = ('battery_lost', 'sag')
    def begin(self, kind, value):
        if kind == 'sag':
            s = self.inner
            if not hasattr(s, 'E'): raise KeyError('this supply has no battery voltage E')
            s.E = value
            if hasattr(s, 'p'): s.p[0] = s.E                       # outside/supply.py hands its numbers to part.c in p
    def solve(self, t, h, drives, lines):
        return self.inner.solve(t, h, drives, replace(lines, contactor=False) if 'battery_lost' in self.on else lines)


class Sensor(Around):
    OWN = ('noise',)
    def set_up(self, seed): self.r = np.random.default_rng([seed, 78]); self.was = None
    def read(self, t):
        a = self.inner.read(t)
        if 'noise' not in self.on or a is None: return a
        if self.was is None or a[0] != self.was[0]: self.was = (a[0], a[1] + self.on['noise'] * self.r.standard_normal())      # one draw a sample
        return self.was


class Board(Around):
    OWN = ('lines_stuck',); held = None
    def step(self, h, x):
        if 'lines_stuck' in self.on and self.held: return self.held
        a = self.inner.step(h, x); self.held = copy.deepcopy(a); return a


class Bus(Around):
    """Between the robot computer and everybody who listens."""
    OWN = ('lost', 'late', 'repeat', 'wrong', 'drift')
    def set_up(self, ratios): self.N = ratios; self.r = np.random.default_rng(79); self.last = []
    def orders(self, t, said, angles):
        out = self.inner.orders(t, said, angles); o = self.on
        if out and 'repeat' in o and self.last: out = [(i, at, dict(c)) for (i, at, _), (_, _, c) in zip(out, self.last)]
        elif out: self.last = out
        if 'wrong' in o: out = [(i, at, dict(c, pos_rad=c['pos_rad'] + self.N[i] * o['wrong'], joint_rad=c['joint_rad'] + o['wrong'])) for i, at, c in out]
        if 'drift' in o and out: v = o['drift']; self.since = getattr(self, 'since', t); d = v * (t - self.since); out = [(i, at, dict(c, pos_rad=c['pos_rad'] + self.N[i] * d, vel_rad_s=c['vel_rad_s'] + self.N[i] * v, joint_rad=c['joint_rad'] + d, joint_rad_s=c['joint_rad_s'] + v)) for i, at, c in out]      # position and speed agree with each other, as a planner's would
        if 'late' in o: out = [(i, at + o['late'], c) for i, at, c in out]
        if 'lost' in o and out and self.r.random() < o['lost']: out = []
        return out


class Near:
    """What the neighbours on the branch do, in W. A fault may take it over."""
    def __init__(self, base=None): self.base = base or (lambda t: 12.); self.now = None
    def __call__(self, t): return self.base(t) if self.now is None else self.now
    def inject(self, kind, on=True, value=0.):
        if kind != 'power': raise KeyError(kind)
        self.now = value if on else None


class Rig(core.Rig):
    """core.Rig with the parts above around its parts, and faults on the bus and at the neighbours."""
    def __init__(self, job, machines, drive=level1.image, faults=(), near=None, parts=None, **k):
        near = Near(near); o = {**outside.build(machines, near), **(parts or {})}; mine = [f for f in faults if f.part in ('bus', 'neighbour')]
        w = dict(supply=Supply(o['supply']), board=Board(o['board']), brakes=o['brakes'], angles=[Sensor(a, m['seed']) for a, m in zip(o['angles'], machines)], forces=[Sensor(a, m['seed'] + 1) for a, m in zip(o['forces'], machines)])
        for f in faults:
            if f.part not in ('drive', 'brake', 'angle', 'force', 'supply', 'board', 'host', 'bus', 'neighbour'): raise KeyError(f'no part called {f.part}')
        super().__init__(job, machines=machines, drive=lambda m: Drive(drive(m), m), faults=[f for f in faults if f not in mine], neighbour_w=near, parts=w, **k)
        self.faults = list(faults); self.host = Bus(self.host, [m['joint']['gear']['ratio'] for m in machines]); part = dict(bus=self.host, neighbour=near)
        for f in mine:
            self.events.append((f.t, 3, lambda f=f: part[f.part].inject(f.kind, True, f.value)))
            if math.isfinite(f.until): self.events.append((f.until, 3, lambda f=f: part[f.part].inject(f.kind, False, f.value)))
        self.events.sort(key=lambda e: e[:2])


def run(job, machines, end=None, settle=0., **k):
    """settle: go on at least this long after the board first acted, so that a late stop can be judged too."""
    with Rig(job, machines, **k) as r:
        try: a = r.run(end)
        except RuntimeError as e: e.rig = r; raise
        if settle and a.stopped_t is not None and a.stopped_t + settle > r.t: a = r.run(a.stopped_t + settle)
        return a


@dataclass(frozen=True)
class Strike:
    """Where and when faults hit machine `unit`. The same for every fault and every drive, so that they can be compared."""
    unit: int; job: str; state: str; t: float


def begins(job):
    """First moment for a fault: 0.15 s before the first move or push. The longer wait before it belongs to the simulator's start, not to the work."""
    j = work.JOBS[job]; return max(FROM, min([t for t, _, to in j.moves[0]] + [t for t, _, _ in j.push], default=FROM) - .15)


def strikes(stream, n):
    """n machines, one moment each. All jobs are laid end to end and cut into n equal parts; each machine gets one part and a random moment in it. So holding, slow and fast all come up as often as they last."""
    g = np.random.default_rng([bm.SEEDS[stream], zlib.crc32(b'joint strikes'), n]); span = [(j, work.JOBS[j].end - LAST - begins(j)) for j in work.WORK]; total = sum(s for _, s in span); out = []; states = list(work.STATES); turn = g.permutation(n)
    for i, k in enumerate(g.permutation(n)):
        x = (k + g.random()) / n * total
        for j, s in span:
            if x <= s: break
            x -= s
        out.append(Strike(i, j, states[turn[i] % len(states)], round(float(begins(j) + min(x, s)), 7)))
    return out


def mixed(stream, n, of=16):
    """n of the `of` strikes of the big table, in turn one still, one slow and one fast by the PLAN's speed. For level 0, where only a few are affordable: the first draw of three happened to hold still each time and compared no motion at all."""
    s = strikes(stream, of); v = lambda x: abs(work.JOBS[x.job].plan(0, x.t)[1]); kinds = [[x for x in s if v(x) > 1.5], [x for x in s if .1 <= v(x) <= 1.5], [x for x in s if v(x) < .1]]; out = []
    while len(out) < n and any(kinds): out += [k.pop(0) for k in kinds if k]
    return out[:n]


def moving(stream, n, of=32):
    """The first n strikes that hit a joint in motion by its plan. For comparing layers: two of the three machines first used for that stood still."""
    return [s for s in strikes(stream, of) if abs(work.JOBS[s.job].plan(0, s.t)[1]) > .1][:n]


def few(stream, n):
    """For level 0: n of the big table, one still, one slow, one fast, and one more machine at the worst moment."""
    a = mixed(stream, n); return a + [next(s for s in fastest(stream, 16) if s.unit not in {x.unit for x in a})]


def fastest(stream, n):
    """The same n machines and states as strikes(), all struck at the top speed of the fastest lowering: the worst moment we know, because a joint that is let go already falls."""
    return [replace(s, job='fast down', t=work.T0 + .15) for s in strikes(stream, n)]


def machine(stream, unit, state='as built', conf=None): return work.state(data.heavy((stream, unit), conf=conf), state)


def without(name, m, drive):
    """One layer taken away -> (machine, drive, faults that are there all the time)."""
    o = layers.OFF[name]; m = copy.deepcopy(m); m['board'] = {**m.get('board', {}), **o.get('board', {})}; k = o.get('drive'); return m, (lambda x: drive(x, **k)) if k else drive, o.get('broken', [])


def aim(case, strike, stream):
    """The Faults of a case with this machine's values and time."""
    g = np.random.default_rng([bm.SEEDS[stream], strike.unit, zlib.crc32(case.name.encode())]); out = []
    for f, s in case.faults:
        v = f.value
        if s: v = float(g.integers(int(s.lo), int(s.hi) + 1)) if s.whole else float(g.uniform(s.lo, s.hi)); v *= (-1. if s.either and g.random() < .5 else 1.)
        t = strike.t if math.isnan(case.at) else case.at; out.append(replace(f, name=case.name, t=t + f.t, value=v, until=t + f.until))
    return out


class Bay:
    """One machine at its moment: the undisturbed run and the planned stops are made once and serve every fault."""
    def __init__(self, stream, strike, drive=level1.image, conf=None, off='nothing'):
        self.s, self.stream = strike, stream; self.m, self.drive, self.always = without(off, machine(stream, strike.unit, strike.state, conf), drive); self.near = work.NEAR.get(strike.state); self.kept = {}
    def go(self, faults=(), **k): return run(work.JOBS[self.s.job], [copy.deepcopy(self.m)], end=self.s.t + AFTER, drive=self.drive, near=self.near, settle=SETTLE, faults=[*self.always, *faults], **k)
    def free(self): return self.kept.get('free') or self.kept.__setitem__('free', self.go()) or self.kept['free']
    def stop(self, t): return self.kept.get(t) or self.kept.__setitem__(t, self.go(stop_at=t)) or self.kept[t]

    def play(self, case, **k):
        """One row. The order of the tries matters: a fault that cannot be done is 'not tested', a run that breaks down is 'error', and neither ever counts as good."""
        s = self.s if math.isnan(case.at) else replace(self.s, t=case.at); row = dict(case=case.name, group=case.group, machine=s.unit, job=s.job, state=s.state, t=s.t, values=[]); fs = aim(case, s, self.stream); row['values'] = [f.value for f in fs]; ask = 0. if math.isnan(case.ask_stop) else case.ask_stop; asked = not math.isnan(case.ask_stop)
        free, good = self.free(), self.stop(s.t + ask); T = free.trace; v = float(np.interp(s.t, T['t'], T['j0.qd'])); row.update(speed=v, phase='still' if abs(v) < .1 else 'slow' if abs(v) < 1.5 else 'fast')
        if free.stopped_t is not None: return dict(row, outcome='spoiled', why='the undisturbed run was stopped: ' + str([w for _, _, w in free.log][1:2]))
        if case.before: k = dict(k, stand=[q - fs[0].value for q in work.JOBS[s.job].q0])
        try: r = self.go(faults=fs, **(dict(stop_at=s.t + ask) if asked else {}), **k)
        except KeyError as e: return dict(row, outcome='not tested', why=str(e))
        except RuntimeError as e:      # the motor model gives up, mostly when a falling joint spins the motor far too fast. What the hand did until then is a lower limit
            w = getattr(e, 'rig', None); row['why'] = str(e)[-200:]
            if w is None or w.t < s.t + .01: return dict(row, outcome='error')
            r = types.SimpleNamespace(trace=w.trace.table(), log=w.board.log, stopped_t=w.board.first, machines=w.m, peak_v=getattr(w.supply, 'top', NAN), job=w.job, t_fault=s.t, recorder=w.rec, codes=w.drives[0].codes); row['until_ms'] = 1e3 * (w.t - s.t)
        if not np.isfinite(r.trace['j0.q']).all(): return dict(row, outcome='error', why='the run gave numbers that are not finite')
        z = scoring.score(r, good, t0=s.t); did = scoring.new(scoring.acts(r, s.t, any(f.kind in TAKES for f in fs)), scoring.acts(good, s.t) if asked else []); R = r.trace; k = (R['t'] >= s.t) & (R['t'] <= T['t'][-1]); mm = 1e3 * self.m['load']['hand_m']; off = mm * float(np.abs(R['j0.q'][k] - np.interp(R['t'][k], T['t'], T['j0.q'])).max()); rec = r.recorder.rows(); seen = [a for a in did if a[1] != 'fault itself'] or did
        # a fault that harms nothing until somebody sees it: the hand went on with its plan, and all of that would count as 'beyond a healthy stop'. So the wrong part is counted from the moment of the first action
        wrong = z['beyond_healthy_mm']; ta = s.t + 1e-3 * seen[0][0] if seen else None
        if seen and not asked and seen[0][0] > 5. and 'why' not in row:
            early = (R['t'] >= s.t) & (R['t'] <= ta); before = mm * float(np.abs(R['j0.q'][early] - np.interp(R['t'][early], T['t'], T['j0.q'])).max(initial=0.)); row['off_before_mm'] = before
            if before < scoring.SEEN_MM and ta < s.t + AFTER - .01: wrong = scoring.score(r, self.stop(round(ta, 5)), t0=ta)['beyond_healthy_mm']
        how = scoring.outcome(z, did, off, asked) if 'why' not in row else 'not stopped' if z['moved_mm'] > scoring.FELL_MM else 'error'
        if getattr(r, 'audit', None): au = r.audit; row['unexplained_j'] = [au['supply'], au['drive'][0] or 0., au['hand_over'], au['link']]; row['moved_j'] = au['moved']
        return dict(row, outcome=how, first=seen[0][1] if seen else None, first_text=seen[0][2] if seen else None, noticed_ms=seen[0][0] if seen else None, acts=[[round(a, 3), b, c] for a, b, c in did], past_plan_mm=z['past_plan_mm'], moved_mm=z['moved_mm'], beyond_healthy_mm=z['beyond_healthy_mm'] if did or asked or 'why' in row else None, wrong_mm=wrong if did or asked or 'why' in row else None, off_path_mm=off, held=z['held'],
                    push_ended_ms=z['push_ended_ms'], brake_grips_ms=z['brake_grips_ms'], peak_v=r.peak_v, peak_a=float(R['j0.peak_a'].max()), recorded_before_ms=1e3 * (s.t - float(rec[0, 0])) if r.recorder.trigger is not None else None, seconds=float(R['t'][-1]))


def healthy(stream, unit, shift, drive=level1.image, conf=None, off='nothing', **k):
    """One healthy run -> a row for scoring.false_stops()."""
    j = work.JOBS[shift.job]; m = machine(stream, unit, shift.state, conf); row = dict(machine=unit, job=shift.job, state=shift.state)
    m, drive, always = without(off, m, drive)
    try: r = run(j, [m], drive=drive, near=work.NEAR.get(shift.state), faults=always, **k)
    except RuntimeError as e: return dict(row, stopped=True, why='error: ' + str(e)[-200:], seconds=j.end, error=True, done=False)
    T = r.trace; a = scoring.acts(r, 0.); t = T['t'] > .15; e = 1e3 * m['load']['hand_m'] * np.abs(T['j0.q'] - T['j0.plan'])
    a = [x for x in a if x[0] > 1e3 * j.release or x[1] != 'drive watchdog']      # before the first order the drive has nothing to switch
    au = r.audit; part = max(abs(au['supply']), abs(au['drive'][0] or 0.), abs(au['hand_over']), abs(au['link'])) / max(au['moved'], 1e-9)
    return dict(row, stopped=r.stopped_t is not None or bool(a), why=a[0][1] + ': ' + a[0][2] if a else None, at_s=a[0][0] / 1e3 if a else None, seconds=float(T['t'][-1]), active_s=max(0., float(T['t'][-1]) - x) if (x := min([a for a, _, _ in j.moves[0]] + [a for a, _, _ in j.push], default=None)) is not None else 0., off_plan_mm=float(e[t].max()), end_off_mm=float(e[-1]), done=bool(e[t].max() < LOST_MM), peak_a=float(T['j0.peak_a'].max()), peak_v=r.peak_v, unexplained_energy=part)
