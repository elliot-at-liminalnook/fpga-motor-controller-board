"""Make a friction recording from the shared bench: real moteus n1 firmware code driving a plant this folder did not write.
OUR SIMULATION, vendor code executed. SPDX-License-Identifier: MIT

    bin/light python3 -B -m measurement.from_bench       (from independent/commercial; about 20 s; needs build/moteus)

It checks the scorer against planted gear friction it cannot see. The result is stored so the test needs no build.
"""
from pathlib import Path
import json, math
import numpy as np
from bench import bm
from .fmt import G, Rec, write, read
from .synth import head
from .score import score

HERE = Path(__file__).resolve().parent
ARM, RATE, GEAR, SWING, SPEED, T = .3, 100., 9, .45, .35, 3.4


def session(mass, cycles, first, j=.09):
    mech = bm.joint('planetary', j, rotor_j=bm.MOTORS['mj5208']['rotor_j'])
    cmds = [{'t': 0, 'mode': 'position', 'pos_rad': -SWING * GEAR}] + [{'t': k * T, 'mode': 'position', 'pos_rad': SWING * GEAR * (1 if k % 2 else -1)} for k in range(1, 2 * cycles + 1)]
    c = bm.case('libmoteus_n1', 'mj5208', free=True, duration=(2 * cycles + 1) * T, seed=11 + first, more=bm.merge(mech, {
        'commands': cmds, 'mech': {'load': {'j': j, 'gravity_nm': mass * G * ARM, 'gravity_zero_rad': -math.pi / 2}}, 'sense': {'noise_codes': 4.5},
        'options': {'servo.default_accel_limit': 5, 'servo.default_velocity_limit': SPEED * GEAR / (2 * math.pi), 'servo.pid_position.ki': 60 * 2 * math.pi, 'servo.pid_position.ilimit': .5},
        'config': {'kp_nm_rad': 3, 'kd_nm_s_rad': .03}}))
    r = bm.run(c, trace={'decimate': 1})
    if not r.ok or r['tele_fault']: raise RuntimeError(r.err or r['tele_fault'])
    n = round(r['control_hz'] / RATE); t, x, i = r.tr['t'][::n], r.tr['th'][::n] / GEAR, r.tr['tele_iq'][::n]
    k = t >= T; rep = first + ((t[k] - T) // (2 * T)); keep = rep < first + cycles
    return {'t_s': t[k][keep], 'rep': rep[keep], 'mass_kg': np.full(keep.sum(), mass), 'angle_rad': np.round(x[k][keep], 5), 'i_a': np.round(i[k][keep], 3)}


if __name__ == '__main__':
    a, b = session(.3, 4, 0), session(1., 4, 4); b['t_s'] = b['t_s'] + a['t_s'][-1] + 5
    kt = bm.MOTORS['mj5208']['kt_nm_a'] * GEAR; g = bm.JOINTS['planetary']['gear']
    h = {**head('friction', rate_hz=RATE, arm_m=ARM, kt_out_nm_a=round(kt, 4), i_err_a=.02, i_drift_a=.003, i_limit_a=30), 'drive': 'moteus-n1 firmware dfd74db in simulation', 'unit_id': 'bench'}
    f = HERE / 'examples' / 'friction_bench.csv'; f.parent.mkdir(exist_ok=True); write(Rec(h, {k: np.r_[a[k], b[k]] for k in a}), f); s = score(read(f)); print(json.dumps(s, indent=1))
    (HERE / 'from_bench.json').write_text(json.dumps(dict(_about='OUR SIMULATION with moteus firmware code executed. Planted gear friction against what the scorer found. Made by measurement/from_bench.py.',
        planted=dict(k_nm_a=kt, fixed_nm=g['fric_fixed_nm'], per_load=g['fric_load']), found=s), indent=1) + '\n')
