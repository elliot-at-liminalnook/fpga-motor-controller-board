"""One heavy joint and a three-joint arm built from the RECOMMENDED parts, run by the maker's moteus code or by Revision E's own loop. SPDX-License-Identifier: MIT

OUR SIMULATION. moteus rows execute the maker's control code (dfd74db). Revision E rows execute the project's loop; its five files are the same at b4a9646,
e77d0b5, 0058b8e and today. The card (guard.c) and the checks in the drive (drivecheck.c) are unchanged. Parts, gear and settings: studies/package/spec.py and
topics/LEGRATIO.md, read 2026-12-22. Spreads between machines: studies/falsestop/rates.py. Links, motions and pushes: studies/guard/sim.py.
"""
import copy, json, math, shutil, subprocess as sp, tempfile
from pathlib import Path
import numpy as np
from independent.commercial.bench import bm
from independent.commercial.studies.guard import sim as G
HERE = Path(__file__).resolve().parent; WORK = bm.TOP / 'build/guardpack'; RES = HERE / 'results'
JCOLS = 'q qd qref qplan tau iq qm vdrive tm id'.split(); COLS = G.COLS; TAU = 2 * math.pi
N = 15.; V = 37.8                                          # LEGRATIO.md: 3:1 and 5:1 stages of one kit. be8108 also passes at 15:1 on 9 cells (studies/package/passes.csv)
M83 = dict(r=.024, ld=9.9e-6, l=9.9e-6, kt=.083, pp=20, jm=5.43e-4, i_max=60., cog=[120, .02], so='libmoteus_x1', rds=.005, dead=875e-9, shunt=.0005, reve_shunt=.0005, top=12., pos=.5, vel=14., accel=223., kp=400., kd=14.9)
BE8 = dict(r=.091, ld=35e-6, l=53.2e-6, kt=.06148, pp=21, jm=1.2e-4, i_max=20., cog=[252, .01], so='libmoteus_n1', rds=.006, dead=118e-9, shunt=.0005, reve_shunt=.0015, top=5., pos=.2, vel=6., accel=223., kp=100., kd=3.66)
# cogging sizes and reve_shunt (same ratio of range to limit as on the heavy joint) are OUR CHOICES. pos, vel: servo.fault_position_error and fault_velocity_error
K = 1614.; FRIC = (.4057 * 1.5, .0965 + .0204 * 1.0965); LASH = .00576
KINDS = {'heavy': dict(links=dict(l=[.4], m=[17.6], c=[.1], i=[.024]), cb=1.7e-3, vmax=[12.], payload=0., joints=[dict(M83, brake=37.8)], law=[8.], cross=[.020], over=[13.]),
         'arm': dict(links=dict(l=[.35, .30, .10], m=[2.1, 1.2, .3], c=[.225, .20, .05], i=[.025, .012, .0008]), cb=1e-3, vmax=[5., 7., 6.], payload=1., joints=[dict(M83, brake=37.8), dict(BE8, brake=14.), dict(BE8, brake=7.)], law=[8., 4., 4.], cross=[.020, .018, .018], over=[12., 15., 15.])}
NEW = dict(volts=1.5, fast=.10, sum=6.); OLD = dict(emf=150., sum=.15)      # FALSESTOP.md's limits, and GUARD.md's
STREAM = dict(development=7701, confirmation=7703, fresh=7705)      # fresh: drawn after the review, for again.py
A_ = G.KINDS and dict(HOME=[.40, .05, 0.], B=[.60, .35, 0.], C=[.62, -.15, 0.], S=[.62, .05, 0.])
def seq(kind, first, *steps, **k): return dict(start=first, moves=[dict(t=t, dur=d, to=to) for t, d, to in steps], **k)
_c = [(.2 + .4 * k, .3, [.5 if k % 2 else -.5]) for k in range(9)]; _a = [(.2 + .55 * k, .45, A_['HOME'] if k % 2 else A_['B']) for k in range(7)]
PLANS = {'heavy': dict(lift=seq('h', [-.5], (.2, .3, [.5]), joint_space=1), lower=seq('h', [.5], (.2, .3, [-.5]), joint_space=1), hold=seq('h', [0.], (.2, .1, [0.]), joint_space=1), move=seq('h', [-2.07], (.2, .3, [-1.07]), joint_space=1), work=seq('h', [.5], *_c, joint_space=1)),
         'arm': dict(lift=seq('a', A_['HOME'], (.2, .38, A_['B'])), lower=seq('a', A_['B'], (.2, .45, A_['C'])), hold=seq('a', A_['B'], (.2, .1, A_['B'])), move=seq('a', A_['HOME'], (.2, .38, A_['S'])), work=seq('a', A_['HOME'], *_a))}
