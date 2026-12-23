"""The two stop boards of topics/STOPBOARD.md for up to four joints. OUR SIMULATION of a paper design. SPDX-License-Identifier: MIT

What runs here, and where it comes from:
  processor, wires and currents   studies/stopspec/walk.py rules(), the design's own program, called unchanged every 0.5 ms with readings only
  processor, motion and bus       studies/watcher/watcher.c, unchanged, called every 1 ms, one copy a joint. It compares order, answer and joint angle
  timer chips                     written here after walk.py look(): alive timer, run latch, two chained delays, health timer. They work without the processor
One reading differs from walk.py. It takes "branch voltage still there 1 ms after the cut" as a switch that did not open, and then drops the main contactor. But 2.4 mF
keep a branch at 37 V after a good cut. So here the board counts the branch as live after a cut only while over 0.5 A flow OUT of the battery. `cut_check='volts'` gives the design's own reading, 'both ways' our first version, which took braking current for a switch that did not open and dropped the main contactor.
After a planned stop or a pause the watcher's "too fast" and "off its path" are not obeyed: the brake itself takes the joint off its path, and the arm then rings on its gear.
Instead the joint may not get further than 0.05 rad from where it is 60 ms after the stop. A drive nobody asks is not called silent, or an 8 ms gap in the orders would stop the robot.
A drive that only holds itself back (Report.limit) is not a drive that reports a fault. The real board must know the drive's codes for that: moteus sends 96 to 106 in its fault register while it works on (drives.split).
`clamp on without cause` uses the neighbour's current as the supply model has it: exact and at once. That is a gift. A real neighbour reports it on the bus, with an error and a delay.
The force sensor stops nothing, because STOPBOARD.md gives it no rule. A disagreement goes into `advice`, which is not the log.
Left out: rails and their fuse, precharge, start test, bus chip, plugs. The robot computer's question comes at every whole second.
"""
import ctypes as ct, math, sys
from ...bench import bm
from ..parts import Board, BranchLines, Lines
from .native import arr, lib
sys.path.append(str(bm.TOP)) if str(bm.TOP) not in sys.path else None
from studies.stopspec import walk                                  # noqa: E402  written to be run from independent/commercial
T, RULE_S, WATCH_S, ARM_S = walk.T, 5e-4, 1e-3, .02                # s of good health pulses before the board trusts the wire
WHY = 'ok,joint off its path,joint moves faster than ordered,joint too fast,motor and joint angle disagree,drive silent on the bus,drive reports a fault,branch voltage too high,branch current too high,angle sensor bad,joint outside its range,robot computer silent'.split(',')
# rad, rad/s, rad/s, rad; V; A; s ... track, fast, over, silent: studies/watcher CHOSEN heavy at 500 orders a second. cross: chosen on development machines, tune.py. volts: limits.json drive_check. amps: 1.1 x the 77 A peak draw of the branch.
# grip: the brake's slow end. host: limits.json host_quiet. calm: brake to stop wire. settle: twice a brake's slow end.
LIMITS = dict(track=.10, fast=1.5, over=10., cross=.065, volts=T['drive_check_V'], amps=85., grip_s=1e-3 * T['brake_grip_ms'], cut_s=1e-3 * T['reset_to_cut_ms'], host_s=1e-3 * T['host_quiet_ms'], calm_s=1e-3 * T['brake_to_reset_ms'], settle_s=.060, coast_s=.02)
COUNTS = (4, 2, 2, 5)                                              # silent questions, crossed answers, fast ticks, bad readings: watcher/study.py
WIRE_M, GROUND_F = 2., 100e-12                                     # health cable: metres, and farads to ground. ESTIMATES of studies/stopspec/circuits.py


def wire_noise_v(pf_per_m, leads=3):
    """Peak at the chip behind the filter when `leads` motor leads switch beside a broken health wire. circuits.py's hand sum, 9 % above its ngspice run."""
    c = walk.circuits; cc = 1e-12 * pf_per_m * WIRE_M * leads; x = c.RF * c.CF / (c.RPD * (cc + GROUND_F)); return c.VBUS * cc / (cc + GROUND_F) * x ** (-x / (x - 1))


