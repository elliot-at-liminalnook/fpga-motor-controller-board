"""Simulated drives for one robot: joint.hpp (level 2, "joint"), the maker's code on the switched bench ("switch", level 1) and
the maker's whole firmware in its processor model ("chip", level 0). SPDX-License-Identifier: MIT

    from independent.commercial.openstack import twin
    t = twin.open([joint, ...], seed=1)      # joints as SPEC.md 4.6, or twin.example()
    t.command(0, 0., dict(mode='position', pos_rad=..., vel_rad_s=0, ff_nm=0, kp_scale=1, kd_scale=1, max_torque_nm=1, timeout_s=.1))
    t.advance(50e-6, q, qd, tau)             # fills tau, joint side

command() and report() are ROTOR side, as the drive sees them: multiply joint angles and speeds by the gear ratio, divide torques by it.
advance() is joint side. Mixing them up does not raise an error, it just moves the arm to the wrong place.

OUR SIMULATION, except that levels 0 and 1 execute the maker's code. Nothing here was measured on hardware.
"""
import copy, ctypes as C, json, math, os, shutil, subprocess as sp, tempfile
from pathlib import Path
import numpy as np
from independent.commercial.bench import bm
from independent.commercial.openstack import built

HERE = Path(__file__).resolve().parent; TOP = bm.TOP; OUT = TOP / 'build/openstack/twin'
TRUTH = 'rotor_rad rotor_rad_s iq_a motor_nm gear_nm bus_v bus_a winding_c fet_c enabled fault'.split()
REPORT = 'mode fault pos_rad vel_rad_s torque_nm iq_a bus_v fet_c'.split()
LEVELS = {'switch': 1, 'joint': 2}
FAULTS = {'enc_freeze': 0, 'enc_jump': 1, 'hang': 2, 'gate_off': 3, 'supply_cut': 4, 'phase_sensor_dead': 5}
TAU = 2 * math.pi
# Board facts. Rates, blanking and update delay: adapters/moteus/README.md, "Board constants". Power limits: vendor fw/moteus_hw.cc:434-438,
# 501-507, 573-580, each block labelled with its board. dead_s: the longest the maker's loss fit implies.
BOARDS = {'moteus_n1': dict(so='libmoteus_n1', pwm=20e3, dead_s=118e-9, halves=1, i_max=100., stage='moteus_n1', hot=(75., 25., -20.), vmax=56., power=(2000., 36., 1000., 44.)),
          'moteus_c1': dict(so='libmoteus', pwm=30e3, dead_s=231e-9, halves=2, i_max=20., stage='moteus_c1', hot=(75., 25., -3.), vmax=54., power=(250., 28., 150., 41.)),
          'moteus_x1': dict(so='libmoteus_x1', pwm=15e3, dead_s=875e-9, halves=1, i_max=120., stage='moteus_x1', hot=(105., 15., -20.), vmax=56., power=(2000., 36., 1000., 44.))}
# Factory settings, vendor fw/bldc_servo_structs.h:594-690 and motor_position.h:76. Sent explicitly so that both levels start equal.
FACTORY = {'servo.pid_position.kp': 4., 'servo.pid_position.ki': 1., 'servo.pid_position.kd': .05, 'servo.pid_dq_hz': 100., 'motor_position.sources.0.pll_filter_hz': 400.,
           'servo.max_current_desired_rate': 1e4, 'servo.timeout_mode': 12, 'servo.timeout_max_torque_Nm': 5.}
# ki needs no model: these commands scale its limit, which is 0 by default, to 0.
HOT = ('servo.fault_temperature', 'servo.temperature_margin', 'servo.derate_current_A')                  # bldc_servo_structs.h:538-545, :657-664
KNOWN = set(FACTORY) | set(HOT) | {'servo.max_current_A', 'servo.max_voltage', 'servo.fault_position_error', 'servo.fault_velocity_error', 'servo.default_accel_limit', 'servo.max_power_W', 'servo.fet_junction_hot_start'}
NOT_MODELLED = {'servo.fet_junction_hot_start'}


def build():
    """Compile both fast levels into one library under build/. A few seconds; skipped when nothing changed."""
    so = OUT / 'libtwin.so'; src = [HERE / 'twin.cpp', HERE / 'joint.hpp', TOP / 'studies/capstone/joint.hpp', *(bm.HERE / f for f in ('plant.hpp', 'json.hpp', 'bm_api.h', 'bm_ext.h'))]
    if not so.exists() or so.stat().st_mtime < max(p.stat().st_mtime for p in src):
        OUT.mkdir(parents=True, exist_ok=True); t = OUT / f'libtwin.{os.getpid()}.tmp'
        sp.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-Wall', '-Wextra', '-Werror', '-Wno-misleading-indentation', '-shared', '-fPIC', '-o', str(t), str(HERE / 'twin.cpp'), '-ldl'], check=True); t.rename(so)
    return so


