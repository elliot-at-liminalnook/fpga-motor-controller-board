"""Is level 1 the same thing as the full bench? Same commands and joint through bench/runner.cpp and through this folder. SPDX-License-Identifier: MIT
usage, from the repository root:  independent/commercial/bin/light python3 -B -m independent.commercial.openstack.twin.against_bench     (writes bench.json)
The full bench has no exchange step: it solves motor, gear and link together. So this also measures
what cutting the joint at the gear output every 50 us costs. All three columns are OUR SIMULATION; bench and level 1 execute vendor code."""
import json, math, sys
import numpy as np
from . import HERE, BOARDS, arm, example, settings, _coss, gear_of
from .study import R, ref
from independent.commercial.bench import bm
TAU = 2 * math.pi
CASES = {'reach': dict(ref=R['reach'], T=.6), 'swing': dict(ref=R['swing'], T=.6), 'small_steps': dict(ref=R['steps'], T=.5), 'hard_hit': dict(ref=R['reach'], T=.45, wall=.2, wall_k=4000., wall_c=4.), 'load_step': dict(ref=R['hold'], T=.4, load=(.2, 2.5)), 'c1_reach': dict(ref=R['reach'], T=.6, drive='moteus_c1'), 'ring': dict(ref=R['swing'], T=.6, gear='cable', set=dict(ratio=9., fric_load=0., d_nm_s_rad=1.), kd=.6)}


def full(j, lk, c, T, load=None):
    """The same joint as a bench/ case. Commands are rotor side there."""
    b, m, s = BOARDS[j['drive']], j['motor'], j['bus_supply']; cf, N = settings(j)[0], j['gear']['ratio']; opt = {k: v for k, v in cf.items() if k != 'servo.max_current_A'}
    x = bm.case(b['so'], 'mj5208', free=True, duration=T, more=dict(bridge=dict(deadtime_s=b['dead_s'], coss_f=_coss(j)), mech=dict(gear=gear_of(j), load=dict(j=lk['j'], torque_nm=0.)), motor=dict(theta_e0_rad=.7), config=dict(i_max_a=cf['servo.max_current_A'], kp_nm_rad=cf['servo.pid_position.kp'] / TAU, kd_nm_s_rad=cf['servo.pid_position.kd'] / TAU, watchdog_s=.1), sense=dict(cal_samples=64), bus=dict(v=s['v'], r_ohm=s['r_ohm'], c_f=s['c_f'])))
    x['host_hz'] = 0      # send each command once: resending a stale moving target at the default 1 kHz makes it lag 0.5 ms
    x['options'] = opt; x['commands'] = [dict(t=float(r[0]), mode='impedance', pos_rad=float(r[2] * N), vel_rad_s=float(r[3] * N), kp_nm_rad=cf['servo.pid_position.kp'] / TAU, kd_nm_s_rad=cf['servo.pid_position.kd'] / TAU, ff_nm=float(r[4] / N), max_torque_nm=float(r[7] / N)) for r in c]
    if lk['wall'] < 1e8: x['mech']['load']['wall'] = dict(pos_rad=lk['wall'], k_n_m=lk['wall_k'], c_n_s_m=lk['wall_c'])
    if load: x['faults'] = [dict(t=load[0], type='ext_torque', value=load[1])]
    r = bm.run(x, trace=dict(decimate=1))
    if r.err: raise RuntimeError(r.err)
    return r


def one(name):
    q = dict(CASES[name]); kd = q.get('kd', .15); j = example(drive=q.get('drive', 'moteus_n1'), gear=q.get('gear', 'planetary'), set=q.get('set'), conf={'servo.pid_position.kp': 40., 'servo.pid_position.kd': kd}); w = {k: q[k] for k in ('wall', 'wall_k', 'wall_c') if k in q}
    lk = arm.link(j=.02, damp=0., gravity=0., **w); T = q['T']; c = arm.stream(ref(q['ref']), T, inertia=.02, late=1.3e-5); load = q.get('load'); f = full(j, lk, c, T, load); ev = [(load[0], 'load', 1, load[1])] if load else (); o = {}
    for k in ('switch', 'joint'):
        z = arm.run(j, lk, c, T, level=k, events=ev, every=1); t = z['t']; m = t > .1; b = lambda n: np.interp(t, f.tr['t'], f.tr[n]); q0 = b('thl'); o[k] = dict(angle_mrad=round(1e3 * float(np.sqrt(((z['q'] - q0)[m]**2).mean())), 4), peak_gear_nm=[round(float(abs(x).max()), 3) for x in (f.tr['tout'][f.tr['t'] > .1], z['tau'][m])], iq_rms_a=[round(float(np.sqrt((x**2).mean())), 3) for x in (f.tr['iq'][f.tr['t'] > .1], z['iq_a'][m])])
    return o


if __name__ == '__main__':
    d = {}
    for n in sys.argv[1:] or CASES: d[n] = one(n); print(n, json.dumps(d[n]), flush=True)
    if len(sys.argv) == 1: (HERE / 'bench.json').write_text(json.dumps(dict(label='bench and level switch: vendor code executed on our simulated motor; level joint: our simulation. No hardware', command='bin/light python3 -B -m independent.commercial.openstack.twin.against_bench', meaning='pairs are [full bench, this level]; angle is RMS difference from the full bench', cases=d), indent=1) + '\n')
