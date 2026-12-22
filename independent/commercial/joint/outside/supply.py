"""Shared branch: battery, cable, branch switch, clamp, diodes, one lumped neighbour. OUR SIMULATION. SPDX-License-Identifier: MIT

Solved in steps of at most 5 us (part.c), which is the clamp's own delay; a short trips the switch in one of them (data sheet: under 1.6 us, STOPBOARD.md).
The drives hold the MEAN voltage of the exchange step. What they really drew, minus what was expected, is put back in the next step, so no charge is lost.
The battery cable's field and the body diode are booked under battery_loss, the suppressor diodes and a planted short under clamp. Left out: inductance of each drive's own lead,
heating of clamp and diodes, precharge, ripple from the bridges.
"""
import ctypes as ct, math
from ..parts import Supply
from .native import arr, lib
DIODE_V = .8                                                       # the open branch transistor conducts backwards: STOPBOARD.md. ESTIMATE of its drop
TVS_OHM = (64.5 - 49.1) / 23.3                                     # SMCJ40A, Vishay 88394 p. 2, as studies/regen/bus.py TVS reads it: 49.1 V at most when it starts, 64.5 V at 23.3 A
PER_DRIVE = 8                                                      # diodes at each heavy drive: studies/package/supply.py


def neighbour(kind, *a):
    """What the other joint on the branch takes, W at time t. Negative: it brakes. ESTIMATES, except the peak: 650 W is what one M8325s leg joint returns at its limit (studies/package/supply.py).
    rest: holds its load. working SEED: moves of 0.3 to 0.6 s, drawing up to 300 W and returning up to 200 W. braking T0 [W [S]]: rest, and one hard stop."""
    if kind == 'rest': return lambda t: 12.
    if kind == 'braking': t0, w, s = (*a, *(650., .1)[len(a) - 1:]); return lambda t: -w * (1 - (t - t0) / s) if t0 <= t < t0 + s else 12.
    if kind == 'working': p, l, f = (a[0] * .61803 % 1) * .6, .3 + .3 * (a[0] * .7548 % 1), .4 + .6 * (a[0] * .5698 % 1); return lambda t: 12. + f * (300. if math.sin(math.tau * (t / (2 * l) + p)) > 0 else 200.) * math.sin(math.tau * (t / (2 * l) + p))
    raise ValueError(kind)


class Branch(Supply):
    def __init__(self, volts=37.8, batt_ohm=.02, cable_h=2e-6, clamp_on=40.8, clamp_off=39.8, clamp_ohm=1., clamp=True, trip_a=160., neighbour_w=lambda t: 0., neighbour_c=1.2e-3, neighbour_ohm=.01, drive_c=(1.2e-3,), lead_ohm=(.01,), diode_v=46.75, diodes=True):
        self.nw, self.nc = neighbour_w if callable(neighbour_w) else neighbour(*neighbour_w), neighbour_c; self.C, self.R = list(drive_c), list(lead_ohm); n = len(self.C) + 1
        self.p = arr([volts, batt_ohm, cable_h, clamp_on, clamp_off, clamp_ohm, trip_a, neighbour_c, neighbour_ohm, diode_v if diodes else 1e9, TVS_OHM / PER_DRIVE / n, DIODE_V, 0.]); self.s = arr([0., volts, 0., 0.]); self.o = arr([0.] * 11); self.clamp = 1 if clamp else 0
        self.v = volts; self.refuse = self.gone = self.stuck = False; self.owed = self.expect = self.batt_a = self.clamp_a = self.neigh_a = self.diode_a = 0.; self.last = None; self.e = dict(battery=0., battery_loss=0., clamp=0., neighbour=0., drives=0.); self.top = volts; self.heat = self.diode_j = 0.; self.duty = 0.
    @property
    def E(self): return self.p[0]                                     # battery voltage; may be set
    @E.setter
    def E(self, v): self.p[0] = v
    vn = property(lambda s: s.s[1]); tripped = property(lambda s: bool(s.s[3])); clamping = property(lambda s: s.duty > 0)

    def solve(self, t, h, drives, lines):
        n = len(drives); C, R = ((x * n)[:n] for x in (self.C, self.R)); caps = [d[0] for d in drives]
        inner = [a - c * (v - w) / self.last[0] for a, c, v, w in zip(self.last[1], C, caps, self.last[2])] if self.last and len(self.last[1]) == n else [0.] * n      # what each drive's bridge took last step, its own capacitor aside
        path = int((lines.switch or self.stuck) and lines.contactor) | 2 * lines.contactor | 4 * self.refuse | 8 * self.gone; self.caps = caps; o = self.o
        lib().sup(self.p, self.s, n, arr(caps), arr(inner), arr(C), arr(R), (ct.c_int * n)(*(int(bool(d[2])) for d in drives)), self.owed, self.nw(t), path, 2 if lines.clamp_test and self.clamp else self.clamp, h, o)
        self.v, self.batt_a, self.clamp_a, self.diode_a, self.neigh_a, self.expect = o[0], o[1], o[2], o[3], o[4], o[5]; self.top = max(self.top, o[6]); self.heat += o[7]; self.diode_j += o[8]; self.duty = o[9]; return self.v

    def settle(self, h, amps):
        self.owed += self.expect - sum(amps); self.last = (h, list(amps), self.caps); e = self.e; e['battery'] += self.E * self.batt_a * h; e['battery_loss'] += (self.E - self.v) * self.batt_a * h
        e['clamp'] += self.v * (self.clamp_a + self.diode_a) * h; e['neighbour'] += self.v * self.neigh_a * h; e['drives'] += self.v * sum(amps) * h

    FAULTS = dict(battery_refuses='takes no charge, still gives current', battery_lost='connector out: neither takes nor gives', clamp_dead='never conducts', clamp_stuck='conducts all the time', switch_stuck='the branch transistor never opens', diodes_missing='no suppressor diodes at the drives', lost='as battery_lost', sag='battery voltage falls to VALUE', short='VALUE ohm across the branch')
    def inject(self, kind, on=True, value=0.):
        if kind == 'battery_refuses': self.refuse = on
        elif kind in ('battery_lost', 'lost'): self.gone = on
        elif kind == 'clamp_dead': self.clamp = 0 if on else 1
        elif kind == 'clamp_stuck': self.clamp = 2 if on else 1
        elif kind == 'switch_stuck': self.stuck = on
        elif kind == 'diodes_missing': self.p[9] = 1e9 if on else 46.75
        elif kind == 'sag': self.full = getattr(self, 'full', self.E); self.E = value if on else self.full
        elif kind == 'short': self.p[12] = value if on else 0.
        else: super().inject(kind, on, value)

    def truth(self): return dict(branch_v=self.v, batt_a=self.batt_a, clamp_a=self.clamp_a, clamping=self.clamping, tripped=self.tripped, neigh_a=self.neigh_a, diode_a=self.diode_a)
    def energy(self): return dict(self.e)
    def pins(self): return dict(clamp_gate=self.duty > 0, neighbour_a=self.neigh_a)      # what the stop board's own wires show: the clamp's gate, and the current the neighbour drive reports on the bus
