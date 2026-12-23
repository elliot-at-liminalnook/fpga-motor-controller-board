"""The careful handover, and things that hold the arm after the gears, put around the virtual joint. SPDX-License-Identifier: MIT

joint/ is imported and never edited. Two of its objects get a longer class after they are made: the stop board and the robot computer. Everything here is OUR SIMULATION around the maker's drive program.

THE HANDOVER, only after an ORDERED stop. All rules of the old board stay on, and every other stop runs the old program unchanged.
  closed   the brake closes, the drive slows the arm and goes on holding. Old board: the stop wire opens after 45 ms, whatever the brake does
  ramp     the robot computer lowers the drive's torque limit to nothing. The board watches the arm after the gears and the motor angle the drive reports
  let go   the arm stayed: the brake carries it. Now the stop wire opens
  keep     the arm sank: the drive gets its torque back, the board calls for help
A second holder closes AT THE ORDER, together with the motor's brake (early=True). Our first version kept it open until the ramp had failed (early=False, still here so that it can be shown): a coupling that broke inside the handover then dropped the arm.
Any doubt about the drive ends it at once: the old rules act, and the drive also loses its permission.
What the board uses: health pulses, its joint angle sensor, orders and answers it overhears. Never the fault list or the true state."""
import copy, math
import numpy as np
from ...joint import core
from ...joint.cases import play, level1
from ...joint.host import Host, TOLD_S
from ...joint.load import Link
from ...joint.outside.boards import StopBoard
from ...joint.outside.brake import PowerOffBrake
from ...bench import bm
from . import parts
from .compare import slide
# s after the brake closes: long enough to see one whole swing of the arm on its gear, 90 to 120 ms on development machines after a brake that grips within 32 ms. With 95 ms 3 of 8 healthy handovers gave up; s of the ramp; joint rad: motor angle moved, arm below or above all it did while ringing, arm away from its place while the drive keeps it; s without an answer; s for the whole ramp; share of the load that counts as nothing; s it must stay so; s for a second holder; joint rad and s in which the motor must be still before the ramp; s until it counts as not held; joint rad and s in which the ARM must be still before a second holder counts as good; share of the load and s by which the drive may exceed its falling torque limit; joint rad from the last order: at 4 rad/s the plan runs out 4^2/2/100 = 0.08 beyond a brake that stops at once, and the arm rings by 0.05
SET = dict(wait_s=.180, ramp_s=.100, motor=.004, arm=.012, far=.030, mute_s=.008, limit_s=.180, small=.10, sure_s=.010, second_s=.060, calm=.001, calm_s=.020, late_s=.400, slack=.006, slack_s=.025, behind=.150, excess=.25, excess_s=.010, load_nm=parts.G, cold=1.6)      # last two: the load a builder knows, N.m level; friction of cold grease against room temperature (joint/cases/work.py)


