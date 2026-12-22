"""The first heavy bench joint from parts one can buy, each number with its source. PARTS.md is the readable version. SPDX-License-Identifier: MIT

heavy() returns one nominal machine; heavy(unit=(stream, i)) a machine with hidden differences. No part of the joint reads `SRC`.
Label key: [doc] maker's page, [calc] our calculation, [est] OUR ESTIMATE, [job] the project's example job, not a product.
"""
import copy, json, math, zlib
import numpy as np
from ...bench import bm
SRC = {
    'motor': '[doc] ODrive M8325s 100KV, $149, 840 g, 92 mm: docs.odriverobotics.com/v/latest/hardware/odrive-motors.html, read 2026-12-22: 24 mohm and 9.9 uH phase to neutral, 0.083 N.m/A peak, 20 pole pairs, 40 A still air, 60 A fan, 80 A for 3 s, thermistor NTC 10k 3435. Shop page as saved 2026-12-21 (data/raw/rep-cost): LCC40 version in stock, bare wire not',
    'rotor_j': '[est] motor 5.33e-4 kg m2 by 0.30 m r^2 (studies/gearing/catalog.py, 0.25 to 0.43 for motors that publish it) + [doc] brake rotor 25.6e-6 (B.8981.EN p. 15) + [est] gear input 1e-5', 'flux_half_a': '[est] studies/gearing/catalog.py. Torque lost at high current is unknown for this motor (LEGRATIO.md)',
    'winding': '[est] 50 C nominal, 20 to 110 C: 110 is the ceiling LEGRATIO.md works with. Resistance +0.39 %/K copper; magnets -0.064 %/K of winding rise, as studies/falsestop/winding.c. The drive was set up at 25 C and does not know',
    'gear': '[doc] REV MAXPlanetary base kit REV-25-2109 + 3:1 REV-21-2101 + 5:1 REV-21-2103: $100, 0.581 kg; standing load 290 N.m held, 240 fails, output socket 250 (docs.revrobotics.com load ratings), read 2026-12-22. 8 mm keyed input, 1/2 inch hex output',
    'friction': '[est] two stages: studies/legratio/parts.py, from a measured AK80-9 (arXiv 2110.01562). REV publishes neither friction, play, stiffness nor efficiency', 'play': '[est] 10 mrad, 2 to 30. FIRSTJOINT.md: published spread of planetary joints 2 to 45', 'stiffness': '[est] 1614 N.m/rad, half to one and a half. [calc] the kit\'s 76 mm steel hex shaft alone gives about 3,100',
    'load': '[job] 17.28 N.m level, 0.18 kg m2, hand at 0.4 m: studies/package/sweep.py JOB heavy', 'settings': 'studies/package/spec.py options(heavy); gate trip not modelled',
    'brake': '[doc] mayr ROBA-servostop 8981 size 80, B.8981.EN pp. 15-18. [calc] 24.3 to 31.9 ms with the SMCJ58A clamp, studies/stopspec/circuits.json', 'brake_nm': '[doc] 4 N.m is "very likely", +75 % at most, -10 % over 60 C (p. 15)',
    'c_f': '1.2 mF at each heavy drive: studies/faults/joints.py; at least 1 mF asked by STOPBOARD.md', 'battery': '[est] 9 cells, 3.5 to 4.2 V each; 30 mohm in all to the drive (studies/faults/joints.py r_src), split 20 + 10; 2 uH of cable (studies/regen/bus.py lb + lh)',
    'clamp': '1 ohm, on 40.8 V (40.4 to 41.2), off 1 V lower: STOPBOARD.md', 'trip': '140 to 180 A: STOPBOARD.md, 0.25 mohm sense resistor', 'board': 'thresholds and delays with their ranges: STOPBOARD.md, studies/stopspec/limits.json', 'cable coupling': '[est] 50 pF a metre, 20 to 150 for machines',
    'force': 'ATO-DYJN-103 flange, 100 N.m, $135 (studies/torquecell/sources.csv). The 50 N.m size has 75 N.m as its last limit, and a brake at +75 % puts 105 N.m on the gear', 'dead time, loss': 'openstack/twin BOARDS (adapters/moteus/README.md)'}
MUST_MAKE = ('a flanged 8 mm keyed shaft: the motor drives only through M3 screws on a 31 mm circle', 'a hub that carries the brake rotor on that shaft', 'the frame, and bearings for sideways load: the maker warns that it weakens the gear')
G = 17.28; RATIO = 15.; KP = 400.; J_LINK = .18; J_MOTOR = 5.33232e-4; J_ROTOR = J_MOTOR + 25.609e-6 + 1e-5; R25, PATH, KT25, R_SET = .024, .0031, .083, .024 + .0031
FRIC = (.4057 * 1.5, .0965 + .0204 * 1.0965); K_GEAR, PLAY = 1614., .010