WHEN = {'heavy': dict(lift=(.34,), lower=(.28, .36), hold=(.5,), move=(.34,)), 'arm': dict(lift=(.38,), lower=(.40,), hold=(.5,), move=(.36,))}


def unit(stream, i, kind, angle=.05, offset_warm=15.):
    """Hidden differences of one machine. angle: how well the drive knows its motor's angle, electrical rad, 1 sigma (.05 is .14 degrees at the shaft). All ESTIMATES except where rates.py names a source."""
    Z = KINDS[kind]; n = len(Z['joints']); g = np.random.default_rng([STREAM[stream], i, len(kind)])
    u = dict(joints=[], mass=(1 + .03 * g.standard_normal(n)).tolist(), com=(1 + .02 * g.standard_normal(n)).tolist(), payload=float(1 + .05 * g.standard_normal()), home=float(1e-3 * g.standard_normal()), seed=int(g.integers(1, 2**30)), index=i)
    for j, J in enumerate(Z['joints']):
        ph = lambda: float(g.uniform(-math.pi, math.pi)); le = g.normal(.07, .17)
        while abs(le) > .39: le = g.normal(.07, .17)
        amp = lambda drift, typ, s, gain: (dict(gain_err=(g.uniform(-gain, gain, 3) + g.uniform(-.01, .01, 3)).tolist(), offset_tc_a_k=((g.standard_normal(3) if typ else g.uniform(-1, 1, 3)) * drift / s).tolist(), inl_codes=.7, noise_codes=.6))
        k = float(g.uniform(.7, 1.5))
        u['joints'].append(dict(motor=dict(theta_e0_rad=ph()), prop=[np.maximum(0, 1e-7 + 8e-9 * g.standard_normal(3)).tolist() for _ in 'ab'], enc=dict(mount_rad=ph(), ecc=[[1, .0015, ph()], [2, .0007, ph()]]),
            config=dict(r_err=float(.04 * g.standard_normal()), l_err=float(le), kt_err=float(.006 * g.standard_normal()), elec_offset_err_rad=float(angle * g.standard_normal())), dead_v=float(.15 * g.standard_normal()),
            sense=dict(moteus=amp(10e-6, True, J['shunt'], .03), reve=amp(250e-9, False, J['reve_shunt'], .002)), warm=float(g.uniform(0, 60)), board=float(g.uniform(0, offset_warm)),
            fric=float(g.uniform(.5, 1.5)), lash=float(g.uniform(.3, 1.5)), k=k, k_said=k * (1 + .1 * float(g.standard_normal())), cal=(1 + .15 * g.standard_normal(2)).tolist(), sup=dict(cpr=16384, noise_rad=1e-4, mount_rad=ph(), ecc=[[1, .0015, ph()], [2, .0007, ph()]])))
    return u


def drive(J, who, U, vmax, act, dry):
    """act: our checks may stop the drive. Otherwise they only take notes."""
    kg = K * U['k']; jl = 1 / (1 / .1 + 1 / (J['jm'] * N * N)); psi = J['kt'] / 1.5 / J['pp']; pwm = 60000 if who == 'reve' else 20000; dead = 100e-9 if who == 'reve' else J['dead']
    c = dict(kind=who, i_max_a=J['i_max'], kp=J['kp'] / N**2, kd=J['kd'] / N**2, timeout_s=.05, fv_hz=200., motor=dict(pole_pairs=J['pp'], r_ohm=J['r'], l_h=J['l'], ld_h=J['ld'], kt_nm_a=J['kt'], tc_m=-.00107, warm_k=U['warm'], board_k=U['board'], **U['motor']),
             bridge=dict(rds_ohm=J['rds'], prop_on_s=U['prop'][0], prop_off_s=U['prop'][1], deadtime_s=dead), sense=dict(U['sense'][who]), encoder=dict(cpr=16384, **U['enc']), config=dict(U['config'], current_bw_hz=600. if who == 'moteus' else 1100.),
             mech=dict(rotor_j=J['jm'], ratio=N, k_nm_rad=kg, d_nm_s_rad=2 * .05 * math.sqrt(kg * jl), backlash_rad=LASH * U['lash'], fric_fixed_nm=FRIC[0] * U['fric'], fric_load=FRIC[1] * U['fric'], brake_nm=J['brake'], cogging=[[*J['cog'], 1.]]), bus=dict(v=V, r_ohm=.05, c_f=470e-6))
    if who == 'moteus':
        c['so'] = bm.adapter(J['so']); t = N / TAU
        c['options'] = {'pwm_hz': 20000, 'servo.fet_junction_hot_start': 0, 'servo.timeout_mode': 10, 'servo.max_velocity': 1.5 * max(vmax, J['top']) * t, 'servo.max_voltage': 46, 'servo.default_accel_limit': J['accel'] * N / 14, 'servo.cooldown_cycles': 64,
                        'servo.fault_position_error': J['pos'] * N / 14, 'servo.fault_velocity_error': J['vel'] * N / 14, 'motor.inductance_d_H': J['ld'] * (1 + U['config']['l_err'])}
        c['watch_s'] = 200e-6
    else: c['so'] = bm.adapter('reve_heavy'); c['board'] = {'shunt_ohm': J['reve_shunt']}; c['watch_s'] = 150e-6
    c.update(check_speed=2.5 * vmax * N, check_emf=NEW['volts'] / psi, check_emf_fast=NEW['fast'], check_sum_a=NEW['sum'], old_emf=OLD['emf'], old_sum_a=OLD['sum'] * J['i_max'], check_shorts=1, check_volts=V + 8, check_r_tol=.25, check_r_mid=1.2, check_dead_v=1 + U['dead_v'] / (dead * pwm * V), check_own_shorts=1, check_dry=int(not act))
    return c


