"""Three example joints, five controllers and one motion for the fault study. SPDX-License-Identifier: MIT

Joint numbers come from revb/profiles.json at pin b4a9646 unless marked. Everything run here is OUR SIMULATION;
the controllers inside moteus, VESC and ODrive cases are vendor code executed on a simulated motor.
"""
import fcntl, json, math
from bench import bm

# load_nm: gravity torque at the output that the motor must hold. Heavy: 30 A x 0.08 x 8 x 0.9 (Revision C's 17.28 N.m).
# Arm: 10 A x 0.05 x 8 x 0.8. Finger: no gravity, pressing 5 N at 50 mm (our choice).
# Friction: heavy and arm use the AK80-9 measurement (joints.json). Finger: 30% of load, the profile's 0.7 efficiency.
# ESTIMATES: arm pole pairs, arm rotor inertia (mj5208 value), all stiffness, finger friction split, bus capacitance of arm
# and finger. Heavy capacitance: 8 x 150 uF, Revision E's own adapter assumption (docs/rev-e/COMMERCIAL.md).
JOINTS = {
    'finger': dict(motor='P', over={}, vbus=24., gear=10., j=5e-4, load=0., i_cont=2., i_max=5., arm_m=.05, k_out=5., c_f=100e-6, r_src=.1,
                   fric=(.02, .30), k=100., lash=.0044, amp=.4, dur=.4, wall=True, speed=2.),
    'arm': dict(motor='H', over={'motor': {'r_ohm': .094, 'l_h': 1e-4, 'kt_nm_a': .05}, 'bridge': {'rds_ohm': .006}}, vbus=36., gear=8., j=.05, load=3.2,
                i_cont=10., i_max=30., arm_m=.4, k_out=100., c_f=470e-6, r_src=.05, fric=(.4057, .0965), k=1614., lash=.00576, amp=.7, dur=.3, wall=False, speed=5., rotor_j=5.6e-5),
    'heavy': dict(motor='H', over={}, vbus=42., gear=8., j=.2, load=17.28, i_cont=30., i_max=60., arm_m=.4, k_out=400., c_f=1.2e-3, r_src=.03,
                  fric=(.4057, .0965), k=1614., lash=.00576, amp=1.0, dur=.3, wall=False, speed=12.),
}
for n, J in JOINTS.items():
    m = bm.MOTORS[J['motor']]
    J.setdefault('rotor_j', m['rotor_j'])
    J.update(name=n, r=J['over'].get('motor', {}).get('r_ohm', m['r_ohm']) + J['over'].get('bridge', {}).get('rds_ohm', m['path_ohm']),
             l=J['over'].get('motor', {}).get('l_h', m['l_h']), kt=J['over'].get('motor', {}).get('kt_nm_a', m['kt_nm_a']), pp=m['pole_pairs'])
    J['jt'] = J['j'] + J['rotor_j'] * J['gear']**2      # everything that moves, seen at the output
WALL_K, WALL_C = 25000., 18.   # N/m and N.s/m: Revision C CONTACT-STOP.md obstacle

BOARD = {'finger': ('libmoteus', 'moteus_c1'), 'arm': ('libmoteus_n1', 'moteus_n1'), 'heavy': ('libmoteus_x1', 'moteus_x1')}
VESC = {'finger': ('libvesc_edu', 'vesc_edu'), 'arm': ('libvesc', 'vesc6'), 'heavy': ('libvesc', 'vesc6')}
CONTROLLERS = ('moteus stock', 'moteus set up', 'VESC set up', 'ODrive 0.5.6 set up', 'Revision E loop')
T0 = .15                       # s, when the motion starts and when faults at rest begin
# Drive-side error limits, motor turns and turns/s. Chosen on development units in nuisance.py, about twice the largest normal error.
LIMITS = {'finger': (.30, 40.), 'arm': (.16, 9.), 'heavy': (.25, 9.)}


def minjerk(u):
    u = min(max(u, 0.), 1.)
    return u**3 * (10 - 15 * u + 6 * u * u), 30 * u * u * (1 - u)**2


def reference(J, t, moving, sign=1.):
    """Output position and speed asked for at time t."""
    if not moving:
        return 0., 0.
    p, v = minjerk((t - T0) / J['dur'])
    return sign * J['amp'] * p, sign * J['amp'] * v / J['dur'] if T0 < t < T0 + J['dur'] else 0.


def gains(J):
    jm = J['jt'] / J['gear']**2; kp = J['k_out'] / J['gear']**2
    return kp, 1.4 * math.sqrt(kp * jm)


def commands(J, who, moving, duration, sign=1., press=False, hold=0.):
    if who.startswith('Revision E'):     # the pinned loop accepts current only: gravity current, nothing else
        i = (J['load'] or (.25 if press else 0.)) / J['gear'] / J['kt']
        return [{'t': 0, 'mode': 'current', 'iq_a': i}]
    kp, kd = gains(J); out = []; n = round(duration * 500) if moving else 1
    for k in range(n):
        t = k / 500; p, v = reference(J, t, moving, sign)
        if press: p = .25 / J['k_out']
        c = {'t': t, 'mode': 'impedance', 'pos_rad': hold + p * J['gear'], 'vel_rad_s': v * J['gear'], 'kp_nm_rad': kp, 'kd_nm_s_rad': kd, 'ff_nm': J['load'] / J['gear']}
        if who.startswith('VESC'): c['mode'] = 'position'   # no impedance command and no feed-forward input
        out.append(c)
    return out