def hot(j, c, r_cal=0., kt_cal=0.):
    """Set the true winding for c degrees, and what the drive believes from its set-up at 25 C. Works the same at both levels, because only the two values change."""
    m = j['motor']; m['r_ohm'] = R25 * (1 + .00393 * (c - 25)); m['kt_nm_a'] = KT25 * (1 - .00107 * .6 * (c - 25)); j['winding_c'] = c; j['config'].update(r_err=R_SET * (1 + r_cal) / (m['r_ohm'] + PATH) - 1, kt_err=KT25 * (1 + kt_cal) / m['kt_nm_a'] - 1)


def heavy(unit=None, conf=None):
    kp = KP / RATIO**2; jt = J_LINK + J_ROTOR * RATIO**2; kd = 1.4 * math.sqrt(kp * jt / RATIO**2); tau = math.tau
    j = dict(name='heavy', id=1, drive='moteus_x1', level='switch', sign=1, q0_rad=0., ambient_c=25., thermal={}, theta={'theta_e0_rad': 0.}, encoder=dict(cpr=16384), sense={}, bridge={}, config=dict(current_bw_hz=600.), bus_supply=dict(v=37.8, r_ohm=.01, c_f=1.2e-3),
             motor=dict(pole_pairs=20, r_ohm=R25, path_ohm=PATH, l_h=9.9e-6, kt_nm_a=KT25, rotor_j=J_ROTOR, flux_half_a=258.), gear=dict(ratio=RATIO, k_nm_rad=K_GEAR, backlash_rad=PLAY, fric_fixed_nm=FRIC[0], fric_load=FRIC[1]), limits=dict(timeout_s=.05),
             conf={'servo.fet_junction_hot_start': 0, 'servo.pwm_rate_hz': 20000., 'servo.pid_dq_hz': 600., 'servo.max_current_A': 60., 'servo.max_velocity': 1.5 * 12 * RATIO / tau, 'servo.max_voltage': 47.8, 'servo.timeout_mode': 10, 'servo.default_accel_limit': 100. * RATIO / tau, 'servo.cooldown_cycles': 64,
                   'servo.pid_position.kp': kp * tau, 'servo.pid_position.kd': kd * tau, 'servo.pid_position.ki': 0., 'servo.fault_position_error': .5, 'servo.fault_velocity_error': 14., **(conf or {})})
    m = dict(joint=j, load=dict(j=J_LINK, gravity_nm=G, hand_m=.4, drag=0.), brake=dict(nm=4., grip_s=28e-3), sensors=dict(angle_seed=1, force_seed=2), supply=dict(neighbour_w=('rest',)), board={}, seed=1); hot(j, 50.)
    if unit is not None:      # ESTIMATES unless SRC says otherwise
        stream, i = unit; g = np.random.default_rng([bm.SEEDS[stream], i, zlib.crc32(b'joint')]); u = lambda a, b: float(g.uniform(a, b)); r = j['gear']; f = u(.5, 1.5); r['fric_fixed_nm'] *= f; r['fric_load'] *= f; r['k_nm_rad'] *= u(.5, 1.5); r['backlash_rad'] = u(.002, .030)
        s = 1 + .03 * float(g.standard_normal()); m['load']['j'] *= s; m['load']['gravity_nm'] *= s; j['motor']['rotor_j'] = J_MOTOR * u(.25, .43) / .30 + J_ROTOR - J_MOTOR; c = u(20., 110.); hot(j, c, .04 * float(g.standard_normal()), .006 * float(g.standard_normal()))
        m['brake'] = dict(nm=4. * u(1., 1.75) * (.9 if c > 60 else 1.), grip_s=u(24.28e-3, 31.85e-3)); m['seed'] = int(g.integers(1, 2**30)); m['sensors'] = dict(angle_seed=m['seed'] + 1, force_seed=m['seed'] + 2); j['theta']['theta_e0_rad'] = u(0, tau); j['config']['elec_offset_err_rad'] = .05 * float(g.standard_normal())
        v = 9 * u(3.5, 4.2); on = u(40.4, 41.2); j['bus_supply']['v'] = v; m['supply'] = dict(volts=v, clamp_on=on, clamp_off=on - 1, trip_a=u(140, 180), diode_v=u(44.4, 49.1), neighbour_w=('working', m['seed']))
        m['board'] = dict(lapse_ms=u(.17, .29), alive_ms=u(2.25, 3.75), delay1_ms=u(33.88, 55.97), delay2_ms=u(3.23, 5.34), pull=u(.856, .930), schmitt_v=u(1.48, 1.92), coupling_pf=math.exp(u(math.log(20), math.log(150))), amps_err=.01 * float(g.standard_normal()), volts_err=.003 * float(g.standard_normal()))
    return m
