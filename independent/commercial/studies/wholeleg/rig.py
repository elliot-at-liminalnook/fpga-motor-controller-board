"""Three complete joints of joint/ on the leg of body.py, one branch, one pair of stop boards. joint/ is imported, not changed. SPDX-License-Identifier: MIT

    r = run('crouch', machines(('development', 0)), faults=[replace(FAULTS['drive program frozen'], t=.8, joint=1)], stop='shared brake')

VENDOR CONTROL SOURCE EXECUTED with our additions (level 1) in each joint. Everything around it is OUR SIMULATION."""
import copy, math
from dataclasses import dataclass, field, replace
import numpy as np
from ...bench import bm
from ...joint import core
from ...joint.cases import level1, play
from ...joint.host import BUS_S, EVERY, SLOW, Job, Host
from ...joint.outside import boards, data
from . import body as B
T0 = .55; FOOT = (-60., 120.); EDGE = 10.      # mm, heel and toe. EDGE: OUR CHOICE
QUIET_S = .75                                                         # s. A locked leg rocks once in about 2 s and is slow at each end of the swing: 0.1 s took that for rest. As long as the window of study.py drift(), so a run that ends early is judged by the same rule as any other
FLOOR_M = .005                                                       # m. ESTIMATE: a landing meets the floor up to this much higher or lower than the robot computer believes
FELL_M, FELL_RAD, STILL = .20, .6, .05; LOWEST = .06 + .7 * math.cos(.65)      # OUR CHOICE: hip this far under the lowest height any job plans, or body tilted this far, is a fall and ends the run. STILL: rad/s and m/s
SWING_Z = .78                                                        # hip height while the other leg carries the body in a swing; the foot then clears the floor by 40 mm or more (test)


@dataclass
class LegJob(Job):
    """held: the other leg carries the body. free_at: when it lets go. lift: sole above the floor at the start; in a swing the height of the hip. lands_at: when the plan expects the floor."""
    held: bool = False; free_at: float = math.inf; lift: float = 0.; lands_at: float = math.inf
    def standing(self, t): return 1. if not self.held else min(1., max(0., t - self.lands_at) / .03)      # share of the body the robot computer expects on this foot
    def falling(self, t): return self.held and self.free_at <= t < self.lands_at


def fold(a): return [-a, 2 * a, -a]                                  # hip above ankle, sole flat
def moves(*m): return [[(t, d, fold(a)[i]) for t, d, a in m] for i in range(3)]
DROP = .02                                                           # m the body falls in a step down. Touchdown at 0.63 m/s, by hand sqrt(2 g h)
LAND = T0 + math.sqrt(2 * DROP / B.G)
JOBS = {'stand': LegJob('stand', fold(.5), moves(), end=1.0),
        'crouch': LegJob('crouch', fold(.35), moves((T0, .8, .65)), end=1.45),                      # 101 mm down in 0.8 s
        'step down': LegJob('step down', fold(.35), moves((LAND, .35, .50)), end=1.15, held=True, free_at=T0, lift=DROP, lands_at=LAND),
        'swing': LegJob('swing', [.35, .7, -.35], [[(T0, .4, -.55)], [(T0, .2, 1.2), (T0 + .2, .25, .5)], [(T0, .4, .05)]], end=1.1, held=True, lift=SWING_Z)}


class Tilt:
    """The body's tilt sensor: a new reading every 2 ms, handed out one reading late. ESTIMATES: 1 mrad rms, and a fixed error of up to 5 mrad."""
    def __init__(self, seed): self.r = np.random.default_rng([seed, 0x71]); self.off = float(self.r.uniform(-5e-3, 5e-3)); self.k = 0; self.new = self.old = 0.
    def sample(self, t, tilt):
        if t >= self.k * 2e-3 - 1e-9: self.k += 1; self.old = self.new; self.new = tilt + self.off + 1e-3 * self.r.standard_normal()


