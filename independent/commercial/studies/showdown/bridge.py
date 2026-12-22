"""Does the cheap averaged simulator agree with the full switched bench? Constant force request, no feedback, real drive code in both.
SPDX-License-Identifier: MIT. Run from the repository root: bin/light python3 -B -m independent.commercial.studies.showdown.bridge"""
import json, math
import numpy as np
from independent.commercial.bench import bm
from independent.commercial.studies.showdown import show as S


def pair(drive, finger, codes, force=1., late=0., T=.35, i=4):
    """Object 4 is the bare 2,500 N/m wall, the only one the bench can also draw."""
    x = S.unit(finger, 'development', i); p = S.params(drive, x, dict(law=1, tD=0, tki=0, til=0), 1., dict(fast=codes), 'gram', late=late, native=0); r = S.sim(drive, p, T, [(0, force)], dec=1)
    so, stage, gain = ('moteus', 'moteus_c1', 40) if drive == 'moteus' else ('reve', 'reve_held', None); f = S.FINGERS[finger]; ff = force * S.ARM / x['N']
    c = {'adapter': str(S.OUT / f'{so}.so'), 'seed': 7, 'duration_s': T + .06, 'host_hz': 1000, 'motor': {'pole_pairs': f['pp'], 'r_ohm': f['R'], 'l_h': f['L'], 'kt_nm_a': x['kt'], 'theta_e0_rad': x['the0'], 'theta0_rad': 0.},
         'bridge': {'rds_ohm': [.015] * 3, 'prop_on_s': [1e-7] * 3, 'prop_off_s': [1e-7] * 3, 'deadtime_s': 50e-9 if drive == 'moteus' else 400e-9, 'coss_f': bm.STAGES[stage]['coss_f']}, 'bus': {'v': f['vbus']},
         'mech': {'mode': 'free', 'rotor_j': x['Jm'], 'load': {'j': x['Jl'], 'wall': {'pos_rad': 0., 'k_n_m': 1 / x['d1'], 'c_n_s_m': x['wc'], 'arm_m': S.ARM}}, 'cogging': [[x['cogk1'], x['cog1'], x['cogp']], [x['cogk2'], x['cog2'], 2 * x['cogp'] + 1]],
                  'gear': {'ratio': x['N'], 'fric_fixed_nm': x['f0'], 'fric_load': x['f1'], 'k_nm_rad': x['K'], 'd_nm_s_rad': x['Dg'], 'backlash_rad': 0.}},
         'sense': {'offset_a': [p['o1'], p['o2'], p['o3']], 'gain_err': [p['g1'], p['g2'], p['g3']], 'inl_codes': .7, 'noise_codes': codes, 'cal_samples': 510 if drive == 'moteus' else 340, 'bandwidth_hz': 1 / (2 * math.pi * (late if late > 0 else 1e-9)) if late else 0},
         'encoder': {'cpr': 16384, 'mount_rad': x['mount'], 'ecc': [[1, x['ecc'], x['eccp']]], 'latency_s': 1 / 30000 if drive == 'moteus' else 0},
         'config': {'i_max_a': 5, 'current_bw_hz': p['bw'], 'kt_err': x['kterr'], 'r_err': x['rerr'], 'l_err': x['lerr'], 'elec_offset_err_rad': x['offerr'], 'watchdog_s': .1},
         'commands': [{'t': 0, 'mode': 'torque', 'torque_nm': 0}, {'t': .061, 'mode': 'torque', 'torque_nm': ff}], 'options': {'csa_gain': 40, 'servo.fet_junction_hot_start': 0} if drive == 'moteus' else {}}
    if not late: del c['sense']['bandwidth_hz']
    # start angle: the bench measures the wall from zero, so only the electrical angle is moved
    p['th0'] = 0.; r = S.sim(drive, p, T, [(0, force)], dec=1); b = bm.run(c, trace=True)
    if not b.ok: return dict(err=b.err)
    w = lambda t, y, k: y[t > t[-1] - .15]; a, d = w(r['t'], r['i'], 0), w(b.tr['t'], b.tr['iq'], 0)
    return dict(drive=drive, finger=finger, codes=codes, force=[float(w(r['t'], r['F'], 0).mean()), float(w(b.tr['t'], b.tr['force'], 0).mean())], current_ma=[1e3 * float(a.mean()), 1e3 * float(d.mean())], noise_ma=[1e3 * float(a.std()), 1e3 * float(d.std())])


if __name__ == '__main__':
    rows = [pair(d, f, c) for d in ('moteus', 'reve') for f in S.FINGERS for c in (.6, 4.7)]
    for r in rows: print(json.dumps(r))
    (S.HERE / 'bridge.json').write_text(json.dumps(dict(label='averaged simulator first, full switched bench second; real drive code in both', rows=rows), indent=1) + '\n')