_lib = []
def lib():
    if not _lib:
        L = C.CDLL(str(build())); P, D, I = C.c_void_p, C.c_double, C.c_int
        for n, r, a in (('tw_error', C.c_char_p, []), ('tw_open', P, [I, C.c_char_p]), ('tw_close', None, [P]), ('tw_advance', I, [P, I, D, P, P, P]), ('tw_place', None, [P, D, D]), ('tw_command', None, [P, P]),
                        ('tw_fault', I, [P, I, I, D]), ('tw_report', None, [P, P]), ('tw_truth', None, [P, P]), ('tw_limited', None, [P, P]), ('tw_run', I, [P, P, P, I, P, I, D, D, P, I])):
            f = getattr(L, n); f.restype, f.argtypes = r, a
        _lib.append(L)
    return _lib[0]


def fitted():
    p = HERE / 'fit.json'
    return json.loads(p.read_text())['boards'] if p.exists() else {}


def example(name='j', *, drive='moteus_n1', motor='mj5208', gear='planetary', level='joint', conf=None, set=None, motor_set=None, v=None, dev=None, limits=None, thermal=None, ambient_c=25.):
    """One resolved joint in the form interface/load.py returns, from the bench libraries. For tests and studies."""
    m = {k: x for k, x in bm.MOTORS[motor].items() if not isinstance(x, (str, dict))}; m.update(motor_set or {}); g = dict(bm.JOINTS[gear]['gear'] or dict(ratio=1., k_nm_rad=2e4)); g.update(set or {}); m.setdefault('l_h', m.get('lq_h')); d = dev or {}
    return dict(name=name, bus=0, id=1, drive=drive, level=level, sign=1, motor=m, gear=g, limits=dict(torque_nm=4., velocity_rad_s=20., lo_rad=-9., hi_rad=9., timeout_s=.1, **(limits or {})) if not limits else {**dict(torque_nm=4., velocity_rad_s=20., lo_rad=-9., hi_rad=9., timeout_s=.1), **limits},
                conf={'servo.fet_junction_hot_start': 0, **(conf or {})}, encoder=dict(cpr=16384, **d.get('encoder', {})), sense=d.get('sense', {}), bridge=d.get('bridge', {}), config=d.get('config', {}), theta=d.get('motor', {}), bus_supply=dict(v=v or m['vbus'], r_ohm=.05, c_f=470e-6), q0_rad=0., ambient_c=ambient_c, thermal=thermal or {}, basis={})


def settings(j):
    """All drive settings of one joint, factory values filled in, plus the ones level 2 does not model."""
    b = BOARDS[j['drive']]; c = {**FACTORY, 'servo.max_current_A': min(j['motor'].get('i_max_a', 1e9), b['i_max']), 'servo.max_voltage': b['vmax'], **dict(zip(HOT, b['hot'])), **j.get('conf', {})}
    return c, sorted(k for k in c if k not in KNOWN or k in NOT_MODELLED)


def gear_of(j):
    """Gear with its damping filled in the way bench.bm.joint does it: 5 % of critical against a 0.1 kg.m2 link. Our estimate."""
    g = {k: v for k, v in j['gear'].items() if k in ('ratio', 'k_nm_rad', 'd_nm_s_rad', 'backlash_rad', 'fric_fixed_nm', 'fric_load')}; left = set(j['gear']) - set(g)
    if left: raise ValueError(f'gear settings this twin does not have: {sorted(left)}')
    g.setdefault('d_nm_s_rad', 2 * .05 * math.sqrt(g['k_nm_rad'] / (1 / .1 + 1 / (j['motor']['rotor_j'] * g['ratio']**2)))); return g


def _coss(j): return j['bridge'].get('coss_f', bm.STAGES[BOARDS[j['drive']]['stage']]['coss_f'])       # transistor capacitance per lead: estimates, bench/stages.json


