"""Level 0: a compiled moteus image on the maker's processor model, as a drive of ../core.py. SPDX-License-Identifier: MIT

VENDOR CODE EXECUTED, compiled, with our repaired additions, all run as machine code here. Image 'joint' (build.py) has all of them, switched on by settings.py: watchdogs, health
and stop wire, current check, voltage rules with room for a hot winding, permission that runs out. 'repaired' is the older image without the last two, its current check off. 'stock' is the maker's.
OURS: motor, gear, friction, brake and capacitor (motor.rs), and the reset lead, which holds the processor still and then starts it again.
No image has oversampling or the self-check, on purpose. One process per joint. Slow: see SPEC.md."""
import math, struct, subprocess as sp
import numpy as np
from ...openstack import twin
from ..native import TOP
from ..parts import Drive, DriveOut, Report
from ..drives import CODES, split
from . import prepare, settings
IMAGES = {'joint': TOP / 'build/joint/image/joint.elf', 'repaired': TOP / 'build/currentcheck-r2/first+check.elf', 'stock': TOP / 'build/firmware/moteus.elf'}; TAU = math.tau
WIRES = {'aux1.uart.mode': 0, 'aux1.pins.3.mode': 0, 'aux1.pins.4.mode': 0, 'ext_wire.stop_pin': 13, 'ext_wire.health_pin': 14}       # studies/faultwire/wire.rs
SIZES = (0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64)
ASK = bytes([0x1c, 4, 0x01, 0x1d, 0x0d, 0x11, 0x00, 0x11, 0x0f])     # position, speed, torque, q current; bus volts; mode; fault. vendor/moteus/docs/protocol/can.md and registers.md


def ready(image='repaired'): return prepare.ready() and IMAGES[image].exists()


def position(c, timeout_s, permit=None):
    """The maker's position command, the same meaning as level 1's BM_POSITION: no limits on speed or acceleration sent, so the drive's own settings hold.
    permit: (number, ms) puts our register 0x180 in front, so that the permission is there before the order that needs it."""
    f = lambda x: math.nan if x is None else x
    may = b'' if permit is None else bytes([0x09, 0x80, 0x03]) + struct.pack('<I', (permit[0] & 0xffff) << 16 | permit[1]); return may + bytes([0x01, 0x00, 10, 0x0c, 6, 0x20]) + struct.pack('<6f', c.get('pos_rad', math.nan) / TAU, c.get('vel_rad_s', 0.) / TAU, c.get('ff_nm', 0.), c.get('kp_scale', 1.), c.get('kd_scale', 1.), f(c.get('max_torque_nm'))) + bytes([0x0d, 0x27]) + struct.pack('<f', timeout_s) + ASK


def pad(d): n = next(n for n in SIZES if n >= len(d)); return d + b'\x50' * (n - len(d))


def decode(d):
    """-> {register: value}. Only what ASK asks for."""
    v, i = {}, 0
    while i < len(d):
        k = d[i]; i += 1
        if k == 0x50: continue
        if k & 0xf0 != 0x20: raise ValueError(f'subframe 0x{k:02x} in {d.hex()}')
        n = k & 3
        if not n: n = d[i]; i += 1
        r = d[i]; i += 1; t = {0: 'b', 12: 'f'}[k & 0xc]; v.update(zip(range(r, r + n), struct.unpack_from(f'<{n}{t}', d, i))); i += n * struct.calcsize(t)
    return v


