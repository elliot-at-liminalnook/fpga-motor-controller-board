"""Level 1 of the joint image: the patched source that also makes the chip image, compiled for this computer by build.py. SPDX-License-Identifier: MIT

VENDOR CODE EXECUTED with our patches: health wire, stop wire, current check, voltage rules, permission and the main-loop half of the watchdog all run as written.
OUR MODEL here: the 200 us guard, which is a hardware timer, as in ../drives.py; the reset lead; motor, bridge and gear. A chip restart is not modelled: a drive that was reset stays off."""
import ctypes as C, math, shutil, tempfile, json
from pathlib import Path
import numpy as np
from ...openstack import twin
from .. import native
from ..drives import GUARD_S, HostDrive, register, split
from ..parts import RUNNING, DriveOut
from . import settings
WORK = native.TOP / 'build/joint/image'


def library(board): return WORK / f'joint_{board}.so'


def dress(j, change=None):
    """The joint with our rules switched on. `change` replaces or adds settings, for tests that take a rule away."""
    c = {**settings.rules(j['drive'].removeprefix('moteus_')), **j['conf'], **(change or {})}; return dict(j, conf=c)


class ImageDrive(HostDrive):
    label = "the maker's control source with our repaired additions executed on this computer, the same files as the chip image; 200 us guard, reset lead, motor, bridge and gear: our model"
    def __init__(self, j, seed=1, lead_ohm=.01, change=None, permit_ms=settings.PERMIT_MS, pins_free=True):
        so0 = library(j['drive'].removeprefix('moteus_'))
        if not so0.exists(): raise FileNotFoundError(f'{so0}: python3 -B -m independent.commercial.joint.image.build')
        j = dress(j, change); self.image, self.lead_ohm, self.cap_f, self.j = 'repaired', lead_ohm, j['bus_supply']['c_f'], j; self.L = native.lib(); self.t = 0.; self.count = 0; self.is_reset = self.is_stopped = False; self.h = None
        self.period = 1 / j['conf'].get('servo.pwm_rate_hz', twin.BOARDS[j['drive']]['pwm']); native.OUT.mkdir(parents=True, exist_ok=True); self.dir = tempfile.TemporaryDirectory(dir=native.OUT); so = Path(self.dir.name, 'drive.so'); shutil.copy(so0, so); d = self.door = C.CDLL(str(so)); d.joint_pins_free(int(pins_free))      # the same copy that jc_open will use, so the same globals
        cfg = dict(j['config']); bw = cfg.pop('current_bw_hz', 1100.); case = twin._switch(dict(j, config=cfg, bus_supply=dict(j['bus_supply'], r_ohm=lead_ohm)), so, seed); case['config']['current_bw_hz'] = bw; case['options']['pwm_hz'] = 1 / self.period
        self.h = self.L.jc_open(json.dumps(case, allow_nan=False).encode())
        if not self.h: raise RuntimeError(self.L.tw_error().decode())
        d.joint_permit.argtypes = [C.c_double]; d.joint_wrong.argtypes = [C.c_int, C.c_double]; d.joint_limit.argtypes = [C.c_double]; d.joint_changes.restype = C.c_long; d.joint_near.argtypes = [C.c_void_p]
        d.joint_permit(permit_ms); self.permit_ms = permit_ms; self.ff = None; self.cut = self.main = False; self.changes = 0; self.edge = -1.; self.L.jc_watch(self.h, GUARD_S); self.i, self.o = np.zeros(5), np.zeros(8); self.pi, self.po = self.i.ctypes.data, self.o.ctypes.data; self.out = DriveOut(cap_v=j['bus_supply']['v'])

    def report(self):                                               # the main loop is what answers on the bus, and what takes orders
        r = None if self.main else super().report()
        if r is not None and not r.fault: r.fault, r.limit = split(r.mode, register(self.door)) if r.mode == RUNNING else (r.fault, 0)
        return r

    def command(self, t, c):
        if not self.main: super().command(t, c if self.ff is None else dict(c, ff_nm=self.ff))

    def advance(self, t_end, x):
        self.door.joint_stop_wire(int(x.stop_open or self.cut)); self.is_stopped = True        # so that ../drives.py does not add its own model of the stop wire: here the program reads the pin
        out = super().advance(t_end, x); n = self.door.joint_changes()
        if n != self.changes: self.changes = n; self.edge = (math.ceil((t_end - 1e-9) / self.period) - 1) * self.period      # the control step that made it; one a period
        return DriveOut(out.gear_nm, out.branch_a, out.cap_v, self.edge)

    def inject(self, kind, on=True, value=0.):
        """Added to level 1's own faults. wrong_volts: the bridge gives `value` of full voltage, + lifts, whatever the program writes. main_stuck: only the control interrupt still runs. no_permission: orders arrive without one.
        reads: the current converter of phase A always gives the code `value`. stop_wire: that wire breaks. limit_lost: the current limit in the program's memory becomes 100 times what was set, and from then on every order also asks for `value` N.m."""
        if kind == 'wrong_volts': self.door.joint_wrong(int(on), float(value))
        elif kind == 'stop_wire': self.cut = bool(on)
        elif kind == 'main_stuck': self.main = bool(on); self.door.joint_main(int(on))
        elif kind == 'reads': self.door.joint_reads(int(value) if on else -1)
        elif kind == 'limit_lost' and on: self.door.joint_limit(100.); self.ff = value
        elif kind == 'no_permission': self.door.joint_permit(0. if on else self.permit_ms)
        else: super().inject(kind, on, value)

    def near(self):
        """How near this run came to the voltage rule and to the "asked" rule: 1 is a trip."""
        o = np.zeros(2); self.door.joint_near(o.ctypes.data); return dict(voltage=float(o[0]), asked=float(o[1]))


def drive(m, **k): return ImageDrive(m['joint'], seed=m['seed'], **k)