BALANCE = dict(ankle=1.5, ankle_d=.3, ankle_s=.3, hip=.8, hip_d=0., hip_s=.2, most=.12); SMOOTH_S = .03      # share of a lean that the order takes back at once, per rad/s of leaning speed (s), and per second; most: rad. The leaning speed is smoothed over SMOOTH_S
class LegHost(Host):
    """joint/host.py with two sums of its own. The torque it asks for in advance is that of a leg, the nominal one. And while the foot carries the body it keeps its balance: from the tilt sensor and the joint angles
    it works out how far the centre of mass is off its planned place over the foot, and leans the ankle and turns the hip against that. Any legged robot needs this; ours is the simplest that stands. After a stop it goes on with the joints that still work."""
    def __init__(self, job, machines, nominal, shape, tilt): super().__init__(job, machines, nominal); self.shape = shape; self.rotor = nominal[0]['joint']['motor']['rotor_j']; self.tilt = tilt; self.sum = [0., 0.]; self.lean = 0.; self.low = None; self.rate = [0., 0.]
    def over(self, tilt, q): z = B.pose(self.shape, tilt, q); return (z['cx'] - z['sole_x']) / (z['cz'] - z['sole_z'])      # lean of the centre of mass from the middle of the sole's joint, rad
    def balance(self, t, q, angles):
        if self.job.standing(t) < 1 or t < .06 or any(a is None for a in angles): return 0., 0.
        tilt = self.tilt.old; self.lean = e = self.over(tilt, [a[1] for a in angles]) - self.over(-sum(q), q); b, m = BALANCE, BALANCE['most']; cap = lambda x: max(-m, min(m, x))
        self.low = [e, tilt] if self.low is None else self.low; self.rate = [(x - y) / SMOOTH_S for x, y in zip((e, tilt), self.low)]; self.low = [y + r * EVERY for y, r in zip(self.low, self.rate)]
        self.sum = [cap(self.sum[0] + b['ankle_s'] * e * EVERY), cap(self.sum[1] + b['hip_s'] * tilt * EVERY)]; return cap(b['ankle'] * e + b['ankle_d'] * self.rate[0] + self.sum[0]), cap(b['hip'] * tilt + b['hip_d'] * self.rate[1] + self.sum[1])
    def ahead(self, t, q, a):
        s = self.job.standing(t); f = np.zeros(3)
        if s < 1: f = f + (1 - s) * B.needed(self.shape, q, a, False, 0. if self.job.falling(t) else 1.)
        if s > 0: f = f + s * B.needed(self.shape, q, a, True)
        return f + self.rotor * np.square(self.N) * a
    def orders(self, t, reports, angles):
        if t < self.k * EVERY - 1e-9: return []
        self.k += 1; n = range(len(self.N))
        if self.silent: return []
        if self.told is not None and self.halt is None: self.halt = [self.job.plan(i, t)[:2] for i in n]; self.at = t
        for i in n:
            if self.zero[i] is None and reports[i] is not None and angles[i] is not None: self.zero[i] = math.tau * round((reports[i].pos_rad - self.N[i] * angles[i][1]) / math.tau)
        if self.halt is None: x = [self.job.plan(i, t) for i in n]
        else:
            x = []
            for q0, v0 in self.halt: s = min(t - self.at, abs(v0) / SLOW); d = math.copysign(SLOW, v0); x.append((q0 + v0 * s - .5 * d * s * s, v0 - d * s, 0.))
        f = self.ahead(t, [y[0] for y in x], np.array([y[2] for y in x])); a, b = self.balance(t, [y[0] for y in x], angles); x[0], x[2] = (x[0][0] + b, *x[0][1:]), (x[2][0] + a, *x[2][1:])
        return [(i, t + BUS_S, dict(mode='position', pos_rad=q * N + self.zero[i], vel_rad_s=v * N, ff_nm=float(f[i]) / N, joint=i, joint_rad=q, joint_rad_s=v)) for i, (N, (q, v, _)) in enumerate(zip(self.N, x)) if self.zero[i] is not None]


