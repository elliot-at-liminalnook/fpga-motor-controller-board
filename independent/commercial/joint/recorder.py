"""The recorder on the stop board: keeps what happened BEFORE a stop. SPDX-License-Identifier: MIT

It stores only what the board can see (BoardIn) and what it ordered. The plant's true states go into Trace, a separate store for the scorer."""
import json
from collections import deque
import numpy as np


class Recorder:
    """A ring of rows, one a millisecond. `before` seconds stay when the board first acts, and `after` seconds more are added. Then it stops by itself."""
    def __init__(self, before=.5, after=.25, every=1e-3): self.every, self.after = every, after; self.ring = deque(maxlen=round(before / every)); self.tail = []; self.trigger = None; self.k = 0; self.names = None
    def step(self, x, lines, branch, first):
        if x.t < self.k * self.every - 1e-9 or (self.trigger is not None and x.t > self.trigger + self.after): return
        self.k += 1
        if self.trigger is None and first is not None: self.trigger = first
        r = dict(t=x.t, branch_v=x.branch_v, branch_a=x.branch_a, switch=float(branch.switch))
        for i, l in enumerate(lines):
            p = f'j{i}.'; o = self.last_order.get(i) if hasattr(self, 'last_order') else None; a = self.last_reply.get(i) if hasattr(self, 'last_reply') else None
            r.update({p + 'pulse_age_ms': 1e3 * (x.t - x.edge_t[i]) if x.edge_t[i] >= 0 else -1., p + 'angle': x.angle[i][1] if x.angle[i] else np.nan, p + 'force': x.force[i][1] if x.force[i] else np.nan, p + 'coil': float(l.coil), p + 'reset': float(l.reset), p + 'stop_open': float(l.stop_open),
                      p + 'order_rad': o['joint_rad'] if o else np.nan, p + 'order_rad_s': o['joint_rad_s'] if o else np.nan, p + 'said_mode': a.mode if a else -1., p + 'said_fault': a.fault if a else -1., p + 'said_rad': a.pos_rad if a else np.nan, p + 'said_nm': a.torque_nm if a else np.nan})
        self.names = self.names or list(r); (self.ring if self.trigger is None else self.tail).append(list(r.values()))
    def hear(self, orders, replies):
        self.last_order = getattr(self, 'last_order', {}); self.last_reply = getattr(self, 'last_reply', {})
        for _, c in orders: self.last_order[c['joint']] = c
        for r in replies: self.last_reply[r.joint] = r
    def rows(self): return np.array(list(self.ring) + self.tail)
    def save(self, path, log=()): np.savez_compressed(path, rows=self.rows(), names=np.array(self.names), trigger=np.nan if self.trigger is None else self.trigger, log=json.dumps(list(log)))


class Trace:
    """The truth, for scoring only."""
    def __init__(self, every=2.5e-4): self.every, self.k, self.r, self.names = every, 0, [], None
    def step(self, t, row):
        if t >= self.k * self.every - 1e-9: self.k += 1; r = row(); self.names = self.names or list(r); self.r.append(list(r.values()))
    def table(self): a = np.array(self.r, float); return {n: a[:, i] for i, n in enumerate(self.names)}