class HoldBoard(StopBoard):
    """StopBoard with the handover. `radio`: what it tells the robot computer, [(time, joint, word)]. `close2[i]`: it wants the second holder closed."""
    @classmethod
    def dress(cls, b, conf=None, handover=True, second=False, early=True):
        b.__class__ = cls; b.radio = []; b.conf = {**SET, **(conf or {})}; b.handover = handover; b.second = second; b.early = early and second; n = len(b.j); b.state = ['old'] * n; b.close2 = [False] * n; b.h = [{} for _ in range(n)]; return b

    def finish(self, t, i, s, how):
        """Back to the old program. Its rule opens the stop wire in the next half millisecond."""
        s.lim['brake_to_reset_ms'] = 1e3 * t - s.mem.closed + .5 if how == 'let go' and s.mem.closed is not None else self.h[i]['keep']; self.state[i] = how

    def think(self, t, i, s, x, watch):
        was = s.closed; super().think(t, i, s, x, watch); ours = [w for _, j, w in self.log if j in (i, None) and w not in ('started',)]
        if self.state[i] == 'old':
            if self.handover and was is None and s.closed is not None and ours == ['planned stop: brake'] and s.mem.reset is None:
                self.state[i] = 'closed'; self.h[i] = dict(t0=t, keep=s.lim['brake_to_reset_ms'], lo=math.inf, hi=-math.inf, tried=int(self.early), passed=None, heard=t); s.lim['brake_to_reset_ms'] = 1e9; self.close2[i] = self.early; return
            if self.second and s.closed is not None: self.close2[i] = True                       # every stop that nobody ordered closes both
            return
        if self.state[i] in ('let go', 'gave up'): return
        self.watch(t, i, s, x)

    def watch(self, t, i, s, x):
        h, c, st = self.h[i], self.conf, self.state[i]; a, r = x.angle[i], s.reply; N = self.said[i]['ratio']; q = a[1] if a and t - a[0] < 3.5e-3 else None; m = r.pos_rad / N if r else None; age = t - s.pulse
        if r is not None and r is not h.get('last'): h['last'] = r; h['heard'] = t
        told = [w for _, j, w in self.log if j in (i, None) and w not in ('started', 'planned stop: brake') and not w.startswith('handover')]
        bad = 'old rules' if told or s.mem.reset is not None or s.kind else 'pulses' if age > self.lapse else 'angle sensor' if q is None else 'answers' if t - h['heard'] > c['mute_s'] else 'drive reports a fault' if r and r.fault else None
        if bad: return self.doubt(t, i, s, bad)
        s.rest = None                                                                          # the old rule 'still moves' takes one angle out of a swing as the arm's place and dropped healthy arms that rang. All limits below are tighter, or stand in for it
        since = t - h['t0']
        if st == 'closed':
            if since > .030: h['lo'], h['hi'] = min(h['lo'], q), max(h['hi'], q)
            o = s.order[1].get('joint_rad') if s.order else None                       # instead of the old rule below: the arm must be where it was ordered
            if since > self.lim['settle_s'] and o is not None and abs(q - o) > c['behind']: return self.doubt(t, i, s, 'arm is not where it was ordered')
            h['calm'] = [x for x in h.get('calm', []) if x[0] > t - c['calm_s']] + [(t, m)]; v = [x[1] for x in h['calm']]
            calm = max(v) - min(v) < c['calm'] and since > .045 + c['calm_s']                           # a motor held by its brake is still
            if calm and 'm0' not in h: h['m0'], h['tau0'] = m, r.torque_nm
            if self.pushes(h, m, r, c['motor']): return self.doubt(t, i, s, 'the drive pushes the motor through its brake')
            if since >= c['wait_s'] and calm: self.begin(t, i, m)
            elif since > c['late_s']: self.keep(t, i, m)
            return
        up, down = q - h['hi'], h['lo'] - q; turned = m - h['m'] if h['tried'] == 0 or st == 'keep' and h['tried'] > 1 else 0.      # with the second holder closed the motor may turn: the gear unwinds
        if st == 'ramp':
            arm = c['arm'] + (self.sink2 if h['tried'] else 0.)                                  # the second holder has play and gives way a little: the arm sinks onto it
            if m - h['m'] > c['motor'] or h['tried'] and up > arm: return self.doubt(t, i, s, 'the drive pushes the arm up')          # an arm that goes up while its motor stands still is lifted by somebody, not by the drive
            if down > arm or turned < -c['motor']: return self.keep(t, i, h['m'])
            asked = s.order[1].get('max_torque_nm', math.inf) if s.order else math.inf; h['over'] = (h.get('over') or t) if abs(r.torque_nm) * N > asked * N + c['excess'] * parts.G else None
            if h['over'] and t - h['over'] > c['excess_s']: return self.doubt(t, i, s, 'the drive gives more torque than it may')
            weak = asked * N < c['small'] * parts.G and abs(r.torque_nm) * N < c['small'] * parts.G
            h['passed'] = (t if h['passed'] is None else h['passed']) if weak else None
            h['path'] = [x for x in h.get('path', []) if x[0] > t - c['slack_s']] + [(t, q)]; v = [x[1] for x in h['path']]; quiet = h['tried'] == 0 or max(v) - min(v) < c['slack']      # its allowed sink is wide, so with nobody holding the ramp ends before the arm has used it up
            if h['passed'] is not None and t - h['passed'] >= c['sure_s'] and quiet: self.note(t, i, 'handover: ' + self.verdict(q, m - h['m']) + ', the drive lets go'); self.close2[i] = self.second; self.finish(t, i, s, 'let go'); return
            if h['passed'] is not None and not quiet and t - h['since'] > c['limit_s']: return self.keep(t, i, h['m'])
            if t - h['since'] > c['limit_s']: return self.doubt(t, i, s, 'torque does not go down')
        if st == 'keep':
            back = t - h['since'] > (.03 if h['tried'] < 2 else .12)                             # time for the drive to lift the arm back after our own ramp let it sink. Until then only an arm that goes UP counts as pushed
            if up > c['far'] or (back or h['tried'] < 2) and self.pushes(h, m, r, 3 * c['motor']): return self.doubt(t, i, s, 'the drive pushes the arm away')
            if back and (abs(turned) > c['far'] or down > c['far']): return self.doubt(t, i, s, 'arm does not stay')
            if self.second and h['tried'] == 1 and t - h['since'] > c['second_s'] + 1.2 * self.grip2: h['lo'], h['hi'] = q - .003, q + .003; self.begin(t, i, m)

    def verdict(self, q, slid):
        """What the ramp has shown. An arm that hangs almost straight down is held by the gear's friction alone, so a dead brake would pass: then nothing was tested."""
        c = self.conf; load = c['load_nm'] * abs(math.cos(q)); rub = c['cold'] * (core.data.FRIC[0] + core.data.FRIC[1] * load + self.drag2) + c['small'] * parts.G
        return 'load too small to test the brake' if load < rub else 'the second holder has the arm, the motor brake slips' if self.early and slid < -c['motor'] else 'the arm stays'
    def pushes(self, h, m, r, limit):
        """The motor has moved the way its torque changed: the drive is the cause. The other way round somebody pushes and the drive resists."""
        return 'm0' in h and abs(m - h['m0']) > limit and (m - h['m0']) * (r.torque_nm - h['tau0']) > 0
    def keep(self, t, i, m): h = self.h[i]; self.state[i] = 'keep'; h.update(m=m, since=t, tried=h['tried'] + 1); self.radio.append((t, i, 'back')); self.note(t, i, 'handover: the arm sinks, the drive keeps it, help needed'); self.close2[i] = self.second
    def begin(self, t, i, m): h = self.h[i]; self.j[i].rest = None; h.update(m=m, since=t, passed=None); self.state[i] = 'ramp'; self.radio.append((t, i, 'ramp'))
    def doubt(self, t, i, s, why):
        """The drive may be at fault: what the old board does now, and a reset with it."""
        self.note(t, i, 'handover ended: ' + why); self.finish(t, i, s, 'gave up'); self.radio.append((t, i, 'back')); self.close2[i] = self.second
        if s.mem.reset is None: s.mem.t = 1e3 * t; self.reset(s); s.reset = t if s.reset is None else s.reset
    grip2 = sink2 = drag2 = 0.


