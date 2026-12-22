"""What hangs on the joint: one stiff link in gravity. OUR SIMULATION. SPDX-License-Identifier: MIT

q = 0 is level, where the load pulls hardest; positive q lifts. A leg with several joints replaces this class: same step(), vectors of the same length."""
import math
import numpy as np


class Link:
    def __init__(self, loads, q0): self.p = loads; self.q = [float(x) for x in q0]; self.qd = [0.] * len(loads); self.qdd = [0.] * len(loads); self.push = [0.] * len(loads); self.work = 0.; self.lost = 0.; self.pushed = 0.; self.e0 = self.stored()
    def gravity(self, i): return -self.p[i]['gravity_nm'] * math.cos(self.q[i])
    def stored(self): return sum(.5 * p['j'] * v * v + p['gravity_nm'] * math.sin(q) for p, q, v in zip(self.p, self.q, self.qd))
    def step(self, h, tau):
        for i, (p, T) in enumerate(zip(self.p, tau)):
            v0 = self.qd[i]; mid = self.q[i] + .5 * h * v0; a = (T + self.push[i] - p['gravity_nm'] * math.cos(mid) - p['drag'] * v0) / p['j']; v1 = v0 + h * a; d = .5 * h * (v0 + v1)
            self.q[i] += d; self.qd[i] = v1; self.qdd[i] = a; self.work += T * d; self.lost += p['drag'] * v0 * d; self.pushed += self.push[i] * d