def case(kind, who, u, plan, dur, *, act=True, dry=False, faults=(), sup=None, hz=250):
    """act: our checks in the drive are live. dry: nobody outside the drive's own program stops anything, and every check writes down when it would have."""
    Z = KINDS[kind]; A = {k: list(v) for k, v in Z['links'].items()}; n = len(Z['joints']); real = dict(A, m=[a * b for a, b in zip(A['m'], u['mass'])], c=[a * b for a, b in zip(A['c'], u['com'])], tip=Z['payload'] * u['payload']); U = u['joints']
    h = dict(hz=hz, home_err_rad=u['home'], plan=plan, fric_fixed_nm=[.8 * FRIC[0] * x['fric'] * x['cal'][0] for x in U], fric_load=[.8 * FRIC[1] * x['fric'] * x['cal'][1] for x in U], **G.link(hz, n))
    s = dict(on=1, encoders=[x['sup'] for x in U], gate_s=2e-6 if who == 'reve' else 61e-6, volts=V + 30, loss=1e-4, arrangement=5, graded=1, vote=1, rules=G.ARR['f']['rules'], silent_n=12, host_s=.10, coast_s=.05, fault_wire_s=5e-6, cross=Z['cross'], law=Z['law'], over=Z['over'],
             track=[.08, .10, .12][:n], fast=[1.5, 2., 2.5][:n], law_kp=[J['kp'] for J in Z['joints']], law_kd=[J['kd'] for J in Z['joints']], twist=[1 / (K * x['k_said']) for x in U], tmax=[J['kt'] * J['i_max'] * N for J in Z['joints']])
    if dry: s['watch_only'] = 1
    s.update(sup or {})
    return dict(seed=u['seed'], duration_s=dur, joints=[drive(J, who, x, vm, act and not dry, dry) for J, x, vm in zip(Z['joints'], U, Z['vmax'])], links=real, model=dict(A, tip=Z['payload']), bus=dict(v=V, r_ohm=.03, c_f=Z['cb'], clamp_on_v=V + 3, clamp_off_v=V + 2, clamp_ohm=1.), host=h, supervisor=s, faults=list(faults))


def run(c, trace=2000, timeout=300, exe='arm'):
    c = copy.deepcopy(c); o = G.Out(); n = len(c['joints'])
    with tempfile.TemporaryDirectory(dir=WORK) as d:
        for i, j in enumerate(c['joints']): shutil.copy(j['so'], f'{d}/j{i}.so'); j['so'] = f'{d}/j{i}.so'      # the maker's code keeps its state in file-scope variables
        if trace: c['trace'] = dict(path=d + '/t.bin', hz=trace)
        Path(d, 'c.json').write_text(json.dumps(c)); p = sp.run([str(WORK / exe), d + '/c.json'], capture_output=True, text=True, timeout=timeout)
        if p.returncode: o.err = p.stderr.strip()[-300:] or f'signal {p.returncode}'; return o
        o.update(json.loads(p.stdout))
        if trace:
            a = np.fromfile(d + '/t.bin').reshape(-1, len(COLS) + n * len(JCOLS)); o.tr = {k: a[:, i] for i, k in enumerate(COLS)}
            for i, k in enumerate(JCOLS): o.tr[k] = a[:, len(COLS) + i::len(JCOLS)]
    return o


RULE = 'track fast over cross law silent drive sensor limit host wire'.split()
def save(name, d): RES.mkdir(exist_ok=True); t = RES / f'{name}.tmp'; t.write_text(json.dumps(d, indent=0, default=float) + '\n'); t.replace(RES / f'{name}.json')
def load(name): return json.loads((RES / f'{name}.json').read_text())