class HoldHost(Host):
    """The robot computer with two more duties: it lowers the drive's torque limit when the board says so, and it keeps a permission for the second holder."""
    @classmethod
    def dress(cls, h, radio, stop_at=None, conf=None, drag=0.):
        h.__class__ = cls; h.radio = radio; h.conf = {**SET, **(conf or {})}; n = len(h.N); h.ramp = [None] * n; h.place = [None] * n; h.last = [None] * n; h.stop_at = stop_at; h.drag = drag; h.now = 0.; h.heard = 0.; return h
    def hear(self, t, stop_t, replies):
        super().hear(t, stop_t, replies); self.now = t
        for r in replies: self.last[r.joint] = r; self.heard = t
        if self.told is None and self.stop_at is not None and t > self.stop_at + .010: self.told = t                      # it asked for a stop and the board says nothing: stop the plan itself
        for m in [m for m in self.radio if t >= m[0] + TOLD_S]:
            self.radio.remove(m); _, i, word = m; r = self.last[i]
            if word == 'ramp' and r: self.ramp[i] = (t, max(abs(r.torque_nm), .2 * parts.G / self.N[i])); self.place[i] = r.pos_rad if self.place[i] is None else self.place[i]
            elif word == 'back': self.ramp[i] = None
    def orders(self, t, reports, angles):
        out = super().orders(t, reports, angles)
        for i, _, c in out:
            if self.drag: c['ff_nm'] += self.drag * math.tanh(c['joint_rad_s'] / .1) / self.N[i]          # the second gear's friction, as its builder expects it. Without this the arm lagged and the old rule 'off its path' stopped healthy hard work
            if self.place[i] is not None: c.update(pos_rad=self.place[i], vel_rad_s=0.)
            if self.ramp[i]: t0, top = self.ramp[i]; c['max_torque_nm'] = top * max(.001, 1 - (t - t0) / self.conf['ramp_s'])          # never exactly 0: the bench's adapter (adapters/moteus/adapter.cc) takes 0 as "no limit given"
        return out
    def permits(self, t):
        """May the second holder stay open? The robot computer's own view: it is running, the drive answers without a fault, and no stop it asked for is being ignored."""
        r = self.last[0]; return not self.silent and not (r and r.fault) and (t < .02 or t - self.heard < .010) and not (self.stop_at is not None and t > self.stop_at + .010 and self.board_first() is None)