class Joint:
    """What the board holds for one joint: the processor's orders and memory, its watcher, and the health timer's last pulse."""
    def __init__(self, f):
        self.cmd, self.mem, self.lim = walk.Cmd(brake_hi=False, brake_lo=False, reset=True, permit=False, stop_ok=False), walk.Mem(), dict(walk.STORED); self.w = ct.create_string_buffer(lib().wo_size() + 16); lib().wo_init(self.w, arr([f[k] for k in 'track fast over cross volts amps grip_s cut_s host_s calm_s settle_s coast_s'.split()]), (ct.c_int * 4)(*COUNTS))
        self.good = self.released = self.closed = self.reset = None; self.armed = False; self.pulse = -1.; self.order = self.reply = self.used = None; self.fresh = False; self.wo = arr([0.] * 9); self.kind = 0; self.zero = None; self.ang = []; self.told = set(); self.odd = self.asked = self.rest = self.began = None; self.ran = False


class StopBoard(Board):
    def __init__(self, joints=1, brakes=None, branch=None, said=None, lapse_ms=T['health_lapse_ms'], alive_ms=T['alive_lapse_ms'], delay1_ms=T['brake_to_reset_ms'], delay2_ms=T['reset_to_cut_ms'], contactor_ms=T['contactor_ms'], pull=.89, coupling_pf=50., schmitt_v=1.70, health_wire=True, cut_check='amps', squeezed=True, brake_with_cut=True, off=(), limits=None, amps_err=0., volts_err=0.):
        """brakes, branch: functions that give the board's own readings. said: gear ratio and set-up resistance. The rest: this board's own parts, in their data-sheet range (data.py)."""
        super().__init__(); self.lim = {**LIMITS, **(limits or {})}; self.j = [Joint(self.lim) for _ in range(joints)]; self.lines = [Lines() for _ in range(joints)]; self.branch = BranchLines(); self.first = None; self.advice = []; self.brakes, self.pins, self.said = brakes, branch, said or [dict(ratio=1., r=0.)] * joints
        self.lapse, self.alive, self.d1, self.d2, self.cont = (1e-3 * x for x in (lapse_ms, alive_ms, delay1_ms, delay2_ms, contactor_ms)); self.pull, self.noise_v, self.schmitt, self.wired, self.cut_check, self.settle, self.err = pull, wire_noise_v(coupling_pf), schmitt_v, health_wire, cut_check, 0. if squeezed else 1e-3 * T['brake_settle_ms'], (amps_err, volts_err)
        self.with_cut, self.off = brake_with_cut, set(off); self.kr = self.kw = 0; self.fed = 0.; self.latch = True; self.run_off = self.d1_off = self.loop_off = None; self.fault = {}; self.d1_on = self.d2_on = True; self.poll = False; self.neigh = 0.

    def note(self, t, i, what): self.log.append((t, i, what)); self.first = self.first if self.first is not None or what == 'started' else t
    def message(self): return None if 'power_lost' in self.fault else self.first                             # a board without power sends nothing
    def start(self, i): c = self.j[i].cmd; c.reset, c.permit, c.stop_ok = False, True, True                  # the drive may run, the brake is still closed
    def release(self, i): self.j[i].cmd.brake_hi = self.j[i].cmd.brake_lo = True; self.j[i].released = 0.
    def close(self, s): s.cmd.brake_hi = s.cmd.brake_lo = False
    def reset(self, s): s.cmd.reset = True; s.cmd.permit = s.cmd.stop_ok = False; s.mem.reset = s.mem.t if s.mem.reset is None else s.mem.reset

    def step(self, h, x):
        t, F = x.t, self.fault; dead, frozen, blank = 'processor_dead' in F or 'power_lost' in F, 'processor_frozen' in F, 'processor_confused' in F; self.poll |= bool(x.orders)
        for i, s in enumerate(self.j):                                                                     # wires that reach the processor and the timer chips
            for a, c in x.orders:
                if c.get('joint', 0) == i: s.order, s.fresh = (a, c), True; s.asked = a if s.asked is None else s.asked
            if 'bus_deaf' not in F:
                for r in x.replies:
                    if getattr(r, 'joint', 0) == i: s.reply = r; s.asked = None
            hum = F.get('health_open') == i and self.noise_v > self.schmitt and not (self.lines[i].reset or self.lines[i].stop_open)      # the drive's own switching, if the cable lets enough through
            if not self.wired or hum: s.pulse = t
            elif F.get('health_open') != i: s.pulse = max(s.pulse, x.edge_t[i])
        live = [t - s.pulse <= self.lapse and s.pulse >= 0 for s in self.j]
        while self.kr * RULE_S <= t + 1e-9:
            self.kr += 1; watch = self.kr % 2 == 1
            if dead or frozen: continue
            self.fed = t
            if blank: continue
            for i, s in enumerate(self.j): self.think(t, i, s, x, watch)
            if watch: self.poll = False
        if blank and math.floor(t) > math.floor(F['processor_confused']) and 'asked' not in F: F['asked'] = 1; self.latch = False; self.note(t, None, 'wrong answer to the robot computer: everything stops')
        # ---- timer chips: nothing below asks the processor
        if self.latch and t - self.fed > self.alive: self.latch = False; self.note(t, None, 'processor silent: brakes, then reset, then cut')
        if 'button' in F and self.latch: self.latch = False; self.note(t, None, 'stop button')
        power = 'power_lost' not in F; run = self.latch and power
        if not power and self.first is None: self.note(t, None, 'board has no power')
        self.run_off = None if run else t if self.run_off is None else self.run_off; self.d1_on = power and (run or t - self.run_off < self.d1)
        self.d1_off = None if self.d1_on else t if self.d1_off is None else self.d1_off; self.d2_on = power and (self.d1_on or t - self.d1_off < self.d2)
        for i, s in enumerate(self.j):
            c, l = s.cmd, self.lines[i]; pin = lambda b: b and not dead                                     # a dead processor lets its pins go, and every pull-down means "stop"
            if c.brake_lo and s.released is not None and not live[i] and s.armed and s.closed is None: s.closed = t; self.note(t, i, 'health wire quiet: brake')
            l.coil = run and pin(c.brake_hi and c.brake_lo) and live[i]; was = l.reset, l.stop_open
            l.reset = (not (self.d1_on and pin(c.permit)) or c.reset) and F.get('reset_open') != i; l.stop_open = not (self.d1_on and pin(c.stop_ok)) and F.get('stop_wire_grounded') != i
            if not s.armed and s.released is not None and s.closed is None:                                 # not trusted yet: a drive that is dead or dies now must not get the brake opened again by a late pulse
                s.began = t if s.began is None else s.began; s.ran |= live[i] and l.coil
                if s.ran and not live[i]: s.closed = t; self.close(s); self.note(t, i, 'health wire quiet: brake')
                elif not s.ran and t - s.began > ARM_S and self.wired: s.closed = t; self.close(s); self.note(t, i, 'health wire never started: brake stays closed')
            if not s.armed and s.released is not None:
                s.good = (t if s.good is None else s.good) if live[i] and l.coil else None
                if s.good is not None and t - s.good >= ARM_S: s.armed = True; self.note(t, i, 'started')
            if s.armed and s.reset is None and (not self.d1_on or not pin(c.permit)) and not was[0]: s.reset = t
        cut = any(not s.cmd.branch for s in self.j)
        if cut and self.with_cut and not (dead or frozen or blank):                                         # the other joints on this branch are about to lose their supply: brake them now, not when their voltage has sagged
            for i, s in enumerate(self.j):
                if s.armed and s.closed is None: s.closed = t; self.close(s); self.note(t, i, 'branch cut: brake')
        self.branch.switch = self.d2_on and not dead and not cut; loop = dead or all(s.cmd.contactor for s in self.j)
        self.loop_off = None if loop else t if self.loop_off is None else self.loop_off; self.branch.contactor = loop or t - self.loop_off < self.cont; return self.lines, self.branch

    def think(self, t, i, s, x, watch):
        """The processor, one joint. Everything it uses is a reading, an order it heard, or its own memory."""
        if 'boards' in self.off:                                                                               # layers taken away on purpose, cases/layers.py. Without the boards only an ordered stop closes the brake
            if s.armed and x.stop_asked and s.closed is None: s.closed = t; self.close(s); self.note(t, i, 'planned stop: brake')
            return
        F, c, N = self.fault, s.cmd, self.said[i]['ratio']; s.mem.t = 1e3 * t; a = x.angle[i]; alive = a is not None and t - a[0] < 3.5e-3; amps, volts = x.branch_a * (1 + self.err[0]), x.branch_v * (1 + self.err[1]); pin = self.pins() if self.pins else {}
        if a and (not s.ang or a[0] > s.ang[-1][0]): s.ang = [*s.ang[-5:], a]
        v = (s.ang[-1][1] - s.ang[0][1]) / (s.ang[-1][0] - s.ang[0][0]) if len(s.ang) > 4 else 0.; r = s.reply; new = r is not None and r is not s.used
        if new and s.zero is None and a: s.zero = math.tau * round((r.pos_rad - N * a[1]) / math.tau)           # which turn the drive began in, as the robot computer finds it
        if watch:                                                                                              # studies/watcher/watcher.c, once a millisecond
            o = s.order[1] if s.order else {}; w = arr([self.poll, volts, abs(amps) if amps == amps else 0., alive, a[1] if a else 0., s.fresh, o.get('joint_rad', 0.), o.get('joint_rad_s', 0.), new and s.zero is not None, (r.pos_rad - (s.zero or 0.)) / N if r else 0., r.torque_nm * N if r else 0., max(0., t - r.t) if r else 0., r.fault if r else 0, r.count if r else 0])
            lib().wo_step(s.w, w, s.wo); s.fresh = False; s.used = r if new else s.used
        if not s.armed: return
        kind, why = int(s.wo[0]), int(s.wo[1])
        if 'motion' in self.off and why not in (5, 6, 7, 8, 11): kind = 0                                      # keeps silence, reported faults, voltage and current
        if not self.latch and s.closed is None: s.closed = t; self.close(s)                                      # the button or the alive timer closed the brakes: keep the orders in step with that
        ours = s.closed is not None and s.kind == 0 and why in (1, 2) or not c.stop_ok and why in (5, 6) or s.mem.reset is not None      # we closed the brake or opened the stop wire ourselves: what follows is no news
        if kind and not ours:
            if kind > s.kind and s.kind == 0 and WHY[why] not in s.told: s.told.add(WHY[why]); self.note(t, i, WHY[why])
            s.kind = kind
            if s.closed is None: s.closed = t
            self.close(s)
            if s.wo[2]: self.reset(s)
        if s.closed is not None and s.mem.reset is None and alive and t - s.closed > self.lim['settle_s']:         # a loaded arm rings on its gear for a while, so look at how far it gets, not at how fast it is
            s.rest = a[1] if s.rest is None else s.rest
            if abs(a[1] - s.rest) > .5 * self.lim['track']: self.note(t, i, 'joint still moves after the stop'); self.reset(s)
        if x.stop_asked and s.closed is None: s.closed = t; self.close(s); self.note(t, i, 'planned stop: brake')
        quiet = s.mem.health; bus = None
        if r is not None and (t - r.t < 1e-3 * (s.mem.t - quiet) if quiet is not None else s.asked is None or t - s.asked < 3.5e-3): bus = dict(state='stopped' if not c.stop_ok and r.mode != 10 else 'fault' if r.fault else 'running' if r.mode == 10 else 'stopped', moves=False)      # silence counts only when somebody asked. After the pulses end only an answer given since then counts
        extra = 0.
        if amps == amps and volts > 5:
            for k, q in enumerate(self.j): b = q.reply; extra -= (b.torque_nm * b.vel_rad_s + 1.5 * self.said[k]['r'] * b.iq_a**2) / volts if b and t - b.t < .01 else 0.
            extra += amps - pin.get('neighbour_a', 0.)
        coil = self.brakes[i]()['brake_a'] if self.brakes else .84; coil = .84 if t - s.good < self.settle or not self.lines[i].coil else coil      # not judged while the coil settles
        dv = volts if c.branch or self.cut_check == 'volts' or amps > .5 or self.cut_check == 'both ways' and amps < -.5 else 0.      # an open switch still lets braking current back into the battery through its own diode: only current OUT of the battery means it did not open
        m = dict(pulse_age_ms=1e3 * (t - s.pulse) if self.wired else .9 * s.lim['health_lapse_ms'] + 1, brake_A=coil, reset_V=0. if self.lines[i].reset or F.get('reset_open') == i else 3.3 * self.pull, drive_3V3=3.3 if volts > 8 else 0., angle_pulses=alive, angle_moves=c.reset and abs(v) > .15,
                 bus=bus, run=self.latch, delay_1=self.d1_on, delay_2=self.d2_on, branch_V=dv, extra_A=extra, clamp_gate=pin.get('clamp_gate', False), rail_24_V=24., rail_12_V=12.)
        if not self.wired: m['pulse_age_ms'] = 1.; s.lim['health_lapse_ms'] = 1e9
        was = s.mem.reset, c.branch, c.contactor, c.brake_lo; told = set(s.mem.seen); walk.rules(m, c, s.mem, s.lim, lambda name: name != 'processor_reads_health' or self.wired)
        if 'cut' in self.off: c.branch = c.contactor = True
        for k in s.mem.seen:
            if k not in told and k not in s.told: s.told.add(k); self.note(t, i, k)
        if was[3] and not c.brake_lo and s.closed is None:
            s.closed = t
            if m['pulse_age_ms'] > s.lim['health_lapse_ms']: self.note(t, i, 'health wire quiet: brake')
        if c.reset and s.reset is None: s.reset = t; self.note(t, i, 'reset')
        if was[1] and not c.branch: self.note(t, i, 'supply cut')
        if was[2] and not c.contactor: self.note(t, i, 'main contactor dropped')
        f = x.force[i]
        if f and r and bus and c.brake_lo and s.zero is not None:                                                # advice only. Healthy development machines reach 7.2 of the 10.5 N.m while moving (friction of the gear)
            gap = abs(f[1] - r.torque_nm * N); s.odd = (t if s.odd is None else s.odd) if gap > 1.5 + .3 * abs(r.torque_nm * N) + 9. * (abs(v) > .15) else None
            if s.odd is not None and t - s.odd > .05 and ('force', i) not in s.told: s.told.add(('force', i)); self.advice.append((t, i, 'force sensor and motor torque disagree'))

    def seen(self): return [list(s.wo[5:9]) for s in self.j]                                                      # largest healthy readings of track, fast, speed, cross. For tuning only

    FAULTS = dict(processor_dead='pins let go', processor_frozen='pins stay as they were', processor_confused='runs, feeds its timer, decides nothing', power_lost='the board\'s own supply fails', button='somebody presses stop', bus_deaf='hears no answers', limits_huge='its stored limits are far too large', health_open='VALUE: joint. Its health wire breaks',
                  reset_open='VALUE: joint. Its reset lead breaks', stop_wire_grounded='VALUE: joint. Its stop wire always says run', noisy_cable='VALUE: pF a metre between motor and health cable')
    def inject(self, kind, on=True, value=0.):
        if kind not in self.FAULTS: super().inject(kind, on, value)
        if kind == 'limits_huge':
            f = {**self.lim, **{k: 1e9 for k in ('track', 'fast', 'over', 'cross', 'volts', 'amps')}} if on else self.lim
            for s in self.j: lib().wo_init(s.w, arr([f[k] for k in 'track fast over cross volts amps grip_s cut_s host_s calm_s settle_s coast_s'.split()]), (ct.c_int * 4)(*COUNTS)); s.lim['notice_wrong_ms'] = 1e9 if on else walk.STORED['notice_wrong_ms']
        elif kind == 'noisy_cable': self.noise_v = wire_noise_v(value)
        elif on: self.fault[kind] = self.clock() if kind == 'processor_confused' else int(value)
        else: self.fault.pop(kind, None)
    def clock(self): return self.fed
