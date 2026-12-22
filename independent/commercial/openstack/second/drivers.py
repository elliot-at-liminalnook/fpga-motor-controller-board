"""THE DRIVE-NEUTRAL INTERFACE, and what turns it into each drive's own messages. SPDX-License-Identifier: MIT

What a script sends every cycle and what it gets back is interface/core.py: Command and State, in SI units at the gear output.
Three things were moteus habits and are made neutral here:

  stiffness   A joint file states the joint's full stiffness (N.m/rad) and damping (N.m.s/rad) at the gear output. A command carries a share of
              each. The driver must deliver share x full in those units, whatever the drive's own gains are called.
  state       OFF 0, FAULT 1, HOLDING 10, EXPIRED 11 (the numbers interface/bot.py already tests). The driver translates.
  Card        What the drive can and cannot do. Printed with every result, and checked by conform.py.

A driver is a core.Joint with: card, caps, _start, _off, poll, _encode, _decode (see core.py) and mine(frame)."""
import math, struct
from dataclasses import asdict, dataclass
from ..interface.core import BadFrame, Caps, Fault, Frame, Joint, Mode, State
from ..interface.drive import FAULT as MOTEUS_FAULT, Moteus
from . import openwire as ow
OFF, FAULTED, HOLDING, EXPIRED = 0, 1, 10, 11
TAU = 2 * math.pi


@dataclass(frozen=True)
class Card:
    """Every field must be stated. conform.py tries to prove each one wrong."""
    name: str
    law: str                 # where stiffness lives: 'drive' (law in the drive), 'host' (this computer works out the torque)
    gains: str               # stiffness and damping can change: 'every command', 'set-up only'
    takes: tuple             # what may stand beside the target angle: 'velocity', 'torque'
    ceiling: str             # torque limit: 'every command', 'set-up only', 'host only'
    expiry: str              # when commands stop: what the joint does: 'limp', 'resists motion', 'keeps going'
    expiry_told: bool        # the drive says that its time ran out
    latched: bool            # after an expiry or fault the drive stays off until told to start again
    marked: bool             # an answer says which command it answers
    fault_every_answer: bool
    off_told: bool           # the drive says whether it is switched on
    hears_slip: bool         # notices a position sensor that slipped or froze
    licence: str
    bus: str
    bits_per_cycle: int      # on the bus, one joint, one cycle, worst case. 0: not worked out here


def can_bits(n):
    """One classic CAN message with a 29-bit identifier and n data bytes, worst-case bit stuffing, 3 idle bits included: 54 + 8n bits can be stuffed,
    13 cannot, and at worst one bit is added after the first five equal bits and then every four. Checked bit by bit in the tests."""
    return 54 + 8 * n + 13 + (54 + 8 * n - 1) // 4


class MoteusJoint(Moteus):
    """moteus as openstack/interface already speaks to it. Only the card is new."""
    card = Card("moteus", "drive", "every command", ("velocity", "torque"), "every command", "resists motion", True, True, True, True, True, False, "Apache-2.0", "CAN FD", 0)
    def mine(self, f): return f.port == self.port and f.id >> 8 & 0x7f == self.spec.id


# vendor/bldc/datatypes.h:145-179, in order. Every code has a neutral name.
VESC_FAULT = dict(enumerate([Fault.NONE, Fault.VOLTAGE, Fault.VOLTAGE, Fault.DRIVER, Fault.OVERCURRENT, Fault.OVERTEMP, Fault.OVERTEMP, Fault.DRIVER, Fault.DRIVER, Fault.VOLTAGE, Fault.DRIVER,
    Fault.ENCODER, Fault.ENCODER, Fault.ENCODER, Fault.CONFIG, Fault.DRIVER, Fault.DRIVER, Fault.DRIVER, Fault.DRIVER, Fault.DRIVER, Fault.ENCODER, Fault.ENCODER, Fault.ENCODER, Fault.CONFIG, Fault.CONFIG,
    Fault.ENCODER, Fault.ENCODER, Fault.DRIVER, Fault.ENCODER, Fault.DRIVER, Fault.ENCODER, Fault.MOTION, Fault.MOTION, Fault.MOTION, Fault.CONFIG]))
HOST = 0x7e                                        # our own number on the bus, our choice