class Shared(boards.StopBoard):
    """The stop board with two settings more. Both use only what the board itself decided.
    shared: one more wire. When any joint's brake is closed, all three close. ROBOTPACK.md's cure for one locked leg joint beside moving ones.
    wait: seconds from a drive's reset to the cut of the branch, None as the design has it (10 ms, and only if the board still sees a push). With a number the cut always comes, because a held motor that is still pushed shows no sign the board can read. inf: never.
    A clamp that is on without cause still cuts at once: 0.5 ohm on 38 V burns 2.9 kW. The rule for a branch switch that does not open stays as it is."""
    shared = False; wait = None
    def think(self, t, i, s, x, watch):
        s.lim['reset_to_cut_ms'] = boards.T['reset_to_cut_ms'] if self.wait is None else 1e9
        super().think(t, i, s, x, watch)
        if self.wait is None or self.wait == math.inf or s.mem.reset is None or not s.cmd.branch: return
        if t - 1e-3 * s.mem.reset >= (1e-3 * boards.T['reset_to_cut_ms'] if s.mem.clamp else self.wait) - 1e-9: s.cmd.branch = False; self.note(t, i, 'supply cut')
    def step(self, h, x):
        out = super().step(h, x)
        if self.shared and any(s.closed is not None for s in self.j):
            for i, s in enumerate(self.j):
                if s.armed and s.closed is None: s.closed = x.t; self.close(s); self.note(x.t, i, 'shared wire: brake'); self.lines[i].coil = False
        return out


class Quick(play.Board):
    """play.py's wrapper without its copy of every line at every step, which only the fault 'lines_stuck' needs."""
    def step(self, h, x): return super().step(h, x) if 'lines_stuck' in self.on else self.inner.step(h, x)
class NoTape:
    """No recording. The recorder only listens, so nothing else changes."""
    trigger = None
    def hear(self, *a): pass
    def step(self, *a): pass


# How a leg stops. wait, shared: the settings above. limp: no brake grips
CUT_LATER_S = 1.0                                                      # chosen on development legs, study.py waits
STOPS = {'as the joint': {}, 'cut later': dict(wait=CUT_LATER_S), 'never cut': dict(wait=math.inf), 'all brakes': dict(shared=True), 'all brakes, never cut': dict(wait=math.inf, shared=True), 'let go': dict(limp=True)}
GAINS = (1., 1., 1.)                                                   # stiffness of each joint against the package's 400 N.m/rad


def machines(unit=None, gains=GAINS, share=.5, limits=None, clamp_ohm=.5):                    # limits None: LEG below
    """Three joints of outside/data.py and the leg they sit on. unit: (stream, i): its own three machines and its own body. clamp_ohm: RECOMMENDATION.md asks for 0.5 ohm on a whole leg's branch."""
    out = [data.heavy(None if unit is None else (unit[0], OWN + 3 * unit[1] + k)) for k in range(3)]; s = B.shape(share)
    if unit is not None: s = B.vary(s, np.random.default_rng([bm.SEEDS[unit[0]], unit[1], 0x1e9]))
    for m, k in zip(out, gains): c = m['joint']['conf']; c['servo.pid_position.kp'] *= k; c['servo.pid_position.kd'] *= math.sqrt(k); m['joint']['bus_supply']['v'] = out[0]['joint']['bus_supply']['v']
    out[0]['floor_m'] = 0. if unit is None else float(np.random.default_rng([bm.SEEDS[unit[0]], unit[1], 0x1f0]).uniform(-FLOOR_M, FLOOR_M))
    out[0]['supply']['clamp_ohm'] = clamp_ohm; out[0]['shape'] = s; out[0]['share'] = share
    out[0]['board'] = {**out[0]['board'], 'limits': dict(LEG if limits is None else limits)}
    return out


LEG = dict(fast=5.0)                                                   # rad/s. The joint's 1.5 stops a healthy leg that comes down even 5 mm. Development legs reached 3.3 landing from 20 mm: study.py heights
OWN = 20000                                                            # our machines start here in each stream: joint/ uses the numbers below


