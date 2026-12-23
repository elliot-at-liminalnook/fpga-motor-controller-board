"""The bought drive behind the narrow interface of parts.py. SPDX-License-Identifier: MIT

Level 1, `HostDrive`: VENDOR CODE EXECUTED on this computer (moteus dfd74db control source) + our switched motor and gear model.
Level 0 is in image/chip.py: the maker's compiled firmware with our repaired additions, in the maker's processor model.
"""
import ctypes as C, json, math, shutil, tempfile
from pathlib import Path
import numpy as np
from ..openstack import built, twin
from . import native
from .parts import RUNNING, Drive, DriveOut, Report
CHECKED = native.TOP / 'build/currentcheck-r2'                    # the same source with our current check compiled in, made by studies/currentcheck/build.py
RESET_S = 11.28e-6                                                # reset order to reset accepted: studies/stopspec/limits.json reset_acts_ms. OUR SIMULATION
GUARD_S = 200e-6                                                  # program frozen to transistors off, repaired image: studies/faultwire/results/frozen.json. Vendor code with our patch, emulator
STOP_STEPS = 2                                                    # stop wire open to off: ext_wire.h needs two control steps in a row


CODES = {63: 'drive watchdog', 64: 'drive watchdog', 65: 'drive watchdog', 66: 'stop wire', 67: 'permission'}      # image/settings.py FAULT
RAW = [('abi', C.c_uint32), *((n, C.c_char_p) for n in ('name', 'code_status', 'source_commit', 'license')), *((n, C.c_void_p) for n in ('board', 'init', 'command', 'step')), ('telemetry', C.CFUNCTYPE(None, C.c_void_p)), ('set_option', C.c_void_p)]      # bench/bm_api.h bm_api
class Tele(C.Structure): _fields_ = [('x', C.c_double * 6), ('mode', C.c_int), ('fault', C.c_int), ('note', C.c_char * 64)]      # bm_tele there
class Api(C.Structure): _fields_ = RAW


def split(mode, code):
    """The maker's one fault register -> (fault, limit). Codes 96 to 106 are "not hard faults, but ... presented while in a control mode if some factor is limiting" (vendor/moteus/fw/error.h:57-71): the drive goes on working."""
    return (0, code) if mode == RUNNING and 96 <= code <= 106 else (code, 0)


def register(door):
    """Fault register of the program in this copy of the library, whatever its mode. adapters/moteus/adapter.cc hides it from `fault` while the drive runs, but writes it in its note."""
    if not hasattr(door, 'api'): door.bm_get_api.restype = C.POINTER(Api); door.api = door.bm_get_api().contents
    z = Tele(); door.api.telemetry(C.addressof(z)); return int(z.note.split(b'code=')[1].split()[0])


