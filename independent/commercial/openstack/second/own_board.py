"""An example of a third drive: what a board of your own has to do on its side of the bus. SPDX-License-Identifier: MIT. OUR SIMULATION.

Between the two marked lines is all that the interface asks of your firmware, with openwire.py as its message layout. Below it stands our short
motor and gear model (openstack/twin, level "joint"), playing the electronics. No such board exists."""
import math
from . import openwire as ow


class OwnBoard:
    """push(t, id, data): a message arrives. pop() -> [(t, id, data)]: what it sends. core: something with command(t, dict) and report().
    broken: names of mistakes to plant, so that conform.py can be shown to find them."""
    def __init__(self, core, number, k_full, d_full, broken=()):
        self.core, self.id, self.kf, self.df, self.broken = core, number, k_full, d_full, set(broken); self.hold = dict(k=0., d=0., most=0., expiry_s=.1); self.state, self.n, self.out = ow.OFF, 0, []; self.heard = -math.inf

    # ---- the firmware's part begins ----
    def push(self, t, id, data):
        if id & 0xff != self.id: return
        try: kind, m = id >> 8, ow.read(id >> 8, data)
        except ValueError: return                                       # not for us
        if kind == ow.HOLD: self.hold = m; return                       # stiffness, damping, torque limit, expiry
        if kind != ow.COMMAND: return
        self._look(t)
        if m["mode"] == ow.STOP: self.state = ow.OFF; self.core.command(t, dict(mode="stop"))        # the only way out of EXPIRED and FAULT
        elif m["mode"] == ow.HOLDING:
            if self.state == ow.OFF: self.state = ow.ON
            if self.state == ow.ON: self.heard = t; h = self.hold; self.core.command(t, dict(mode="position", pos_rad=m["pos"], vel_rad_s=m["vel"], ff_nm=m["ff"], kp_scale=self._k(h["k"]) / self.kf, kd_scale=h["d"] / self.df, max_torque_nm=h["most"] if "ceiling" not in self.broken else 1e3, timeout_s=h["expiry_s"] if "expiry" not in self.broken else 1e3))
        r = self.core.report()                                          # what the board measures and believes
        mark = 0 if "mark" in self.broken else m["mark"]; sign = -1 if "sign" in self.broken else 1
        self.out.append((t, ow.ANSWER << 8 | self.id, ow.answer(mark, self.state, r["pos_rad"], r["vel_rad_s"], sign * r["torque_nm"])))
        if self.n % 10 == 0: self.out.append((t, ow.SLOW << 8 | self.id, ow.slow(r["iq_a"], r["bus_v"], r["fet_c"], self._code(r))))
        self.n += 1

    def _look(self, t):
        """Notice an expired command and a fault, and stay there."""
        r = self.core.report()
        if self.state == ow.ON and r["fault"]: self.state = ow.FAULT
        if self.state == ow.ON and t - self.heard > self.hold["expiry_s"] and "expiry" not in self.broken: self.state = ow.EXPIRED
    # ---- the firmware's part ends ----

    def _k(self, k): return k * math.tau if "per_turn" in self.broken else k
    def _code(self, r): return 11 if r["fault"] else 0
    def pop(self): x, self.out = self.out, []; return x