class Rig(play.Rig):
    """play.Rig with the leg in place of the loose links. A fault or another way of stopping can also be put on in the middle of a run: strike(), choose(). fork.py uses that."""
    def __init__(self, job, ms, faults=(), stop='as the joint', body=B.Leg, drive=level1.image, h=core.H, tape=True, **k):
        ms = copy.deepcopy(ms); shape = ms[0]['shape']; b = Shared(len(ms), said=[dict(ratio=m['joint']['gear']['ratio'], r=data.R_SET) for m in ms], **ms[0]['board']); super().__init__(job, ms, drive=drive, parts=dict(board=b), h=h, **k)
        self.board = Quick(self.board.inner)
        if not tape: self.rec = NoTape(); self.trace.every = 1e-3
        b.brakes, b.pins = [x.pins for x in self.brakes], self.supply.pins                                    # the board reads the coils and the branch that really run
        self.link = body(shape, job.q0, job.held, job.lift + (ms[0].get('floor_m', 0.) if math.isfinite(job.lands_at) else 0.)); self.host.inner = LegHost(job, ms, [data.heavy() for _ in ms], B.shape(ms[0]['share']), Tilt(ms[0]['seed'])); self.tilt = self.host.inner.tilt
        for i, d in enumerate(self.drives): d.place(job.q0[i], -self.link.gravity(i))
        self.start = self.stored(); self.fell = None; self.quiet = 0.; self.choose(stop); self.events.append((job.free_at, 2, self.link.free)) if math.isfinite(job.free_at) else None
        for f in faults: self.strike(f)
        self.order()

    def order(self): self.events.sort(key=lambda e: e[:2])
    def choose(self, stop):
        o = STOPS[stop]; b = self.board.inner; b.shared = o.get('shared', False); b.wait = o.get('wait')
        if o.get('limp'):
            for x in self.brakes: x.inject('no_grip')
    def strike(self, f):
        part = dict(drive=self.drives, brake=self.brakes, angle=self.angles, force=self.forces).get(f.part); part = part[f.joint] if part else dict(supply=self.supply, board=self.board, host=self.host, bus=self.host, neighbour=self.supply.inner.nw)[f.part]
        self.faults.append(f); self.events.append((f.t, 3, lambda: part.inject(f.kind, True, f.value))); self.order()
        if math.isfinite(f.until): self.events.append((f.until, 3, lambda: part.inject(f.kind, False, f.value))); self.order()

    def row(self): return {**super().row(), **self.link.truth()}
    def step(self):
        self.tilt.sample(self.t, self.link.g.q[2]); super().step(); g = self.link.g
        if self.fell is None and not g.held and (abs(g.q[2]) > FELL_RAD or g.q[1] < LOWEST - FELL_M): self.fell = self.t
        self.quiet = self.t if max(map(abs, g.v[:])) > STILL or not self.safe() else self.quiet

    def reach(self):
        """Where the centre of mass would come to rest over the foot if the leg were one stiff piece, mm from the middle of the sole's joint: x + v sqrt(height / g). Outside the foot it tips over, however slowly."""
        s = self.link.sums(); return 1e3 * (s['cx'] - s['sole_x'] + s['px'] / s['mass'] * math.sqrt(max(0., s['cz'] - s['sole_z']) / B.G))
    def safe(self): return bool(self.link.g.held) or FOOT[0] + EDGE < self.reach() < FOOT[1] - EDGE
    def run(self, end=None, settled=math.inf):
        """settled: from here on, stop as soon as nothing has moved for QUIET_S and the leg cannot tip any more."""
        end = end or self.job.end
        while self.t < end - 1e-12 and self.fell is None and not (self.t > settled and self.t - self.quiet > QUIET_S): self.step()
        r = super().run(self.t); r.fell = self.fell; return r


def run(job, ms, end=None, **k):
    with Rig(JOBS[job] if isinstance(job, str) else job, ms, **k) as r: return r.run(end)