class HostDrive(Drive):
    codes = CODES
    label = 'vendor control code executed on the host; reset, stop wire, health wire and frozen-program guard: our model of the repaired image'
    def __init__(self, j, seed=1, image='repaired', lead_ohm=.01):
        """j: one joint in the form of twin.example(). image: 'stock' (no guard, no health or stop wire) or 'repaired'."""
        if image not in ('stock', 'repaired'): raise ValueError(image)
        self.image, self.lead_ohm, self.cap_f, self.j = image, lead_ohm, j['bus_supply']['c_f'], j; self.L = native.lib(); self.t = 0.; self.count = 0; self.is_reset = self.is_stopped = False
        b = twin.BOARDS[j['drive']]; self.period = 1 / j['conf'].get('servo.pwm_rate_hz', b['pwm']); src = Path(built.adapter(b['so'])); conf = dict(j['conf'])
        if conf.pop('ext_current.ratio', 0):
            so = CHECKED / f"cc_{j['drive'].removeprefix('moteus_')}.so"
            if not so.exists(): raise FileNotFoundError(f'{so}: run studies/currentcheck/build.py libraries')
            src = so; conf['ext_current.ratio'], conf['ext_current.steps'] = j['conf']['ext_current.ratio'], j['conf'].get('ext_current.steps', 2)
        native.OUT.mkdir(parents=True, exist_ok=True); self.dir = tempfile.TemporaryDirectory(dir=native.OUT); so = Path(self.dir.name, 'drive.so'); shutil.copy(src, so)      # the maker's code keeps its state in globals: one copy per drive
        cfg = dict(j['config']); bw = cfg.pop('current_bw_hz', 1100.); case = twin._switch(dict(j, conf=conf, config=cfg, bus_supply=dict(j['bus_supply'], r_ohm=lead_ohm)), so, seed); case['config']['current_bw_hz'] = bw
        case['options']['pwm_hz'] = 1 / self.period      # the bench and the maker's code must share one rate: servo.pwm_rate_hz alone changes only what the code believes (test_level1_clock)
        self.h = self.L.jc_open(json.dumps(case, allow_nan=False).encode())
        if not self.h: raise RuntimeError(self.L.tw_error().decode())
        if image == 'repaired': self.L.jc_watch(self.h, GUARD_S)
        self.i, self.o = np.zeros(5), np.zeros(8); self.pi, self.po = self.i.ctypes.data, self.o.ctypes.data; self.out = DriveOut(cap_v=j['bus_supply']['v'])

    def place(self, q, load_nm): self.L.jc_place(self.h, q, load_nm)

    def command(self, t, c):
        r = np.array([max(t, self.t), {'stop': 0, 'position': 10}[c['mode']], c.get('pos_rad', math.nan), c.get('vel_rad_s', 0.), c.get('ff_nm', 0.), c.get('kp_scale', 1.), c.get('kd_scale', 1.), c.get('max_torque_nm', 1e9), self.j['limits']['timeout_s']], float); self.L.jc_command(self.h, r.ctypes.data)

    def report(self):
        if self.o[5] < 0 or self.is_reset: return None
        o = np.zeros(8); self.L.jc_report(self.h, o.ctypes.data); m, f, pos, vel, tq, iq, v, _ = o.tolist(); return Report(self.t, int(m), int(f), pos, vel, tq, iq, v, int(self.t / self.period))

    def advance(self, t_end, x):
        if x.reset and not self.is_reset: self.is_reset = True; self.L.jc_reset(self.h, self.t + RESET_S)             # a drive that was reset stays off: this study ends at the stop
        if x.stop_open and self.image == 'repaired' and not self.is_stopped: self.is_stopped = True; self.L.jc_reset(self.h, self.t + STOP_STEPS * self.period)
        i = self.i; i[0], i[1], i[2], i[3], i[4] = x.q, x.qd, x.branch_v, x.brake_nm, x.lead
        if self.L.jc_advance(self.h, t_end, self.pi, self.po): raise RuntimeError(self.L.tw_error().decode())
        self.t = t_end; g, a, v, e = self.o[:4].tolist(); return DriveOut(g, a, v, e if self.image == 'repaired' else -1.)

    def inject(self, kind, on=True, value=0.):
        if kind not in twin.FAULTS: return super().inject(kind, on, value)
        if self.L.jc_fault(self.h, twin.FAULTS[kind], int(bool(on)), float(value)): raise KeyError(f'level 1 cannot do {kind}, on={on}')

    def truth(self):
        o = np.zeros(11); self.L.jc_truth(self.h, o.ctypes.data); d = dict(zip(twin.TRUTH, o.tolist())); return dict(rotor_rad=d['rotor_rad'], rotor_rad_s=d['rotor_rad_s'], iq_a=d['iq_a'], motor_nm=d['motor_nm'], gear_nm=d['gear_nm'], cap_v=d['bus_v'], gates=d['enabled'], fault=d['fault'], peak_a=float(self.o[7]))

    def energy(self):
        o = np.zeros(14); self.L.jc_energy(self.h, o.ctypes.data); return dict(zip('supply lead copper bridge friction cogging gear_work gear_loss capacitor winding rotor spring bridge_in shaft'.split(), o.tolist()))

    def close(self):
        if self.h: self.L.jc_close(self.h); self.h = None; self.dir.cleanup()
