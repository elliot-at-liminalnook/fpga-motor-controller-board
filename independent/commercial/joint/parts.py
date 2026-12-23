"""What every part of the joint must offer. SPEC.md explains the clock, the signs and the order. SPDX-License-Identifier: MIT

A part keeps its own state and is stepped from the time it was last left at to `t_end`. Units are SI: s, rad, N.m, V, A, J.
JOINT side: after the gears. ROTOR side: the motor shaft, as the drive counts it. Positive lifts the load on both sides.
`inject()` and `truth()` are for the fault player and the scorer only. No drive, board, sensor or robot computer may call them or be handed their results.
"""
from dataclasses import dataclass, field
import math
NAN = math.nan


@dataclass
class DriveIn:                 # what reaches one drive-and-motor from outside during a step. Held constant over the step
    q: float                   # joint angle at the start of the step
    qd: float                  # MEAN joint speed to assume over the step
    branch_v: float            # supply voltage at the drive's end of the branch, before the drive's own lead
    brake_nm: float = 0.       # friction the brake can put on the motor shaft now
    reset: bool = False        # reset lead held low
    stop_open: bool = False    # stop wire open: the repaired drive must let go within two control steps
    lead: bool = True          # supply lead connected


@dataclass
class DriveOut:                # what comes back
    gear_nm: float = 0.        # MEAN torque the gear puts on the joint over the step. Plant only
    branch_a: float = 0.       # MEAN current taken from the branch. Negative: braking energy coming back
    cap_v: float = 0.          # voltage on the drive's own capacitor at the end. Plant only: the supply needs it to solve its node
    edge_t: float = -1.        # when the health wire last changed


@dataclass
class Report:                  # one answer on the bus, ROTOR side. None instead of a Report: the drive said nothing
    t: float; mode: int; fault: int; pos_rad: float; vel_rad_s: float; torque_nm: float; iq_a: float; bus_v: float; count: int = 0
    limit: int = 0             # why the drive holds itself back while it goes on working: a current or power limit, say. Never a reason to stop. Many drives send this and `fault` in one register, and then the drive's class takes them apart (drives.split)
RUNNING = 10                   # the one `mode` that means "makes torque as ordered". Anything else: it does not. A class for another controller translates its own states into these two


class Drive:
    """A controller WITH its bridge, motor, rotor and gear, because the motor has to be solved together with the bridge.
    Commands are dicts: mode 'stop' or 'position', pos_rad, vel_rad_s, ff_nm, kp_scale, kd_scale, max_torque_nm. ROTOR side.
    To plug in another controller (Revision E): implement these methods. Nothing else in joint/ knows what is inside."""
    label = 'state what is executed and what is modelled'
    codes = {}                 # `fault` code -> 'drive watchdog', 'permission' or 'stop wire', for the scorer's table of who acted first. Any other code counts as 'drive error check'
    lead_on = True             # its supply wire is whole. The supply must know, or a cut drive's capacitor would still feed the branch
    lead_ohm = .01             # between the branch and the drive's own capacitor
    cap_f = 1.2e-3             # that capacitor
    def place(self, q, load_nm): raise NotImplementedError             # rotor resting on the gear so that it carries load_nm
    def command(self, t, c): raise NotImplementedError                 # a frame that arrives at time t, not before the present
    reply_s = 3e-4             # s from the order to its answer at the listeners, when report() itself takes no time. 0: the drive's own program took it already
    def report(self): raise NotImplementedError                        # the answer to the last order, once; None: nothing (yet)
    def advance(self, t_end, x): raise NotImplementedError             # DriveIn -> DriveOut
    def inject(self, kind, on=True, value=0.): raise KeyError(f'{type(self).__name__} cannot do the fault {kind!r}')
    def truth(self): raise NotImplementedError                         # dict: rotor_rad rotor_rad_s iq_a motor_nm gear_nm cap_v gates fault peak_a
    def energy(self): return {}                                        # J since the start, see SPEC.md "Energy"
    def close(self): pass


class Supply:
    """Battery, branch switch, wiring, clamp and the other drives on the branch."""
    v = 0.                     # branch voltage held over the coming step
    def solve(self, t, h, drives, lines): raise NotImplementedError    # drives: [(cap_v, ohm, connected)], ohm: lead and capacitor together as the branch feels them over h. lines: BranchLines -> branch volts for this step
    def settle(self, h, amps): raise NotImplementedError               # what the drives really took: [A]. Keeps the charge right
    def inject(self, kind, on=True, value=0.): raise KeyError(kind)
    def truth(self): return {}
    def energy(self): return {}


@dataclass
class BranchLines:             # what the boards order on the supply side
    switch: bool = True; contactor: bool = True; clamp_test: bool = False


class Brake:
    """Power-off brake on the motor shaft. `on` is the coil: True holds it open."""
    def torque(self, t, h, coil): raise NotImplementedError            # friction available over [t, t+h], N.m on the motor shaft
    def inject(self, kind, on=True, value=0.): raise KeyError(kind)
    def truth(self): return {}


class Sensor:
    """Samples at its own rate and hands out old readings: read(t) -> (time of the sample, value) or None."""
    def sample(self, t, truth): raise NotImplementedError              # called every step with the plant's state. Must not hand it on
    def read(self, t): raise NotImplementedError
    def inject(self, kind, on=True, value=0.): raise KeyError(kind)


@dataclass
class Lines:                   # one joint's wires from the stop board
    coil: bool = False; reset: bool = True; stop_open: bool = True


@dataclass
class BoardIn:                 # everything the watching board can see. One entry per joint in the lists
    t: float
    edge_t: list               # last change on each health wire
    angle: list                # latest (t, rad) of the joint angle sensor, or None
    force: list                # latest (t, N.m) of the joint force sensor, or None
    orders: list               # overheard commands since the last step: [(t, command)]
    replies: list              # overheard answers since the last step: [Report]
    branch_v: float = NAN; branch_a: float = NAN
    stop_asked: bool = False   # somebody asked for a planned stop


class Board:
    """The watching logic board: BoardIn -> ([Lines per joint], BranchLines). `log` lists (t, joint or None, what it noticed or did)."""
    def __init__(self): self.log = []; self.first = None
    def message(self): return self.first                               # time of the stop that the robot computer is told of. None: no stop, or a board that cannot send
    def step(self, h, x): raise NotImplementedError
    def inject(self, kind, on=True, value=0.): raise KeyError(kind)


@dataclass
class Fault:                   # known to the fault player only
    name: str; t: float; part: str; kind: str; joint: int = 0; value: float = 0.; until: float = math.inf
    note: str = ''
