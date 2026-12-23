"""Fits the extra rules to the joint of ../../joint without touching a file there. SPDX-License-Identifier: MIT

board(rules) is the joint's stop board plus rules.c. fitted(rules, ...) swaps it in for one run. With no rules and repaired=False every run is bit for bit the joint's own (test).
number=True: the robot computer puts a running number into every order. The joint of today has none."""
import contextlib, copy, math
from dataclasses import replace
import numpy as np
from ...joint import core, host as core_host
from ...joint.cases import play
from ...joint.outside import boards
from . import rules as R
Base, BaseHost, BaseRig, BaseAround = boards.StopBoard, core.Host, play.Rig, play.Board


def board(rules, keep, now=R.NOW, warns=R.WARNS):
    class WatchBoard(Base):
        def __init__(self, joints=1, **k): super().__init__(joints, **k); self.more = [R.Watch(rules) if rules else None for _ in range(joints)]; self.rows = [[] for _ in range(joints)]; self.oldest = None; keep.append(self)

        def think(self, t, i, s, x, watch):
            """x is what the board can see: nothing else is used here."""
            if watch:
                a, f, r = x.angle[i], x.force[i], s.reply; new = r is not None and r is not s.used; o = s.order[1] if s.order else {}; pin = self.pins() if self.pins else {}
                row = [t, s.armed, x.branch_v * (1 + self.err[1]), x.branch_a * (1 + self.err[0]), pin.get('neighbour_a', 0.), a[1] if a else 0., f[1] if f else math.nan, t - f[0] if f else math.nan, s.fresh, s.order[0] if s.order else 0., o.get('joint_rad', 0.), o.get('joint_rad_s', 0.), o.get('ff_nm', 0.), o.get('number', math.nan),
                       new, *((r.mode, r.torque_nm, r.iq_a, r.bus_v, r.vel_rad_s) if r else (0, 0., 0., 0., 0.))]
                self.rows[i].append(row)
                if self.more[i]:
                    for k in self.more[i].step(row):
                        if s.armed and s.closed is None and self.latch:
                            if k in warns:                                       # advice is what the board tells the robot computer. It is not the log, stops nothing and counts as noticed by nobody
                                if (R.RULES[k], i) not in s.told: s.told.add((R.RULES[k], i)); self.advice.append((t, i, R.RULES[k]))
                                continue
                            s.closed = t; self.close(s); self.note(t, i, R.RULES[k])
                            if k in now: self.reset(s)
            super().think(t, i, s, x, watch)
    return WatchBoard


class Numbered(BaseHost):
    """The robot computer with a running number in every order. late: number -> s that this order takes longer on its way; no order overtakes another, and in a queue they follow 0.3 ms apart (host.BUS_S). Fault `plan_stuck`: the plan stands still but the sending loop runs on, number included."""
    n, late, free, sent, stuck = 0, None, 0., None, None
    def orders(self, *a):
        out = super().orders(*a)
        if not out: return out
        self.n += 1
        if self.stuck: out = [(i, at, dict(c)) for (i, at, _), c in zip(out, self.stuck)]
        self.sent = [dict(c) for _, _, c in out]
        for _, _, c in out: c['number'] = float(self.n)
        if self.late: self.free = max(self.free + core_host.BUS_S, max(at for _, at, _ in out) + self.late(self.n)); out = [(i, max(at, self.free), c) for i, at, c in out]
        return out
    def inject(self, kind, on=True, value=0.):
        if kind != 'plan_stuck': return super().inject(kind, on, value)
        self.stuck = self.sent if on else None


def slow_bus(seed, share=.01, lo=.002, hi=.008):
    """One order in a hundred takes 2 to 8 ms longer, those behind it queue. OUR CHOICE: how often a real bus or computer is late is unknown."""
    g = np.random.default_rng(seed); return lambda n: g.uniform(lo, hi) if g.random() < share else 0.


VOLT_ERR, VOLT_NOISE, VOLT_STEP = .01, .05, .1                      # share, V rms: ESTIMATES of the drive's voltage divider and converter. Step of a 16 bit answer: vendor/moteus/fw/moteus_controller.cc ScaleVoltage


class Rig(BaseRig):
    """Two repairs of the joint, both found here and used for today's board and for ours alike:
    1. The answer's voltage. The joint hands out the drive's slowly filtered voltage. The maker's program answers with the last reading (moteus_controller.cc, Register::kVoltage: bus_V). OUR MODEL: own capacitor, 1 % error of the divider, noise, 0.1 V steps.
    2. A cut supply wire. The joint's supply went on charging the capacitor behind the cut, so the board saw a current that cannot be there and stopped for it."""
    def __init__(self, *a, **k):
        super().__init__(*a, **k); wires, solve = self.drives, self.supply.solve
        def cut(t, h, drives, lines): return solve(t, h, [(v, r, on and 'lead_cut' not in d.on) for (v, r, on), d in zip(drives, wires)], lines)
        self.supply.solve = cut
        for d, m in zip(self.drives, self.m): self.answer(d.inner, np.random.default_rng([m['seed'], 401]))

    @staticmethod
    def answer(d, g):
        ask, off = d.report, 1 + VOLT_ERR * g.uniform(-1, 1)
        def report():
            r = ask(); return r and replace(r, bus_v=VOLT_STEP * round((d.truth()['cap_v'] * off + VOLT_NOISE * g.standard_normal()) / VOLT_STEP))
        d.report = report


class Around(BaseAround):
    """play.Board copies every wire at every step in case they get stuck. Copying at the moment they do gives the same run a fifth faster."""
    def begin(self, kind, value): self.held = copy.deepcopy((self.inner.lines, self.inner.branch))
    def step(self, h, x): return self.held if 'lines_stuck' in self.on else self.inner.step(h, x)


@contextlib.contextmanager
def fitted(rules=None, number=True, repaired=True, late=None, **k):
    """While open, joints are built with our board. -> the list of boards made; core.Rig makes some that it never uses: see used(). One process, one thread."""
    keep = []; boards.StopBoard, core.Host, play.Rig, play.Board = board(rules, keep, **k), type('Late', (Numbered,), dict(late=late and staticmethod(late))) if number else BaseHost, Rig if repaired else BaseRig, Around
    try: yield keep
    finally: boards.StopBoard, core.Host, play.Rig, play.Board = Base, BaseHost, BaseRig, BaseAround


def used(made): return next((b for b in reversed(made) if b.rows[0]), None)
def readings(b, i=0): return np.array(b.rows[i], float)
