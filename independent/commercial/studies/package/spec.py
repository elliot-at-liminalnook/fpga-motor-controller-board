"""The recommended open robot, in one place. runs.py feeds exactly these settings to the drives. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.package.spec       (from independent/commercial) -> spec.json, settings.csv

settings.csv: heavy, arm and finger are the values to SET. runs_used_... are what the stored runs used; the finger column was never run.

Every rating has a source line. OUR CHOICE marks a decision with no source.
"""
import csv, json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
CELLS = 9; FULL = 37.8; EMPTY = 9 * 2.9 * .95        # 24.8 V: a nearly empty battery sagging under load (studies/gearing rule)
CLAMP_ON, CLAMP_OFF, CLAMP_OHM, CLAMP_DELAY = FULL + 3, FULL + 2, 1.0, 5e-6      # 1.5 ohm until the review of 2026-12-22: too weak for this motor (supply.py)
JOINT = {
    'heavy': dict(motor='M8325s', board='x1', cooling='fan_12v', pwm=20000, ratio=14., brake_nm=37.8, top=12., i_max=60.),
    'arm': dict(motor='be8108', board='n1', cooling='fan_5v', pwm=20000, ratio=14., brake_nm=7.0, top=5., i_max=20.),
}
FINGER = dict(motor='project finger', board='c1', cooling='none', pwm=30000, ratio=13., brake_nm=0., top=2., i_max=5.)      # open: studies/showdown decides the finger
KP = {'heavy': 400., 'arm': 100.}                     # N.m/rad at the joint, the stiffness every earlier study used
ERR = {'heavy': (.50, 14.), 'arm': (.20, 6.)}          # motor turns, turns/s: twice the smallest that never stopped a healthy joint (runs.py `limits`)
STOP_ACC = 100.                                       # rad/s2 at the joint, the heavy joint's own acceleration need. OUR CHOICE
S = 'vendor/moteus/fw/bldc_servo_structs.h:'


def motion(j, jt_total):
    """Motor-side stiffness and damping for a joint stiffness, damping ratio 0.7."""
    n = JOINT[j]['ratio']; kp = KP[j] / n**2; return kp, 1.4 * math.sqrt(kp * jt_total / n**2)


def settings(j, jt_total=None):
    """name: (value, reason, source). jt_total: everything that moves, seen at the joint, kg m2."""
    J = {**JOINT, 'finger': FINGER}[j]; board = J['board']
    if jt_total is None: jt_total = {'heavy': .18 + 5.33e-4 * 196, 'arm': .045 + 1.1e-4 * 196, 'finger': 1e-3}[j]
    d = {
        'servo.pwm_rate_hz': (J['pwm'], 'x1: up from 15 kHz. Lifts its power limit by a third, so the bad day keeps 34% instead of 0.5%, for a little more drive heat' if board == 'x1' else 'as delivered', S + '505-511; limit scales with rate: bldc_servo.cc:1031-1046'),
        'servo.pid_dq_hz': (600. if board != 'c1' else 1000., "current loop speed. The maker's tool allows control rate / 30", 'adapters/moteus/adapter.cc:162 cites moteus_tool.py:2459-2478'),
        'servo.max_current_A': (J['i_max'], 'just above the bad-day burst', S + '673'),
        'servo.max_velocity': (round(1.5 * J['top'] * J['ratio'] / math.tau, 1), '1.5 x joint top speed, motor turns/s', S + '691'),
        'servo.max_voltage': (46., 'full battery + 10 V (own supply + 10 V for a finger drive). At 46, which the stored runs used, the drive burns energy from 43 V and can hide a cut supply wire from the 45.8 V guard check. PACKAGE.md, Why 47.8 V', S + '518-526, 658; docs/reference/configuration.md:172'),
        'servo.max_regen_power_W': ('NaN', 'as delivered. A limit takes braking torque away just when it is needed', S + '669'),
        'servo.default_timeout_s': (.05, 'command lost for 50 ms: act. 20 ms stopped healthy arms when the computer paused (CAPSTONE)', S + '644'),
        'servo.timeout_mode': (10, 'then slow down and hold position. 0 drops a loaded limb, 15 lets it sink', S + '654; docs/reference/configuration.md:361-375'),
        'servo.default_accel_limit': (round(STOP_ACC * J['ratio'] / math.tau), 'how hard the drive slows down by itself after lost commands: 100 rad/s2 at the joint. The delivered 50 gives only 22 and lets a leg run on 50 degrees. Commands that carry their own path must switch it off', S + '624; docs/reference/configuration.md:361-375'),
        'servo.timeout_max_torque_Nm': (5.0, 'as delivered. Applies to mode 12 only; not used', S + '645'),
        'servo.cooldown_cycles': (64, 'after a fault of its own the drive lets go at once. As delivered it keeps driving for 192 control periods, 9.6 ms at 20 kHz', S + '694-695; bldc_servo_control.h:1565-1574'),
        'servo.fet_junction_hot_start': (1, 'as delivered. After power-up or a reset the drive assumes hot transistors and gives less current for a while. The maker calls 0 safe only if a drive is never restarted hot, and our stop resets drives', S + '561-564; docs/reference/configuration.md:240-248'),
        'drv8323_conf.vds_lvl_mv': ({'x1': 200, 'n1': 200, 'c1': 260}[board], 'short-circuit trip of the driver chip. Leave it as delivered until you have measured your own board. We first said 200, 200 and 260 and WITHDREW that: at 200 an x1 trips at 81-208 A and an n1 at 48-116 A, and healthy simulated machines passed the low end (x1 173 of 200, n1 200 of 200)', 'vendor/moteus/fw/drv8323.h:301-309; topics/CURRENTCHECK.md; topics/RESETSTOP.md'),
    }
    if j != 'finger':
        kp, kd = motion(j, jt_total); pe, ve = ERR[j]
        d.update({'servo.pid_position.kp': (round(kp * math.tau, 3), f'{KP[j]:g} N.m/rad at the joint. Used for the hold after lost commands', S + '599, 711-715'), 'servo.pid_position.kd': (round(kd * math.tau, 4), 'damping ratio 0.7', S + '711-715'),
                  'servo.pid_position.ki': (0, 'no slow build-up of torque against a stop', S + '711-715'),
                  'servo.fault_position_error': (pe, 'motor turns. Twice the smallest value that never stopped a healthy joint', S + '574'), 'servo.fault_velocity_error': (ve, 'motor turns/s. Same', S + '575'),
                  'servo.enable_motor_temperature': (1, 'winding sensor. The motor, not the drive, limits a long hold', S + '569-572'), 'servo.motor_fault_temperature': (110, 'our winding limit; starts cutting 20 C earlier', S + '572')})
    return d