class Vesc(Joint):
    """Common half of the two ways a VESC can be used as delivered. The drive broadcasts STATUS_1, _4 and _5 by itself (comm_can.c:1216-1263) and is
    asked for its fault and its time-out in turn (commands.c:384-483). No message says that the bridge is on, so HOLDING means: we commanded it,
    it is still talking, and it reported neither. div: the firmware's p_pid_ang_div.
    Its broadcasts prove that it talks, not that it listens. Only an answered question proves that, so `heard` keeps when the last answered question left,
    and run.Bot calls the drive lost once that is older than the time-out. Our questions carry a mark in the ten bits of the mask that ask for nothing."""
    ask_every = 5                                   # cycles between questions, fault and time-out in turn: each is 20 ms old at most at 500 Hz

    def __init__(self, spec, port=0, need="light"):
        super().__init__(spec, need); self.port, self.tag, self.n, self.v = port, 0, 0, {}; self.turn = self.near = None; self.code, self.late, self.asked = 0, False, False; self.clock, self.heard, self.open = 0., None, {}
        self.div = spec.gear if self.card.law == "drive" else 1.; self.kt = spec.torque_per_amp / spec.gear

    def mine(self, f): return f.port == self.port and (f.id & 0xff == self.spec.id or f.id == 8 << 8 | HOST and f.data[:1] == bytes([self.spec.id]))
    def _f(self, kind, d): return Frame("can", d, kind << 8 | self.spec.id, False, self.port)
    def poll(self):
        self.n += 1
        if self.n % self.ask_every: return []
        i = self.n // self.ask_every; m = i % 1024; self.open[m] = self.clock; return [self._f(8, bytes([HOST, 0, 50]) + (m << 22 | 1 << (15 if i & 1 else 21)).to_bytes(4, "big"))]
    def _start(self, mode): self.code, self.late = 0, False; return self._off()
    def _off(self): self.asked = False; return [self._f(1, bytes(4))] + self.poll()           # zero current: below cc_min_current the bridge switches off (mcpwm_foc.c:3946-3960)

    def _decode(self, f, now):
        k, d = f.id >> 8, f.data
        try:
            if k == 9:
                rpm, i, duty = struct.unpack(">ihh", d); self.v.update(vel=rpm / self.spec.extra["pole_pairs"] * TAU / 60, iq=i / 10 * (1 if duty >= 0 else -1))      # the sent current is positive when the motor DRAWS power (mcpwm_foc.c:1187), so its sign needs the duty's
            elif k == 27: self.v["volts"] = struct.unpack(">ihh", d)[1] / 10
            elif k == 8:
                mask = int.from_bytes(d[3:7], "big"); t = self.open.pop(mask >> 22, None); mask &= 0x3fffff
                if t is None: raise BadFrame("an answer to nothing we asked")
                self.heard = max(t, self.heard or 0.)
                if mask == 1 << 15: self.code = d[7]
                elif mask == 1 << 21: self.late = bool(d[7] & 1)
            elif k == 16:
                hot, _, _, p = struct.unpack(">hhhh", d); a = p / 50 % 360; self.turn = (0. if self.near is None else self.turn) + math.remainder(a - (self.near if self.near is not None else 0.), 360); self.near = a
                if "vel" not in self.v: return None
                s = self.spec; fault = Fault.TIMEOUT if self.late and self.asked else VESC_FAULT.get(self.code, Fault.UNKNOWN); mode = FAULTED if self.code else EXPIRED if self.late and self.asked else HOLDING if self.asked else OFF; iq = self.v["iq"]
                return State(now, self.joint(math.radians(self.turn) * self.div), self.unrate(self.v["vel"]), s.sign * iq * s.torque_per_amp, s.sign * iq, self.v.get("volts"), hot / 10, fault, self.code, mode)
        except struct.error: raise BadFrame("wrong length")
        return None


class VescPosition(Vesc):
    """The firmware's own position loop. Its gains are fixed at set-up, it takes nothing beside the angle, and the message has no torque limit."""
    card = Card("VESC, own position loop", "drive", "set-up only", (), "set-up only", "resists motion with a constant current, if set", True, False, False, False, False, False, "GPL-3.0-or-later", "CAN 1 Mbit/s", can_bits(4) + 2 * can_bits(8) + math.ceil((can_bits(7) + can_bits(8)) / 5 + can_bits(8) / 10))
    caps = Caps("VESC position", "can", frozenset((Mode.POSITION,)), "current", "setup", .1, False, True, False, True, feedforward=False, unheld=((Mode.POSITION, "velocity limit"),))
    def __init__(self, spec, port=0, need="light"): super().__init__(spec, need=need, port=port); self.spec.accept |= {"velocity limit"}; self.dropped = {"velocity": 0, "torque": 0}
    def command(self, c, now):
        """The scripts send speed and torque with every target. A drive that cannot take them gets the angle alone, and the loss is counted, not hidden.
        A share of stiffness other than 1 is refused: that would be a different joint."""
        if c.mode is Mode.POSITION: self.dropped["velocity"] += c.velocity != 0; self.dropped["torque"] += c.torque != 0; c = type(c)(c.mode, c.position, 0., 0., c.stiffness, c.damping)
        return super().command(c, now)
    def _encode(self, c, now): self.asked = True; return [self._f(4, struct.pack(">i", round(math.degrees(self.shaft(c.position)) / self.div % 360 * 1e6)))] + self.poll()


