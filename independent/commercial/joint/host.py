"""The robot computer: plans the motion, sends orders 500 times a second, listens to the answers. OUR MODEL. SPDX-License-Identifier: MIT

It sees bus answers, the joint angle sensor at start-up, and the stop board's message. It knows the nominal load, not the machine's own."""
import math
from dataclasses import dataclass, field
EVERY, BUS_S, TOLD_S, SLOW = 2e-3, 3e-4, 2e-3, 100.              # s between orders; s for a frame to arrive (OUR CHOICE, twin/README.md measured 0.3 ms from frame to current); s until it hears of a stop; rad/s2 when it then slows down (studies/package/spec.py STOP_ACC)


def minjerk(u): u = min(max(u, 0.), 1.); return u**3 * (10 - 15 * u + 6 * u * u), 30 * u * u * (1 - u)**2, 60 * u * (1 - u) * (1 - 2 * u)


@dataclass
class Job:
    """One piece of work. moves: per joint [(start, seconds, to)], in rad at the joint."""
    name: str; q0: list; moves: list; end: float; release: float = .03; push: list = field(default_factory=list)      # push: [(t, joint, N.m)], outside torque from then on
    def plan(self, i, t):
        q, v, a = self.q0[i], 0., 0.
        for t0, dur, to in self.moves[i]:
            if t < t0: break
            p, dp, ddp = minjerk((t - t0) / dur); live = t < t0 + dur; q, v, a = q + (to - q) * p, (to - q) * dp / dur * live, (to - q) * ddp / dur**2 * live
        return q, v, a


class Host:
    def __init__(self, job, machines, nominal): self.job, self.N, self.nom = job, [m['joint']['gear']['ratio'] for m in machines], nominal; self.k = 0; self.zero = [None] * len(machines); self.halt = None; self.told = None; self.at = None; self.silent = False
    def hear(self, t, stop_t, replies):
        if self.told is None and stop_t is not None and t >= stop_t + TOLD_S: self.told = t
        if self.told is None and any(r.fault for r in replies): self.told = t
    def orders(self, t, reports, angles):
        """[(joint, arrival time, command)] at the instants the robot computer sends, else []."""
        if t < self.k * EVERY - 1e-9: return []
        self.k += 1; out = []
        if self.silent: return []
        if self.told is not None and self.halt is None: self.halt = [self.job.plan(i, t)[:2] for i in range(len(self.N))]; self.at = t
        for i, N in enumerate(self.N):
            if self.zero[i] is None:
                if reports[i] is None or angles[i] is None: continue
                self.zero[i] = math.tau * round((reports[i].pos_rad - N * angles[i][1]) / math.tau)                       # which turn the drive began in. The angle within a turn is calibration, taken as known
            if self.halt is None: q, v, a = self.job.plan(i, t)
            else: q0, v0 = self.halt[i]; s = min(t - self.at, abs(v0) / SLOW); d = math.copysign(SLOW, v0); q, v, a = q0 + v0 * s - .5 * d * s * s, v0 - d * s, 0.
            n = self.nom[i]; ff = n['load']['gravity_nm'] * math.cos(q) + (n['load']['j'] + n['joint']['motor']['rotor_j'] * N * N) * a
            out.append((i, t + BUS_S, dict(mode='position', pos_rad=q * N + self.zero[i], vel_rad_s=v * N, ff_nm=ff / N, joint=i, joint_rad=q, joint_rad_s=v)))
        return out
    def inject(self, kind, on=True, value=0.):
        if kind != 'silent': raise KeyError(kind)
        self.silent = on