def _joint(j, fit):
    """Level 2 input."""
    b, m, s = BOARDS[j['drive']], j['motor'], j['bus_supply']; c, _ = settings(j); k, pwm = j.get('config', {}), c.get('servo.pwm_rate_hz', b['pwm']); f = fit or fitted().get(j['drive']) or {}
    if pwm > 30e3: raise ValueError('level "joint" was not checked above 30 kHz')
    dead = j['bridge'].get('deadtime_s', b['dead_s']); kt = m['kt_nm_a'] * (1 + k.get('kt_err', 0)); r = m['r_ohm'] + m.get('path_ohm', .005)
    use = {**{x: v for x, v in c.items() if x in KNOWN - NOT_MODELLED and x != 'servo.pid_position.ki'}}
    return dict(motor={**{x: m[x] for x in ('pole_pairs', 'r_ohm', 'l_h', 'ld_h', 'lq_h', 'kt_nm_a', 'flux_half_a', 'rotor_j', 'viscous', 'coulomb_nm', 'cogging', 'tc_r', 'tc_flux') if x in m}, 'theta_e0_rad': j.get('theta', {}).get('theta_e0_rad', .7)}, gear=gear_of(j), bus_supply=s, encoder=dict(cpr=j['encoder'].get('cpr', 16384), mount_rad=j['encoder'].get('mount_rad', 0)),
                thermal=dict(ambient_c=j['ambient_c'], **j.get('thermal', {})), conf=use, fit=dict(delay_s=f.get('delay_halves', b['halves']) * .5 / pwm, dead_v=f.get('dead_scale', 1.) * dead * pwm * s['v'], dead_i_a=max(1e-6, f.get('dead_i_scale', 1.) * _coss(j) * s['v'] / max(dead, 1e-12)), enable_s=256 / pwm + f.get('enable_extra_s', .004)),
                drive=dict(pwm_hz=pwm, blank_s=1.5e-6, p_low_v_w=b['power'][0], p_low_v=b['power'][1], p_high_v_w=b['power'][2], p_high_v=b['power'][3], rds_ohm=m.get('path_ohm', .005), diode_w_a=.8 * 2 * dead * pwm, node_w=.5 * _coss(j) * s['v']**2 * pwm, elec_err_rad=k.get('elec_offset_err_rad', 0), r_set_ohm=r * (1 + k.get('r_err', 0)), l_set_h=m['l_h'] * (1 + k.get('l_err', 0)), kt_set_nm_a=kt))


def _switch(j, so, seed):
    """Level 1 input: a case for studies/capstone/joint.hpp plus what that file leaves out."""
    b, m, s = BOARDS[j['drive']], j['motor'], j['bus_supply']; c, _ = settings(j); g = gear_of(j); d = dict(j['bridge']); d.setdefault('deadtime_s', b['dead_s']); d['coss_f'] = _coss(j); d.pop('path_ohm', None)
    if m.get('ld_h', m['l_h']) != m['l_h']: raise ValueError('studies/capstone/joint.hpp has one inductance only')
    if min(c['servo.pid_position.kp'], c['servo.pid_position.kd']) <= 0: raise ValueError('level "switch" needs kp and kd above 0: its adapter sends gains as a share of them, and 0/0 gives no torque at all')
    x = dict(ambient_c=j['ambient_c'], **{k: m[k] for k in ('flux_half_a', 'viscous', 'coulomb_nm', 'tc_flux', 'tc_r') if k in m}, **j.get('thermal', {}))
    return dict(seed=seed, kind='moteus', so=str(so), i_max_a=c['servo.max_current_A'], kp=c['servo.pid_position.kp'] / TAU, kd=c['servo.pid_position.kd'] / TAU, timeout_s=j['limits']['timeout_s'], fv_hz=200.,
                motor=dict(pole_pairs=m['pole_pairs'], r_ohm=m['r_ohm'], l_h=m['l_h'], kt_nm_a=m['kt_nm_a'], **({'theta_e0_rad': .7} | j.get('theta', {}))), bridge=dict(rds_ohm=m.get('path_ohm', .005), **d), sense=dict(cal_samples=64, **{k: v for k, v in j['sense'].items() if k != 'cal_samples'}), encoder=j['encoder'], config=dict(current_bw_hz=1100., **j.get('config', {})),
                mech=dict(rotor_j=m['rotor_j'], cogging=m.get('cogging', []), **g), bus=s, options=c, board={}, extra=x)