class HeldLink(Link):
    """joint/load.py's link with one of parts.WAYS at the joint. The brake stands behind a spring with play and slips at its own torque."""
    @classmethod
    def dress(cls, l, rig, way, unit): l.__class__ = cls; l.rig, l.way, l.unit = rig, way, unit; l.friction = 0.; l.top = 0.; l.hits = 0.; l.pawl = l.off_t = None; l.broken = set(); l.worked = 0.; l.x0 = None; return l
    def holder(self, h):
        """Friction the holder can give now, N.m at the joint."""
        r = self.rig; b = r.brake2; return b.torque(r.t, h, r.open2()) if b else 0.
    def step(self, h, tau):
        w, u, p = self.way, self.unit, self.p[0]; k = w['kind']; extra = 0.; cap = 0. if k != 'brake' else max(u.get('drag', w['drag']), self.holder(h) if 'holder' not in self.broken else 0.)
        if k == 'ratchet':
            self.off_t = (self.rig.t if self.off_t is None else self.off_t) if not self.rig.open2() else None
            if self.off_t is None or 'holder' in self.broken: self.pawl = None
            elif self.pawl is None and self.rig.t - self.off_t >= u['fall_s']: pitch = math.tau / w['teeth']; self.pawl = math.floor((self.q[0] - u['phase']) / pitch) * pitch + u['phase']            # the next tooth below
            if self.pawl is not None: pitch = math.tau / w['teeth']; self.pawl = max(self.pawl, math.floor((self.q[0] - u['phase']) / pitch) * pitch + u['phase']); extra = max(0., u['k'] * (self.pawl - self.q[0]) - 20. * self.qd[0]) if self.q[0] < self.pawl else 0.
            if extra > 1.5 * w['nm']: self.broken.add('holder'); extra = 0.                         # a tooth breaks: KHK's allowed load with 1.5 to spare [est]
        if k == 'stop' and self.q[0] < u['at']: s = u['at'] - self.q[0]; extra = (u['damp'] if self.qd[0] < 0 else 0.) + max(0., 5000. * (s - w['stroke']) - 30. * self.qd[0]) * (s > w['stroke'])
        self.top = max(self.top, extra)
        v0, q0 = self.qd[0], self.q[0]
        if cap:
            self.x0 = q0 if self.x0 is None else self.x0; x, f = slide(self.x0, q0, v0, u['k'], u['play'], .1 * math.sqrt(u['k'] * p['j']), cap, h); self.x0, f = float(x), float(f); self.friction = f; self.top = max(self.top, abs(f)); extra += f
        super().step(h, [tau[0] + extra, *tau[1:]]); self.worked += extra * .5 * h * (v0 + self.qd[0])
        if extra: d = .5 * h * (v0 + self.qd[0]); self.work -= extra * d; self.pushed += extra * d       # the holder is no gear: keep the hand-over account of joint/ clean


def draw(way, stream, unit, state=''):
    """One machine's own holder. ESTIMATED spreads, see parts.py."""
    g = np.random.default_rng([bm.SEEDS[stream], unit, 0x401d]); u = {}
    if way['kind'] == 'brake': u = dict(nm=way['nm'] * g.uniform(1., way['strong']), grip_s=g.uniform(*way['grip_s']), k=g.uniform(*way['k']), play=g.uniform(*way['play'])); u['drag'] = way['drag'] * g.uniform(.5, 1.5) * (1.6 if 'cold' in state else .8 if 'hot' in state else 1.)      # +-50 % [est]; warm and cold grease as joint/cases/work.py
    if way['kind'] == 'ratchet': u = dict(fall_s=g.uniform(*way['fall_s']), phase=g.uniform(0, math.tau / way['teeth']), k=g.uniform(2000., 5000.))
    if way['kind'] == 'spring': u = dict(share=way['share'] * g.uniform(.9, 1.1))
    if way['kind'] == 'stop': u = dict(damp=100.)
    return {k: float(v) for k, v in u.items()}