# Where the value to set differs from the one the stored runs used. settings() and options() still give what the runs used, so the runs can be repeated
SET = {'servo.max_voltage': dict(heavy=47.8, arm=47.8, finger='its own supply + 10'), 'drv8323_conf.vds_lvl_mv': dict(heavy='measure first, factory 700', arm='measure first, factory 700', finger='measure first, factory 940')}
RAN = {'drv8323_conf.vds_lvl_mv': 'not modelled', 'servo.fet_junction_hot_start': 0}      # the second: see options()


HARDWARE = [
    ('Battery', '9 lithium cells in series: 37.8 V full, 24.8 V at the sagging end', 'sweep.json. The best margin at every reading of friction at rest'),
    ('Heavy joint', 'moteus x1 + 12 V fan, ODrive M8325s, 14:1', 'passes.csv'),
    ('Arm joint', 'moteus n1 + 5 V fan, mjbots be8108, 14:1', 'passes.csv'),
    ('Arm shoulder holding about 1 kg out in front', 'as the heavy joint: moteus x1, M8325s. The be8108 is too weak there', 'topics/PACKAGE.md; topics/FALSESTOP.md; topics/ROBOTPACK.md'),
    ('Finger', 'moteus c1 fits at 13:1 with the example motor. Open: the showdown study decides', 'passes.csv'),
    ('Clamp', '1.0 ohm, 40.8 V on, 39.8 V off, on the stop card of each branch, switched by its own comparator. Peak 1.8 kW, up to 49 J in one hard stop', 'supply.json'),
    ('Backup diodes', '8 SMCJ40A at each x1 and n1', 'supply.json; Vishay 88394 p.2'),
    ('Brake', '37.8 N.m heavy, 7.0 N.m arm, closed 20 ms after the order. ESTIMATES', 'studies/faults/limits.py:14'),
    ('Stop order', 'brake, then reset the drives, then cut the supply 3 ms later', 'topics/RESETSTOP.md; PROTECTION.md'),
]


def options(j, jt_total):
    """The same list in the shape the bench wants. Gate-driver trip and winding sensor are not modelled there."""
    s = {k: v[0] for k, v in settings(j, jt_total).items()}; skip = ('drv8323_conf.vds_lvl_mv', 'servo.enable_motor_temperature', 'servo.motor_fault_temperature', 'servo.max_regen_power_W', 'servo.pid_dq_hz', 'servo.default_timeout_s')
    kp, kd = motion(j, jt_total)
    return {'config': {'current_bw_hz': s['servo.pid_dq_hz'], 'watchdog_s': s['servo.default_timeout_s'], 'kp_nm_rad': kp, 'kd_nm_s_rad': kd, 'i_max_a': s['servo.max_current_A']}, 'options': {**{k: v for k, v in s.items() if k not in skip}, 'servo.fet_junction_hot_start': 0}}      # bench only: a short run stands for a drive that has been on for a while


if __name__ == '__main__':
    rows = [dict(setting=k, **{j: SET[k][j] if k in SET else settings(j).get(k, ('not set',))[0] for j in ('heavy', 'arm', 'finger')}, **{'runs_used_' + j: RAN.get(k, settings(j).get(k, ('not set',))[0]) for j in ('heavy', 'arm')}, reason=next(settings(j)[k][1] for j in ('heavy', 'arm', 'finger') if k in settings(j)), source=settings('heavy')[k][2]) for k in settings('heavy')]
    with open(HERE / 'settings.csv', 'w', newline='') as f: w = csv.DictWriter(f, rows[0], lineterminator='\n'); w.writeheader(); w.writerows(rows)
    (HERE / 'spec.json').write_text(json.dumps(dict(cells=CELLS, full_V=FULL, empty_V=EMPTY, joints={**JOINT, 'finger': FINGER}, hardware=HARDWARE, settings=rows), indent=1) + '\n'); print(*rows, sep='\n')
