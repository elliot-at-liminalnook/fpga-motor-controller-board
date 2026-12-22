"""Level 0: a compiled moteus image on the maker's processor model, one process per joint. SPDX-License-Identifier: MIT
The maker's emulator has one motor built in (7 pole pairs, 0.047 ohm, 28.6 uH), no gear and no bridge effects. The gear is ours: a
spring, damper and play. Gear friction is refused, because it must hold at rest inside the maker's motor step. Slow: 12-20 s per simulated second."""
import math, os, subprocess as sp
from pathlib import Path
import numpy as np
from .. import BOARDS, HERE, OUT, TOP, settings
TAU = 2 * math.pi; EXE = OUT / 'chip/release/fwnode'; IMAGE = TOP / 'build/firmware/moteus.elf'
SIZES = (0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64)      # CAN FD data lengths


def ready(): return EXE.exists() and IMAGE.exists()


def build():
    """Needs emulator/README.md done once (build/emu) and its offline crate store. No network."""
    cargo = next((p for p in (TOP / 'build/cargo-home', TOP / 'build/openstack/probe/cargo') if (p / 'registry').exists()), None)
    if cargo is None or not (TOP / 'build/emu').exists(): raise RuntimeError('level "chip" needs the emulator: follow emulator/README.md first')
    sp.run([str(TOP / 'bin/light'), 'cargo', 'build', '--release', '--offline', '--locked'], cwd=HERE / 'chip', check=True, env={**os.environ, 'CARGO_HOME': str(cargo), 'CARGO_TARGET_DIR': str(OUT / 'chip'), 'CARGO_BUILD_JOBS': '1', 'MOTEUS_VENDOR': str(TOP / 'vendor/moteus'), 'RTIMEOUT': '300'})


class Chip:
    def __init__(self, j, gear):
        if gear.get('fric_fixed_nm') or gear.get('fric_load'): raise ValueError('level "chip" has no gear friction: set fric_fixed_nm and fric_load to 0')
        if not ready(): raise RuntimeError('level "chip" is not built: python3 -B -m independent.commercial.openstack.twin.chip')
        self.j, self.g, self.N = j, gear, gear['ratio']; c = {'servo.max_current_A': settings(j)[0]['servo.max_current_A'], **{k: v for k, v in j['conf'].items() if k != 'servo.fet_junction_hot_start'}, 'id.id': j['id']}
        self.p = sp.Popen([str(EXE), str(IMAGE), j['drive'].removeprefix('moteus_'), *(f'{k} {v}' for k, v in c.items())], stdin=sp.PIPE, stdout=sp.PIPE, text=True); w = self.p.stdout.readline().split()
        if not w: raise RuntimeError(f"{j['name']}: the drive image did not start")
        self.motor = dict(zip(('pole_pairs', 'r_ohm', 'l_h', 'kv'), map(float, w[1:]))); m = j['motor']
        if m['pole_pairs'] != self.motor['pole_pairs'] or abs(m['r_ohm'] / self.motor['r_ohm'] - 1) > .2 or abs(m['l_h'] / self.motor['l_h'] - 1) > .2: self.close(); raise ValueError(f"level \"chip\" has the maker's small motor built in, not this one: {self.motor}")
        self.inbox, self.out, self.t, self.load, self.gear_nm, self.th0, self.preload = [], [], 0., 0., 0., None, j.get('preload_nm', 0.) * j.get('sign', 1); self.q0 = j['q0_rad'] * j.get('sign', 1); self.s = np.zeros(4)

    def push(self, t, id, data): n = next(n for n in SIZES if n >= len(data)); self.inbox.append((t, id, bytes(data) + b'\x50' * (n - len(data))))

    def pop(self): r, self.out = self.out, []; return r

    def fault(self, kind, on=True, value=0.):
        if kind == 'enc_jump': m = f'enc slip {value / TAU if on else 0:.9g}'
        elif kind == 'enc_freeze': m = 'enc freeze' if on else 'enc ok'
        else: raise KeyError(f'level chip cannot do {kind}')
        self.p.stdin.write(m + '\n')

    def advance(self, t_end, q, qd):
        due = sorted((f for f in self.inbox if f[0] < t_end), key=lambda f: f[0]); self.inbox = [f for f in self.inbox if f[0] >= t_end]
        self.p.stdin.write(' '.join([f'run {t_end * 1e6:.3f} {self.load:.9g}', *(f'{max(t, self.t) * 1e6:.3f}:{i:x}:{d.hex()}' for t, i, d in due)]) + '\n'); self.p.stdin.flush(); w = self.p.stdout.readline().split()
        if not w: raise RuntimeError(f"{self.j['name']}: the drive image stopped")
        self.s = np.array([float(x) for x in w[:4]]); self.out += [(float(a) * 1e-6, int(i, 16), bytes.fromhex(d)) for a, i, d in (x.split(':') for x in w[4:])]; th, v = self.s[1] * TAU, self.s[2] * TAU
        if self.th0 is None: self.th0 = th
        g = self.g; half = .5 * g.get('backlash_rad', 0.); qe = q + qd * (t_end - self.t); x = (th - self.th0) / self.N - (qe - self.q0) + (self.preload / g['k_nm_rad'] + math.copysign(half, self.preload) if self.preload else 0.); z = x - half if x > half else x + half if x < -half else 0.; f = 0.
        if z: f = g['k_nm_rad'] * z + g['d_nm_s_rad'] * (v / self.N - qd); f = f if f * z > 0 else 0.
        self.gear_nm = f; self.load = -f / self.N; self.t = t_end; return f

    def truth(self):
        """Current is worked back from the emulator's torque with the joint file's torque constant. The emulator has no bus, heat or gate state: nan."""
        return np.array([(self.s[1] - (self.th0 or 0) / TAU) * TAU, self.s[2] * TAU, self.s[3] / self.j['motor']['kt_nm_a'], self.s[3], self.gear_nm, math.nan, math.nan, math.nan, math.nan, math.nan, math.nan])

    def close(self):
        if self.p: self.p.stdin.close(); self.p.wait(10); self.p.stdout.close(); self.p = None


if __name__ == '__main__': build()
