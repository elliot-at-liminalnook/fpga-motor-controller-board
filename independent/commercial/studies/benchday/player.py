"""Plays one step: a list of orders, one a millisecond, with limits checked on every answer. The same code runs in front of the virtual joint and in front of a real drive. SPDX-License-Identifier: MIT

A frame is [pos_rad, vel_rad_s, ff_nm, kp_scale, kd_scale, max_torque_nm, mode, coil]: motor side, position counted from where the session began. mode 10 is the maker's position mode, 0 is stop. coil 1 opens the brake.
With both gain scales at 0 the drive makes just the torque ff_nm: that is the maker's documented way to ask for torque.
mode -1 means: send nothing this millisecond.
When a limit is passed the brake is closed at once and the motor only damps for 60 ms, then it is switched off. Three steps raise the arm up to 70 degrees: there only the brake keeps it from swinging back.
A limit is worth nothing when its sensor is dead: every comparison with "not a number" is false. So a missing, frozen or unreadable signal ends the step as well."""
import math
from .steps import NAME, SAY_NOTHING
NAN = math.nan; POS, VEL, FF, KP, KD, TMAX, MODE, COIL = range(8)
LIMITS = dict(turn=.2, speed=1., behind=NAN, volts=(20., 46.), force=60., joint=.05, apart=NAN)      # rad and rad/s at the motor shaft, V, N.m on the flange, rad at the joint sensor, rad between motor / gear ratio and joint sensor. A step may widen them, never leave them out
LOST = 8; SAME = 100      # answers or sensor readings in a row that may be missing, 1 ms each; equal flange readings in a row: a strain gauge always flickers
WHY = dict(silent='the drive did not answer', sensor='the joint sensor or the flange gave no fresh, readable value', apart='motor and joint have moved apart', fault='the drive reports a fault', turn='the motor turned further than this step allows', speed='the motor turned faster than this step allows', behind='the motor is not where it was told to be', volts='the supply left its range', force='more torque on the flange than allowed', joint='the arm moved further than this step allows')


class Player:
    def __init__(self, frames, limits, zero):
        """zero: (motor position at the start of the session, joint angle with the arm hanging)."""
        self.f, self.lim, self.zero = frames, {**LIMITS, **limits}, zero; self.k = 0; self.why = None; self.end = None; self.miss = 0; self.at = None; self.told = None; self.old = [None, None]; self.stale = [0, 0]; self.same = 0; self.last = None

    def next(self, r, angle=None, force=None, ta=None, tf=None):
        """r: dict of the last answer, or None. angle, force: the two sensors; ta, tf: the time of each reading, by whatever clock: it only has to move on. -> the next frame, or None when the step is over."""
        if self.why is None and self.k: self.why = self.look(r, angle, force, ta, tf)
        if self.why is not None:
            self.end = 0 if self.end is None else self.end + 1; hold = self.at if self.at is not None else 0.
            return None if self.end > 90 else [NAN, 0., 0., 0., 1., 1.5, 10, 0] if self.end < 60 else [hold, 0., 0., 0., 0., 0., 0, 0]
        if self.k >= len(self.f): return None
        self.told = self.f[self.k]; self.k += 1; return self.told

    def sensors(self, angle, force, ta, tf):
        """True while both sensors give fresh numbers. A reading may be late by LOST ms, never longer."""
        for i, (x, t) in enumerate(((angle, ta), (force, tf))):
            good = x is not None and t is not None and math.isfinite(x) and math.isfinite(t) and t != self.old[i]; self.stale[i] = 0 if good else self.stale[i] + 1
            if good and i: self.same = self.same + 1 if x == self.last else 0; self.last = x
            self.old[i] = t
        return max(self.stale) <= LOST and self.same < SAME

    def look(self, r, angle, force, ta, tf):
        L = self.lim; quiet = self.told is not None and self.told[MODE] == SAY_NOTHING
        if not self.sensors(angle, force, ta, tf): return 'sensor'
        have = lambda x: x is not None and math.isfinite(x)
        if have(force) and abs(force) > L['force']: return 'force'
        if have(angle) and abs(angle - self.zero[1]) > L['joint']: return 'joint'
        if r is None or not all(have(r[k]) for k in ('pos', 'vel', 'volt', 'fault')): self.miss = 0 if quiet else self.miss + 1; return 'silent' if self.miss > LOST else None
        self.miss = 0; p = self.at = r['pos'] - self.zero[0]
        if r['fault']: return 'fault'
        if abs(p) > L['turn']: return 'turn'
        if abs(r['vel']) > L['speed']: return 'speed'
        if not L['volts'][0] < r['volt'] < L['volts'][1]: return 'volts'
        if have(angle) and abs(p / NAME['ratio'] - (angle - self.zero[1])) > L['apart']: return 'apart'
        if L['behind'] == L['behind'] and self.told is not None and self.told[KP] > 0 and self.told[MODE] == 10 and abs(p - self.told[POS]) > L['behind']: return 'behind'
        return None