def settings(J, who):
    """Exact vendor settings. Listed in PROTECTION.md."""
    n = J['name']
    if who == 'moteus stock':
        return {'config': {'current_bw_hz': 200, 'watchdog_s': .1}, 'options': {'servo.fet_junction_hot_start': 0}}
    if who == 'moteus set up':
        pe, ve = LIMITS[n]; kp, kd = gains(J)
        # Position gains are stored as well as sent: after a silent host the drive holds position with the stored ones.
        return {'config': {'current_bw_hz': 1100, 'watchdog_s': .02, 'kp_nm_rad': kp, 'kd_nm_s_rad': kd},
                'options': {'servo.fet_junction_hot_start': 0, 'servo.timeout_mode': 10, 'servo.fault_position_error': pe, 'servo.fault_velocity_error': ve,
                            'servo.max_current_A': J['i_max'], 'servo.max_velocity': 1.5 * J['speed'] * J['gear'] / bm.math.tau, 'servo.max_voltage': J['vbus'] + 8.}}
    if who == 'VESC set up':
        kp, kd = gains(J)
        return {'config': {'current_bw_hz': 1100, 'watchdog_s': .02, 'kp_nm_rad': kp, 'kd_nm_s_rad': kd}, 'options': {'f_zv': 30000, 'cc_min_current': 0, 'pid_rate_hz': 10000, 'max_vin': min(J['vbus'] + 8., 57.), 'fault_stop_ms': 1e6}}
    if who.startswith('ODrive'):
        return {'config': {'current_bw_hz': 440, 'watchdog_s': .02}, 'options': {'bEMF_FF_enable': 1}}
    return {'config': {'current_bw_hz': 1100, 'watchdog_s': .02}}


def adapter(J, who):
    n = J['name']
    if who.startswith('moteus'): return BOARD[n]
    if who.startswith('VESC'): return VESC[n]
    if who.startswith('ODrive'): return ('libodrive56', 'odrive36')
    return ('reve_small' if n == 'finger' else 'reve_heavy', 'reve_held')


def case(joint, who, *, moving=False, press=False, sign=1., duration=None, more=None, node=False, hold=0.):
    """hold: motor angle, rad, where the motion starts. 0 is a special place: there the encoder reads one count from all ones."""
    J = JOINTS[joint]; so, stage = adapter(J, who); duration = duration or .6
    gear = {'ratio': J['gear'], 'fric_fixed_nm': J['fric'][0], 'fric_load': J['fric'][1], 'k_nm_rad': J['k'], 'backlash_rad': J['lash']}
    mech = bm.joint('planetary', J['j'], load_nm=-J['load'], rotor_j=J['rotor_j'], **gear)
    mech['mech']['rotor_j'] = J['rotor_j']
    if J['wall'] and (press or moving):   # pressing: touching at start. moving: the wall is just past the end of the motion
        mech['mech']['load']['wall'] = {'pos_rad': hold / J['gear'] + (0. if press else 1.1 * J['amp']), 'k_n_m': WALL_K, 'c_n_s_m': WALL_C, 'arm_m': J['arm_m'], 'dir': 1}
    f = bm.merge(J['over'], mech)
    f = bm.merge(f, {'bus': {'v': J['vbus'], 'c_f': J['c_f'], 'r_ohm': J['r_src']}, 'config': {'i_max_a': J['i_max']}})
    f = bm.merge(f, settings(J, who))
    if so.startswith('reve'): f = bm.merge(f, {'bridge': {'deadtime_s': 100e-9}})
    if so == 'reve_heavy' and joint == 'arm': pass
    if node: f = bm.merge(f, bm.stage(stage))
    if who.startswith('Revision E') and moving:      # it cannot follow a path: start at the middle of the motion instead
        f = bm.merge(f, {'mech': {'speed_rad_s': sign * 1.875 * J['amp'] / J['dur'] * J['gear']}})
    if hold: f = bm.merge(f, {'motor': {'theta0_rad': hold}})
    f['commands'] = commands(J, who, moving, duration, sign, press, hold)
    c = bm.case(so, J['motor'], free=True, duration=duration, more=bm.merge(f, more))
    c['name'] = f'{joint}/{who}'
    return c


# Motor angles used for every fault while holding still: spread over the magnetic pattern, and none near 0.
HOLDS = (.30, 1.42, -.85, -1.95)
WAYS = {'finger': ('pressing', 'closing', 'opening')}


def run_many(cases, **kw):
    """The shared bench stops some clamp runs with a false alarm, 'diode commutation did not settle'. studies/regen found why and keeps a copy
    with that one counter fixed; everything else in it is the same source (docs REGEN.md)."""
    from studies.regen import private_bench
    return bm.run_many(cases, exe=private_bench.build(), **kw)


def ways(joint): return WAYS.get(joint, ('holding', 'raising', 'lowering'))


def spots(joint, way, fracs):
    """The places where a fault is injected: keyword sets for matrix.build."""
    k = ways(joint).index(way)
    return [dict(moving=False, hold=h) for h in HOLDS] if not k else [dict(moving=True, sign=1. if k == 1 else -1., frac=f) for f in fracs]


def save(path, part, new, fresh=False, **top):
    """Merge new rows into one section of a result file. Locked, so pieces may run side by side."""
    with open(bm.TOP / 'build' / 'faults.lock', 'w') as f:
        fcntl.flock(f, fcntl.LOCK_EX); d = json.loads(path.read_text()) if path.exists() else {}
        d.update(top); d[part] = new if fresh else {**d.get(part, {}), **new}; path.write_text(json.dumps(d, indent=0, default=float) + '\n')