class ChipDrive(Drive):
    label = "maker's compiled firmware with our repaired additions, executed on the maker's processor model; motor, gear, brake and reset lead: our model"
    codes = CODES
    reply_s = 0.                                                    # the program takes its own time to answer. Time on the wire is left out
    def __init__(self, j, image='repaired', lead_ohm=.01, settle_steps=2000, seed=None, change=None, permit_ms=settings.PERMIT_MS):
        if not ready(image): raise RuntimeError('level 0 is not built: python3 -B -m independent.commercial.joint.image.prepare')
        self.ours = image != 'stock'; self.permit_ms = permit_ms if image == 'joint' else 0; self.number = 0; self.ff = None; self.cut = False
        if image == 'joint': j = dict(j, conf={**settings.rules(j['drive'].removeprefix('moteus_')), **j['conf'], **(change or {})})
        m, c = j['motor'], twin.settings(j)[0]; g = twin.gear_of(j); self.j, self.image, self.lead_ohm, self.cap_f = j, image, lead_ohm, j['bus_supply']['c_f']; self.t = 0.; self.box = []; self.said = None; self.count = 0; self.p = None; self.s = None
        if abs(1 / c['servo.pwm_rate_hz'] - 50e-6) > 1e-9: raise ValueError('level 0 was only made for 20 kHz')
        r = m['r_ohm'] + m.get('path_ohm', .005); bw = min(j['config'].get('current_bw_hz', 1100.), c['servo.pwm_rate_hz'] / 30)
        conf = {**c, 'motor.poles': 2 * m['pole_pairs'], 'motor.resistance_ohm': r * (1 + j['config'].get('r_err', 0.)), 'motor.inductance_d_H': m['l_h'], 'motor.inductance_q_H': m['l_h'], 'motor.Kv': 60 * 1.5 / (math.sqrt(3) * TAU * m['kt_nm_a'] * (1 + j['config'].get('kt_err', 0.))),
                'servo.pid_dq_hz': bw, 'motor_position.sources.0.pll_filter_hz': min(c['servo.pwm_rate_hz'] / 10, max(10., bw)), 'servopos.position_min': 'nan', 'servopos.position_max': 'nan', 'servo.default_timeout_s': j['limits']['timeout_s']}
        if self.ours: conf = {**{k: v for k, v in WIRES.items() if k.startswith('aux1')}, **conf} if image == 'joint' else conf | WIRES
        self.start = [f'conf {k} {v if isinstance(v, str) else format(v, ".9g")}' for k, v in conf.items()] + (['wires'] if self.ours else [])
        self.start += [f'plant {k} {v:.12g}' for k, v in dict(pp=m['pole_pairs'], r=r, l=m['l_h'], kt=m['kt_nm_a'], half_a=m.get('flux_half_a', 0.), j=m['rotor_j'], ratio=g['ratio'], k=g['k_nm_rad'], d=g['d_nm_s_rad'], lash=g.get('backlash_rad', 0.), f0=g.get('fric_fixed_nm', 0.), f1=g.get('fric_load', 0.), cap=j['bus_supply']['c_f'], lead=lead_ohm, v=j['bus_supply']['v']).items()]
        self.settle = settle_steps; self.board = j['drive'].removeprefix('moteus_')

    def _say(self, *lines): self.p.stdin.write('\n'.join(lines) + '\n'); self.p.stdin.flush()
    def _hear(self):
        w = self.p.stdout.readline()
        if not w: raise RuntimeError(f"level 0 stopped: {self.p.stderr.read()[-600:] if self.p.poll() is not None else 'no answer'}")
        return w

    def place(self, q, load_nm):
        self.p = sp.Popen([str(prepare.EXE), str(IMAGES[self.image]), self.board], stdin=sp.PIPE, stdout=sp.PIPE, stderr=sp.PIPE, text=True); self._say(*self.start, f'place {q:.12g} {load_nm:.12g}', f'go {self.settle}'); w = self._hear().split()
        if w[0] != 'ready' or abs(float(w[1]) - 50) > .1: raise RuntimeError(f'level 0: {w}')
        self.box.append((0., pad(ASK))); self.s = [0.] * 10 + [0.] * 11; self.s[8] = self.j['bus_supply']['v']; self.s[2] = -1.; self.e0 = .5 * self.j['bus_supply']['c_f'] * self.s[8]**2; self.sp0 = .5 * load_nm**2 / twin.gear_of(self.j)['k_nm_rad']; self.s[8:12] = [0., 0., self.s[8], 0.]

    def command(self, t, c):
        self.number += 1; may = (self.number, self.permit_ms) if self.permit_ms > 0 else None; c = c if self.ff is None else dict(c, ff_nm=self.ff)
        self.box.append((t, pad(position(c, self.j['limits']['timeout_s'], may) if c['mode'] == 'position' else bytes([0x01, 0x00, 0]) + ASK)))
    def report(self): r, self.said = self.said, None; return r

    def advance(self, t_end, x):
        due = [b for b in self.box if b[0] < t_end - 1e-12]; self.box = [b for b in self.box if b[0] >= t_end - 1e-12]
        self._say(' '.join([f'run {t_end * 1e6:.4f} {x.q:.15g} {x.qd:.15g} {x.branch_v:.12g} {x.brake_nm:.9g} {int(x.lead)} {int(x.reset)} {int(x.stop_open or self.cut)}', *(f'{max(t, self.t) * 1e6:.3f}:8001:{d.hex()}' for t, d in sorted(due, key=lambda b: b[0]))])); a, b = self._hear().split('|'); s = self.s = [float(v) for v in a.split()]
        for f in b.split():
            at, _, d = f.split(':'); v = decode(bytes.fromhex(d)); self.count += 1
            if 0 in v: bad, less = split(int(v[0]), int(v[15])); self.code = float(bad); self.said = Report(float(at) * 1e-6, int(v[0]), bad, v[1] * TAU, v[2] * TAU, v[3], v[4], v[13], self.count, less)
        h = t_end - self.t; self.t = t_end; self.gear = s[0] / h; return DriveOut(s[0] / h, s[1] / h, s[10], s[2] * 1e-6 if self.ours and s[2] >= 0 else -1.)

    def inject(self, kind, on=True, value=0.):
        if kind == 'hang' and on: self._say('hang')
        elif kind == 'enc_freeze': self._say('enc freeze' if on else 'enc ok')
        elif kind == 'enc_jump': self._say(f'enc slip {value / TAU:.9g}' if on else 'enc ok')
        elif kind == 'wrong_volts': self._say(f'wrong {value:.9g}' if on else 'wrong ok')                 # from here on as ImageDrive.inject in level1.py
        elif kind == 'stop_wire': self.cut = bool(on)
        elif kind == 'main_stuck': self._say('main' if on else 'main ok')
        elif kind == 'no_permission': self.permit_ms = 0 if on else settings.PERMIT_MS
        elif kind == 'masked': self._say('masked')                                                    # level 0 only: nothing runs, interrupts masked. Level 1's hang is the same thing
        elif kind == 'reads': self._say(f'current 0 {int(value)}' if on else 'current 0 ok')
        elif kind == 'limit_lost' and on:
            a = twin.settings(self.j)[0]['servo.max_current_A']; self._say(f'memory {a:.9g} {100 * a:.9g}'); self.ff = value; n = int(self._hear().split()[1])
            if not n: raise RuntimeError('the current limit was not found in memory')
        else: super().inject(kind, on, value)

    def cycles(self):
        """Length of every control step since the last question, in clock cycles of 1/170 us, and of the period they must fit in."""
        self._say('cycles'); w = self._hear().split(); return dict(zip(('steps', 'middle', 'p99', 'longest', 'period'), map(int, w[1:])))

    def truth(self): s = self.s; return dict(rotor_rad=s[6], rotor_rad_s=s[7], iq_a=s[8], motor_nm=s[9], gear_nm=getattr(self, 'gear', 0.), cap_v=s[10], gates=s[3], fault=getattr(self, 'code', float('nan')), peak_a=s[11])
    def energy(self):
        """The same accounts as level 1. motor.rs adds up all power that enters the gear; what the spring still holds is taken off here. The bridge has no loss here, and cogging is absent."""
        if len(self.s) < 23: return dict.fromkeys('supply lead copper bridge friction cogging gear_work gear_loss winding rotor spring bridge_in shaft'.split(), 0.) | dict(capacitor=self.e0, spring=self.sp0)
        e = self.s[12:]; return dict(supply=e[0], lead=e[1], copper=e[2], bridge=0., friction=e[3], cogging=0., gear_work=e[4], gear_loss=e[5] - e[10] + self.sp0, capacitor=e[7], winding=e[8], rotor=e[9], spring=e[10], bridge_in=e[6], shaft=0.)

    def close(self):
        if self.p: self.p.stdin.close(); self.p.wait(10); self.p.stdout.close(); self.p.stderr.close(); self.p = None
