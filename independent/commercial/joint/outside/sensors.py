"""Second angle sensor after the gears, and the joint force sensor. OUR SIMULATION. SPDX-License-Identifier: MIT

Angle: MPS MA600, one pulse a millisecond whose width is the angle, 12 bit (Rev 1.0 p. 7, studies/stopspec/parts.tsv). A pulse is known only when it ends: 1 ms late.
  0.015 degree RMS noise at most, 0.06 degree left after calibration (studies/torquecell/sources.csv ma600_noise, ma600_inl_cal), laid out here as one and two waves a turn.
Force: a bought 100 N.m flange, ATO-DYJN-103, between gear and link (sources.csv flange_*): 0.3 % bend, 0.1 % hysteresis (left out), overload 120 % safe and 150 % at most.
  Read 1000 times a second and 1 ms late; noise 2e-4 of full scale (studies/torquecell/simulate.py), 0.5 % scale error and 0.2 N.m zero error left after calibration: ESTIMATES. Clips at 150 %.
It sees the gear's torque, so also what the moving link pushes back, but not the motor. The motor angle sensor is inside the drive.
"""
import math
import numpy as np
from ..parts import Sensor
FORCE_FS = 100.


class Sampled(Sensor):
    """Takes `pick(truth)` every `every` seconds and hands it out `late` seconds after that. shape: the sensor's own repeatable error, a function of the true value."""
    def __init__(self, pick, every=1e-3, late=1e-3, noise=0., step=0., zero=0., seed=1, scale=1., shape=None, top=math.inf):
        self.pick, self.every, self.late, self.noise, self.lsb, self.zero, self.scale, self.shape, self.top = pick, every, late, noise, step, zero, scale, shape, top; self.r = np.random.default_rng([seed, 77]); self.k = 0; self.q = []; self.held = None; self.mode = None; self.value = 0.
    def sample(self, t, truth):
        while self.k * self.every <= t + 1e-9:
            u = self.pick(truth); x = self.scale * u + (self.shape(u) if self.shape else 0.) + self.zero + self.noise * self.r.standard_normal() * (self.value if self.mode == 'noisy' else 1.) + (self.value if self.mode == 'offset' else 0.); x = min(self.top, max(-self.top, x)); x = round(x / self.lsb) * self.lsb if self.lsb else x
            if self.mode == 'freeze': x = self.held if self.held is not None else x
            else: self.held = x
            if self.mode != 'dead': self.q.append((self.k * self.every, x))
            self.k += 1
        while len(self.q) > 1 and self.q[1][0] + self.late <= t + 1e-9: self.q.pop(0)
    def read(self, t): return self.q[0] if self.q and self.q[0][0] + self.late <= t + 1e-9 else None

    FAULTS = dict(freeze='repeats its last value', dead='no more pulses', offset='VALUE added, rad or N.m: a slipped magnet, a bent flange', noisy='VALUE times its noise')
    def inject(self, kind, on=True, value=0.):
        if kind not in self.FAULTS: super().inject(kind, on, value)
        self.mode, self.value = (kind, value) if on else (None, 0.)


def angle(seed=1):
    a, b, c = np.random.default_rng([seed, 78]).uniform(0, math.tau, 3); e = math.radians(.06) / 1.4
    return Sampled(lambda s: s['q'], noise=math.radians(.015), step=math.tau / 4096, seed=seed, shape=lambda q: e * (math.sin(q + a) + .4 * math.sin(2 * q + b)))


def force(seed=2, zero=None):
    r = np.random.default_rng([seed, 79]); z = .2 * r.uniform(-1, 1) if zero is None else zero; b = .003 * FORCE_FS * r.uniform(-1, 1)
    return Sampled(lambda s: s['gear_nm'], noise=2e-4 * FORCE_FS, zero=z, seed=seed, scale=1 + .005 * r.uniform(-1, 1), shape=lambda x: 4 * b * x / FORCE_FS * (1 - abs(x) / FORCE_FS), top=1.5 * FORCE_FS)
