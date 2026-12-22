"""Power-off brake on the motor shaft, with its coil. OUR SIMULATION of mayr ROBA-servostop size 80. SPDX-License-Identifier: MIT

Maker (B.8981.EN): p. 15 at least 4 N.m, up to +75 %, 10 % less over 60 C; 24 V opens, 8 V holds, coil 9.55 ohm. p. 18: torque starts 15 ms and reaches 90 % 20 ms after
switch-off if the coil may rise to 1200 V, 60 and 90 ms through a diode, all +-20 %; opens in 70 ms, twice that when worn. The coil's inductance, and the currents at which
it lets go, are studies/stopspec/circuits.py's ESTIMATES from those four times. So here the current falls first, against the 68 V of the SMCJ58A clamp, and the maker's times follow.
`grip_s` is the healthy time to 90 % from the holding current: 24.3 to 31.9 ms (stopspec/circuits.json). A coil that carries more current, or a clamp that fails, makes it later.
`squeezed`: the jobs start 0.03 s after power-up, so the coil is taken as open and settled at once. False: 70 ms to open, and 0.6 s until a stop is quick again.
Left out: slower opening against a load, torque rising with speed, heat. One stop here is about 5 J; the maker allows 200 J, 1000 times (p. 16), so ordinary stops do not wear it.
"""
import math, sys
from ...bench import bm
from ..parts import Brake
sys.path.append(str(bm.TOP)) if str(bm.TOP) not in sys.path else None
from studies.stopspec import circuits                              # noqa: E402  it is written to be run from independent/commercial
M = circuits.MAYR[80]; T11, T90, OPEN_S, OVER_S = 1e-3 * M['fast'], 1e-3 * M['t90'], 70e-3, 140e-3; CLAMP_V, DIODE_V = 68., .8


class PowerOffBrake(Brake):
    def __init__(self, nm=4., grip_s=28e-3, drop=.5, squeezed=True, worn=0.):
        c = circuits.coil(80, drop); self.r, self.tau, self.hold, self.levels = c['r'], c['l'] / c['r'], c['i'], (drop * c['i'], c['level'] * c['i']); self.nm, self.grip_s, self.squeezed, self.worn = nm, grip_s, squeezed, worn
        self.slow = grip_s / (T90 + self.fall(self.levels[1], self.hold, CLAMP_V)); self.i = 0.; self.off_t = -1.; self.on_t = None; self.at = [-1., -1.]; self.mode = None; self.share = 1.; self.now = nm
    def fall(self, to, start, volts): return self.tau * math.log((start * self.r + volts) / (to * self.r + volts)) if start > to else 0.

    def torque(self, t, h, coil):
        m = self.mode; fed = coil and m != 'coil_open'
        if fed:
            if self.on_t is None: self.on_t, self.off_t = t, None; self.i = self.hold if self.squeezed else self.i
            u = 24. if m == 'plus_stuck_on' or (not self.squeezed and t - self.on_t < OVER_S) else 8.; self.i = u / self.r + (self.i - u / self.r) * math.exp(-h / self.tau); a = OPEN_S * (1 + self.worn); s = t + h - self.on_t
            x = 0. if self.squeezed else min(1., max(0., 1 - .9 * (s - .8 * a) / (.2 * a)))
        else:
            v = DIODE_V if m == 'minus_stuck_on' else CLAMP_V - 24. if m == 'plus_stuck_on' else CLAMP_V                     # one switch still closed: the current goes round through a diode, or is helped on by the 24 V rail
            if self.off_t is None: self.off_t, self.on_t = t, None; self.at = [t + self.fall(l, self.i, v) for l in self.levels]
            self.i = max(0., (self.i + v / self.r) * math.exp(-h / self.tau) - v / self.r); a, b = (self.off_t + self.slow * (c - self.off_t + d) for c, d in zip(self.at, (T11, T90)))
            x = min(1., max(0., .9 * (t + .5 * h - a) / (b - a)))
        x = 0. if m == 'no_grip' else 1. if m == 'does_not_open' else x; self.now = x * self.nm * self.share; return self.now

    FAULTS = dict(no_grip='no friction at all', weak='VALUE: share of its torque left', does_not_open='grips all the time', coil_open='coil wire broken: closes by itself', minus_stuck_on='minus switch stuck: about 90 to 108 ms to grip', plus_stuck_on='plus switch stuck: 24 V on the coil for ever, slower')
    def inject(self, kind, on=True, value=0.):
        if kind == 'weak': self.share = value if on else 1.
        elif kind in self.FAULTS: self.mode = kind if on else None
        else: super().inject(kind, on, value)
    def truth(self): return dict(brake_nm=self.now, coil_a=self.i)
    def pins(self): return dict(brake_a=self.i if self.on_t is not None else 0.)      # the resistor under the minus switch: sees the coil only while that switch is closed
