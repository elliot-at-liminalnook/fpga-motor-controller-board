"""Revision E as a Drive for the virtual joint. SPDX-License-Identifier: MIT

PROJECT CODE EXECUTED (commit 00001f2e): their newest current loop, and in `best` and `wired` their fault monitor.
OUR MODEL: the joint law in front of it, health wire, stop wire, reset lead, the two watchdog timers, bridge, motor, gear, and whatever acts on the monitor's alarm. CONDITIONS.md says who gets what and why.

    loop(m)    their loop alone, with the same outside help as the bought drive
    best(m)    loop and monitor with its second sensors; an alarm opens the gates past the program. That circuit is NOT BUILT
    wired(m)   loop and monitor; the alarm only stops the health wire, so our stop board has to act. No cutoff is credited"""
import json, math, shutil, tempfile
from dataclasses import replace
from pathlib import Path
import numpy as np
from ...joint import drives
from ...joint.cases import level1 as L1
from ...joint.parts import Report
from ...openstack import twin
from . import adapter, native
DEAD_S = 100e-9; GAIN_HZ = 1100.                                    # their planned stage as studies/weakout had it; the bandwidth that gives back the gains of their own profile for this motor (test)
RULES = 'PRIMARY RETURN CURRENT BACKUP ANG12 ANG48 ABS RATES JUMP STUCK REFERENCE FRAME'.split()


class ReveDrive(drives.HostDrive):
    codes = {66: 'stop wire', 201: 'permission'}                       # 201: their fault bit 1, permission refused
    label = "Revision E's newest committed control loop and monitor executed on this computer; joint law, wires, watchdog timers, bridge, motor and gear: our model"
    def __init__(self, j, seed=1, lead_ohm=.01, monitor=0, cut=1, mask=0xfff, noise=0., change=None):
        """monitor: 1 runs theirs. cut: 1 lets its alarm open the gates. noise: converter noise in amperes rms, the same size for any drive."""
        self.image, self.lead_ohm, self.cap_f, self.j = 'repaired', lead_ohm, j['bus_supply']['c_f'], j; self.L = native.lib(); self.t = 0.; self.count = 0; self.is_reset = self.is_stopped = self.deaf = False; self.h = None; self.ff = None; self.stop_code = 0; self.period = 1 / 60e3
        adapter.OUT.mkdir(parents=True, exist_ok=True); self.dir = tempfile.TemporaryDirectory(dir=adapter.OUT); so = Path(self.dir.name, 'drive.so'); shutil.copy(adapter.build(), so)
        cfg = dict(j['config']); cfg.pop('current_bw_hz', None); case = twin._switch(dict(j, config=cfg, bus_supply=dict(j['bus_supply'], r_ohm=lead_ohm)), so, seed); c = j['conf']
        case.update(kind='reve', options={}, monitor=monitor, monitor_cut=cut, monitor_mask=mask, permit_s=.02, fault_position_rev=c['servo.fault_position_error'], fault_velocity_rev_s=c['servo.fault_velocity_error'], **(change or {})); case['config']['current_bw_hz'] = GAIN_HZ; case['bridge']['deadtime_s'] = DEAD_S; case['sense']['noise_codes'] = noise / (200. / 4096)
        self.h = self.L.jc_open(json.dumps(case, allow_nan=False).encode())
        if not self.h: raise RuntimeError(self.L.tw_error().decode())
        self.L.jc_watch(self.h, drives.GUARD_S); self.i, self.o = np.zeros(5), np.zeros(8); self.pi, self.po = self.i.ctypes.data, self.o.ctypes.data

    def state(self):
        o = np.zeros(9); self.L.rj_state(self.h, o.ctypes.data); return dict(alarm=[n for k, n in enumerate(RULES) if int(o[0]) >> k & 1], alarm_t=float(o[1]), law=int(o[2]), lives=bool(o[3]), loop=int(o[4]), over=int(o[7]), rejected=int(o[8]))

    def code(self):
        """What the drive says is wrong. 66: its stop wire opened. 49, 50: following errors. 200 + their own fault bits. 400: their monitor."""
        s = self.state(); return self.stop_code or s['law'] or (200 + s['loop'] if s['loop'] else 0) or (400 if s['alarm_t'] >= 0 else 0)

    def command(self, t, c):
        if not self.deaf: super().command(t, c if self.ff is None else dict(c, ff_nm=self.ff))

    def report(self):
        if self.deaf or self.is_reset or self.o[5] < 0: return None
        o = np.zeros(8); self.L.jc_report(self.h, o.ctypes.data); s = self.state(); f = self.code(); return Report(self.t, 10 if s['lives'] else 0, f, float(o[2]), float(o[3]), float(o[4]), float(o[5]), float(o[6]), int(self.t / self.period))

    frozen = False
    def advance(self, t_end, x):
        if self.frozen: x = replace(x, stop_open=False)                 # the program reads the stop wire, and it no longer runs. The reset lead still works
        if x.stop_open and not self.is_stopped and self.o[4] > .5: self.stop_code = self.code() or 66
        return super().advance(t_end, x)

    def inject(self, kind, on=True, value=0.):
        f = lambda k, v: self.L.rj_fault(self.h, k, float(v)); self.frozen = self.frozen or (bool(on) and kind in ('hang', 'hang_full', 'clock_stop'))
        if kind == 'volts_believed': f(0, value if on else 0.)
        elif kind == 'reads': f(1, int(value) if on else -1)
        elif kind == 'limit_lost' and on: f(2, 100.); self.ff = value
        elif kind == 'main_stuck': self.deaf = bool(on); f(3, on)
        else: super().inject(kind, on, value)

    def truth(self): return dict(super().truth(), fault=self.code())


class Faulty(L1.Faults, ReveDrive): L = property(lambda s: native.lib(), lambda s, v: None)


def bought_amps_per_code(): return 3.3 / 4096 / (.0005 * 20)          # x1: 0.5 mohm, gain 20, adapters/moteus/adapter.cc:119
def loop(m, **k): return Faulty(m['joint'], seed=m['seed'], **k)
def best(m, **k): return loop(m, monitor=1, cut=1, **k)
def wired(m, **k): return loop(m, monitor=1, cut=0, **k)
def bought(m, **k): return L1.image(m, **k)                          # the joint's own drive, unchanged
def host(m, **k): return L1.host(m)                             # moteus without most of our repairs, only for the one fault that cannot be planted in `bought`