OWN = ('holder_dead', 'holder_shut', 'spring_breaks', 'permit_stuck', 'radio_dead')      # new faults: what we add can break too


class Rig(play.Rig):
    """play.Rig with a handover and one way of holding. way: an entry of parts.WAYS."""
    def __init__(self, job, machines, way=None, unit=None, handover=True, early=True, conf=None, faults=(), stop_at=None, nominal=None, **k):
        way = way or parts.WAYS['nothing after the gears']; unit = unit or {}; machines = [copy.deepcopy(m) for m in machines]; self.brake2 = None; self.stuck2 = None; self.permit_stuck = False; mine = [f for f in faults if f.kind in OWN]
        if way['kind'] in ('spring', 'weight'):
            share = unit.get('share', way['share']); nominal = nominal or [core.data.heavy() for _ in machines]
            for m, x in ((m, share) for m in machines): self.taken = x * m['load']['gravity_nm']; m['load']['gravity_nm'] -= self.taken
            for m in nominal: m['load']['gravity_nm'] *= 1 - way['share']
            if way['kind'] == 'weight':
                for m in [*machines, *nominal]: m['load']['j'] += parts.counterweight(way['share'], way['arm_m'])['j']
        if way['kind'] == 'brake':
            nominal = nominal or [core.data.heavy() for _ in machines]
            for m in [*machines, *nominal]: m['load']['j'] += way['j']                     # the robot computer knows what was fitted
        super().__init__(job, machines, faults=[f for f in faults if f.kind not in OWN], stop_at=stop_at, nominal=nominal, **k); self.faults = list(faults)
        self.sb = HoldBoard.dress(self.board.inner, conf, handover, way['kind'] in ('brake', 'ratchet'), early); self.sb.drag2 = way.get('drag', 0.); self.hc = HoldHost.dress(self.host.inner, self.sb.radio, stop_at if handover or self.sb.second else None, conf, way.get('drag', 0.)); self.hc.board_first = lambda: self.sb.first
        if way['kind'] == 'brake': self.brake2 = PowerOffBrake(nm=unit['nm'], grip_s=unit['grip_s']); self.sb.grip2 = max(way['grip_s']); self.sb.sink2 = parts.sink(way)      # what a builder knows from the maker's sheet, not this machine's own values
        if way['kind'] == 'stop': unit = dict(unit, at=min([*job.q0, *(m[2] for m in job.moves[0])]) - way['below'])
        HeldLink.dress(self.link, self, way, unit)
        for f in mine: self.events.append((f.t, 3, lambda f=f: self.own(f.kind)))
        if not any(f.kind == 'lines_stuck' for f in faults): self.board.step = self.board.inner.step      # play.py copies the board's lines every step for that one fault only: a quarter of the time
        self.events.sort(key=lambda e: e[:2])
    def own(self, kind):
        if kind == 'holder_dead':
            if self.link.way['kind'] in ('none', 'spring', 'weight', 'stop'): raise KeyError('nothing there that could fail to close')
            self.link.broken.add('holder')
        elif kind == 'holder_shut':
            if self.link.way['kind'] not in ('brake', 'ratchet'): raise KeyError('nothing there that could close')
            self.stuck2 = False
        elif kind == 'spring_breaks':
            if self.link.way['kind'] not in ('spring', 'weight'): raise KeyError('no spring there')
            self.link.p[0]['gravity_nm'] += self.taken
        elif kind == 'permit_stuck': self.permit_stuck = True
        elif kind == 'radio_dead': self.sb.radio = []                        # the robot computer keeps the old list and hears nothing more
    def open2(self):
        """Is the second holder held open? It needs the stop board's line AND the robot computer's permission, each through its own switch."""
        if self.stuck2 is not None: return self.stuck2
        if self.t < self.job.release: return False
        lines = self.lines[0] if self.lines else None; b = self.sb; F = b.fault; power = 'power_lost' not in F and 'processor_dead' not in F and b.latch
        line = self.held2 if 'lines_stuck' in self.board.on else power and not b.close2[0]; self.held2 = line; return bool(line and (self.permit_stuck or self.hc.permits(self.t)))
    held2 = True


def run(job, machines, end, **k):
    with Rig(job, machines, **k) as r:
        try: a = r.run(end)
        except RuntimeError as e: e.rig = r; raise
        a.link = r.link; a.states = r.sb.state; a.told = r.hc.told; return a