class Twin:
    def __init__(self, joints, seed=1, fit=None):
        self.names = [j['name'] for j in joints]; self.joints = joints; self.n = len(joints); self.t = 0.; self.sign = np.array([float(j.get('sign', 1)) for j in joints]); self.h = []; self.chip = {}; self.ignored = {}; self._dir = None; L = self.L = lib()
        try:
            for i, j in enumerate(joints):
                if j['level'] == 'chip':
                    from . import chip
                    self.chip[i] = chip.Chip(j, gear_of(j)); self.h.append(None); continue
                if j['level'] == 'switch':
                    self._dir = self._dir or tempfile.TemporaryDirectory(dir=OUT); so = Path(self._dir.name, f'j{i}.so'); shutil.copy(built.adapter(BOARDS[j['drive']]['so']), so); case = _switch(j, so, seed * 64 + i)
                elif j['level'] == 'joint': case = _joint(j, fit); self.ignored[j['name']] = settings(j)[1]
                else: raise ValueError(f"unknown level {j['level']!r}")
                h = L.tw_open(LEVELS[j['level']], json.dumps(case, allow_nan=False).encode())
                if not h: raise RuntimeError(f"{j['name']}: {L.tw_error().decode()}")
                self.h.append(h)
                L.tw_place(h, j['q0_rad'] * self.sign[i], j.get('preload_nm', 0.) * self.sign[i])
        except BaseException:
            self.close(); raise
        self._fast = np.array([i for i in range(self.n) if self.h[i]], int); self._h = (C.c_void_p * len(self._fast))(*[self.h[i] for i in self._fast]); self._all = len(self._fast) == self.n and (self.sign == 1).all()
        self._b = [np.zeros(max(1, len(self._fast))) for _ in range(3)]; self._p = [x.ctypes.data for x in self._b]

    def advance(self, t_end, q, qd, tau):
        a, b, c = self._b; f = self._fast
        if len(f):
            if self._all: a[:] = q; b[:] = qd
            else: a[:] = np.asarray(q)[f] * self.sign[f]; b[:] = np.asarray(qd)[f] * self.sign[f]
            if self.L.tw_advance(self._h, len(f), t_end, *self._p): raise RuntimeError(self.L.tw_error().decode())
            if self._all: tau[:] = c
            else: tau[f] = c * self.sign[f]
        for i, x in self.chip.items(): tau[i] = self.sign[i] * x.advance(t_end, q[i] * self.sign[i], qd[i] * self.sign[i])
        self.t = t_end

    def command(self, j, t, c):
        if j in self.chip: raise KeyError('level "chip" takes frames: use push()')
        mode = {'stop': 0, 'position': 10}[c['mode']]; to = c.get('timeout_s', self.joints[j]['limits']['timeout_s'])
        if self.joints[j]['level'] == 'switch' and mode and abs(to - self.joints[j]['limits']['timeout_s']) > 1e-9: raise ValueError('level "switch" fixes the time-out at the start, from limits.timeout_s')
        r = np.array([t, mode, c.get('pos_rad', math.nan), c.get('vel_rad_s', 0.), c.get('ff_nm', 0.), c.get('kp_scale', 1.), c.get('kd_scale', 1.), c.get('max_torque_nm', 1e9), to], float); self.L.tw_command(self.h[j], r.ctypes.data)

    def push(self, j, t, id, data):
        if j not in self.chip: raise KeyError('levels "switch" and "joint" take command(): interface/regs.py translates frames')
        self.chip[j].push(t, id, data)

    def pop(self):
        return [(i, *r) for i, x in self.chip.items() for r in x.pop()]

    def report(self, j):
        if j in self.chip: raise KeyError('level "chip" answers with frames: use pop()')
        o = np.zeros(8); self.L.tw_report(self.h[j], o.ctypes.data); d = dict(zip(REPORT, o.tolist())); d['mode'] = int(d['mode']); d['fault'] = int(d['fault']); return d

    def fault(self, j, kind, on=True, value=0.):
        if kind not in FAULTS: raise KeyError(f'no drive fault called {kind}')
        if j in self.chip: return self.chip[j].fault(kind, on, value)
        if self.L.tw_fault(self.h[j], FAULTS[kind], int(bool(on)), float(value)): raise KeyError(f"level {self.joints[j]['level']} cannot do {kind}, on={on}")

    def truth(self):
        o = np.zeros((self.n, len(TRUTH)))
        for i in range(self.n):
            if i in self.chip: o[i] = self.chip[i].truth()
            else: self.L.tw_truth(self.h[i], o[i].ctypes.data)
        o[:, TRUTH.index('gear_nm')] *= self.sign      # the gear pushes the joint, so its torque follows the joint's direction, as in advance(). Rotor values follow the rotor
        return o

    def limits_hit(self):
        """Level 2 watches itself. Share of control steps in which each joint was where README.md says not to trust it, plus a count of steps with back-EMF above the supply. Level "switch" keeps no such count, so its joints are left out."""
        out = {}
        for i in self._fast:
            if self.joints[i]['level'] != 'joint': continue
            o = np.zeros(5); self.L.tw_limited(self.h[i], o.ctypes.data); n = max(1., o[0]); out[self.names[i]] = dict(at_ceiling=float(o[1] / n), out_of_voltage=float(o[2] / n), heat_cutback=float(o[3] / n), emf_above_supply=int(o[4]))
        return out

    def close(self):
        for h in self.h:
            if h: self.L.tw_close(h)
        self.h = []
        for x in self.chip.values(): x.close()
        self.chip = {}
        if self._dir: self._dir.cleanup(); self._dir = None

    def __enter__(self): return self
    def __exit__(self, *a): self.close()


def open(joints, seed=1, fit=None): return Twin([copy.deepcopy(j) for j in joints], seed, fit)