class VescHost(Vesc):
    """This computer works out the torque from the last answer and sends a current. Everything a command can say is honoured, but one bus trip and one cycle late."""
    card = Card("VESC, torque from this computer", "host", "every command", ("velocity", "torque"), "host only", "limp", True, False, False, False, False, False, "GPL-3.0-or-later", "CAN 1 Mbit/s", VescPosition.card.bits_per_cycle)
    caps = Caps("VESC current", "can", frozenset((Mode.TORQUE, Mode.POSITION)), "current", "setup", .1, True, True, True, True, feedforward=True)
    def _encode(self, c, now):
        s, e = self.spec, self.spec.extra; tau = c.torque
        if c.mode is Mode.POSITION: tau += c.stiffness * e["stiffness_nm_rad"] * (c.position - self.last.position) + c.damping * e["damping_nm_s_rad"] * (c.velocity - self.last.velocity)
        self.asked = True; return [self._f(1, struct.pack(">i", round(1e3 * self.amps(max(-s.limits.torque, min(s.limits.torque, tau))))))] + self.poll()


class OpenWire(Joint):
    """Any drive that speaks openwire.py: our program inside a VESC, or a board of your own."""
    caps = Caps("open wire", "can", frozenset((Mode.TORQUE, Mode.POSITION)), "torque", "command", .01, True, True, True, True, feedforward=True)
    card = Card("open wire", "drive", "every command", ("velocity", "torque"), "every command", "resists motion", True, True, True, True, True, False, "MIT", "CAN 1 Mbit/s", 2 * can_bits(8) + math.ceil(2 * can_bits(8) / 10))
    faults = VESC_FAULT
    def __init__(self, spec, port=0, need="light"): super().__init__(spec, need); self.port, self.tag, self.n, self.held, self.slow = port, 0, 0, None, {}
    def mine(self, f): return f.port == self.port and f.id & 0xff == self.spec.id and f.id >> 8 in (ow.ANSWER, ow.SLOW)
    def _f(self, kind, d): return Frame("can", d, kind << 8 | self.spec.id, False, self.port)
    def poll(self): return [self._f(ow.COMMAND, ow.command(ow.ASK, self.tag))]
    def _start(self, mode): self.held = None; return self._off()
    def _off(self): return [self._f(ow.COMMAND, ow.command(ow.STOP, self.tag))]
    def _encode(self, c, now):
        s, e, g2 = self.spec, self.spec.extra, self.spec.gear**2; only = c.mode is Mode.TORQUE; self.n += 1
        h = ow.hold(0 if only else c.stiffness * e["stiffness_nm_rad"] / g2, 0 if only else c.damping * e["damping_nm_s_rad"] / g2, s.limits.torque / s.gear, s.limits.timeout); new = [self._f(ow.HOLD, h)] if h != self.held or self.n % 10 == 0 else []; self.held = h
        return new + [self._f(ow.COMMAND, ow.command(ow.HOLDING, self.tag, 0. if only else self.shaft(c.position), 0. if only else self.rate(c.velocity), s.sign * c.torque / s.gear))]
    def _decode(self, f, now):
        try: v = ow.read(f.id >> 8, f.data)
        except ValueError as e: raise BadFrame(str(e))
        if f.id >> 8 == ow.SLOW: self.slow = v; return None
        s = self.spec; mode = {ow.OFF: OFF, ow.ON: HOLDING, ow.EXPIRED: EXPIRED, ow.FAULT: FAULTED}[v["mode"]]; code = self.slow.get("fault", 0); fault = Fault.TIMEOUT if mode == EXPIRED else (self.faults.get(code, Fault.UNKNOWN) if code else Fault.UNKNOWN) if mode == FAULTED else Fault.NONE
        return State(now, self.joint(v["pos"]), self.unrate(v["vel"]), s.sign * v["ff"] * s.gear, s.sign * self.slow["iq"] if self.slow else None, self.slow.get("volts"), self.slow.get("temp"), fault, code, mode, v["mark"])


class VescInside(OpenWire):
    """A VESC running our added stiffness law (vesc/side.c). NOT what the maker delivers."""
    card = Card(**{**asdict(OpenWire.card), "name": "VESC with our law added", "licence": "GPL-3.0-or-later"})


class OwnBoard(OpenWire):
    """The example in own_board.py: a third drive that exists only here."""
    card = Card(**{**asdict(OpenWire.card), "name": "example own board"})


DRIVES = {"moteus": MoteusJoint, "vesc_position": VescPosition, "vesc_host": VescHost, "vesc_inside": VescInside, "own_board": OwnBoard}
