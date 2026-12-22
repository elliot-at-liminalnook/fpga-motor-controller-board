"""The real supervisor program against real drive code, on one heavy joint and on the three-joint arm. SPDX-License-Identifier: MIT

OUR SIMULATION. The maker's own control code runs inside the moteus rows, one copy per joint. Revision E rows run the project's pinned current
loop (b4a9646) with our joint stiffness law around it. Adapted from studies/capstone/sim.py; numbers copied so later edits there change nothing here.
"""
import copy, json, math, os, shutil, subprocess as sp, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from independent.commercial.bench import bm
from independent.commercial.studies.fleet import bus as fleet
HERE = Path(__file__).resolve().parent; WORK = bm.TOP / 'build/watcher'; RES = HERE / 'results'
COLS = 't x y vx vy xp yp F vbus s Fp'.split(); JCOLS = 'q qd qref qplan tau iq qm vdrive'.split()
M = dict(r=.039, rds=.005, l=16e-6, kt=.08, ratio=8, jm=3.1e-4, k=21762., i_max=60., cog=.02, so='libmoteus_x1', dead=875e-9, span=330., shunt=.0005)
S_ = dict(r=.094, rds=.006, l=1e-4, kt=.05, ratio=8, jm=5.6e-5, i_max=30., cog=.01, so='libmoteus_n1', dead=118e-9, span=330., shunt=.0005)
# gains are capstone's chosen ones (0.6 and 1.2 times its nominal). limit: moteus fault_position_error (motor turns), fault_velocity_error (turns/s)
KINDS = {
    'arm': dict(v=36., links=dict(l=[.35, .30, .10], m=[2.1, 1.2, .3], c=[.225, .20, .05], i=[.025, .012, .0008]), cb=1e-3,
                joints=[dict(M, brake=45., kp=540., kd=14.4, limit=(.12, 9.)), dict(S_, k=5440., brake=16., kp=240., kd=3.6, limit=(.12, 9.)), dict(S_, k=1614., i_max=20., brake=3., kp=36., kd=.96, limit=(.20, 12.), so='libmoteus', dead=231e-9, span=82.5, shunt=.002)]),
    # PROTECTION.md's heavy leg joint: 17.3 N.m when level, 0.2 kg.m2 of load, 42 V, 37.8 N.m brake
    'heavy': dict(v=42., links=dict(l=[.4], m=[17.6], c=[.1], i=[.024]), cb=1.7e-3, joints=[dict(M, brake=37.8, kp=400., kd=13., limit=(.25, 9.))])}
FRIC = (.4057, .0965); LASH = .00576
BUS = {250: 6, 500: 4, 1000: 2}      # drives sharing one USB bus at each rate, FLEET.md

_exe = {}
def compile_(name):
    """Build arm or life. Always rebuilt when any source is newer."""
    if name in _exe: return _exe[name]
    WORK.mkdir(parents=True, exist_ok=True); exe = WORK / name; src = [HERE / f for f in ('watcher.c', 'watcher.h', 'arm.hpp', 'joint.hpp', f'{name}.cpp')] + [bm.HERE / f for f in ('plant.hpp', 'json.hpp', 'bm_api.h', 'bm_ext.h')]
    if not exe.exists() or exe.stat().st_mtime < max(p.stat().st_mtime for p in src):
        t = WORK / f'{name}.{os.getpid()}'; o = f'{t}.o'; sp.run(['gcc', '-std=c99', '-O2', '-Wall', '-Wextra', '-Werror', '-Wconversion', '-Wno-sign-conversion', '-c', str(HERE / 'watcher.c'), '-o', o], check=True)
        sp.run(['g++', '-std=c++17', *(['-O2', '-ffp-contract=off', '-Wno-stringop-overflow'] if name == 'arm' else ['-O3', '-march=native', '-ffast-math', '-fno-finite-math-only']), str(HERE / f'{name}.cpp'), o, '-o', str(t), '-ldl'], check=True); os.replace(t, exe); os.unlink(o)
    _exe[name] = exe; return exe


_link = {}
def link(hz, n, seed=1):
    """Message times from the fleet study's bus model, with as many drives on the bus as FLEET.md allows. The last n of them are ours."""
    if (hz, n) not in _link:
        r = fleet.simulate(BUS[hz], 1, hz, 'sync', 'mjcanfd', payload='compact', board='n1', cycles=700, seed=seed); z = {k: r[k][5:-5, -n:] for k in ('effect', 'snapshot', 'back')} if BUS[hz] >= n else {k: np.repeat(r[k][5:-5, -1:], n, 1) for k in ('effect', 'snapshot', 'back')}
        _link[hz, n] = dict(effect_us=z['effect'].round(1).tolist(), snapshot_us=z['snapshot'].round(1).tolist(), back_us=z['back'].round(1).tolist(), effect_typical_us=np.median(z['effect'], 0).tolist(), snapshot_typical_us=np.median(z['snapshot'], 0).tolist())
    return _link[hz, n]


def unit(stream, i, kind='arm'):
    """Hidden differences of one machine: friction and gear stiffness 50-150 %, play 30-150 %, masses 3 % (1 sd). ESTIMATES. i None: nominal."""
    n = len(KINDS[kind]['joints'])
    if i is None:
        d = {'motor': {'theta_e0_rad': .7}, 'bridge': {}, 'sense': {'cal_samples': 64}, 'encoder': {}, 'config': {}}; return dict(joints=[dict(dev=dict(moteus=d, reve=d), fric=1., lash=1., k=1., cal=[1, 1], ph=0., sup=dict(cpr=16384)) for _ in range(n)], mass=[1] * n, com=[1] * n, payload=1., home=0., seed=1)
    g = np.random.default_rng([bm.SEEDS[stream], i, 4242]); u = dict(joints=[], mass=(1 + .03 * g.standard_normal(n)).tolist(), com=(1 + .02 * g.standard_normal(n)).tolist(), payload=float(1 + .05 * g.standard_normal()), home=float(1e-3 * g.standard_normal()), seed=int(g.integers(1, 2**30)))
    for j, J in enumerate(KINDS[kind]['joints']):
        u['joints'].append(dict(dev={k: bm.device(stream, 1000 + 3 * i + j, s) for k, s in (('moteus', J['span']), ('reve', 200. * .0005 / J['shunt']))}, fric=float(g.uniform(.5, 1.5)), lash=float(g.uniform(.3, 1.5)), k=float(g.uniform(.5, 1.5)), cal=(1 + .15 * g.standard_normal(2)).tolist(), ph=float(g.uniform(-3, 3)),
                                sup=dict(cpr=16384, noise_rad=1e-4, mount_rad=float(g.uniform(-3, 3)), ecc=[[1, .0015, float(g.uniform(-3, 3))], [2, .0007, float(g.uniform(-3, 3))]])))
    return u


LIMITS = {}                                      # filled from results/limits.json
def limits(kind):
    if not LIMITS: LIMITS.update(json.loads((RES / 'limits.json').read_text())['chosen'])
    return LIMITS[kind]


def drive(J, who, U, v, rotor=None, node=False):
    dev = copy.deepcopy(U['dev']['reve' if who == 'reve' else 'moteus']); dev.pop('seed', None); N = J['ratio']; kg = J['k'] * U['k']; jm = rotor or J['jm']; jl = 1 / (1 / .1 + 1 / (jm * N * N))
    c = dict(kind=who, i_max_a=J['i_max'], kp=J['kp'] / N**2, kd=J['kd'] / N**2, timeout_s=.02, fv_hz=200., motor=dict(pole_pairs=7, r_ohm=J['r'], l_h=J['l'], kt_nm_a=J['kt'], **dev['motor']), bridge=dict(rds_ohm=J['rds'], **dev['bridge']), sense=dev['sense'], encoder=dict(cpr=16384, **dev['encoder']), config=dict(dev['config']),
             mech=dict(rotor_j=jm, ratio=N, k_nm_rad=kg, d_nm_s_rad=2 * .05 * math.sqrt(kg * jl), backlash_rad=LASH * U['lash'], fric_fixed_nm=FRIC[0] * U['fric'], fric_load=FRIC[1] * U['fric'], brake_nm=J['brake'], cogging=[[42, J['cog'], U['ph']]]), bus=dict(v=v, r_ohm=.05, c_f=470e-6))
    c['config']['current_bw_hz'] = 1100.
    if who == 'moteus':
        c['so'] = bm.adapter(J['so']); c['bridge']['deadtime_s'] = J['dead']
        c['options'] = {'servo.fet_junction_hot_start': 0, 'servo.timeout_mode': 10, 'servo.fault_position_error': J['limit'][0], 'servo.fault_velocity_error': J['limit'][1], 'servo.max_current_A': J['i_max'], 'servo.max_voltage': v + 10}
    elif who == 'reve': c['so'] = bm.adapter('reve_heavy'); c['bridge']['deadtime_s'] = 100e-9; c['board'] = {'shunt_ohm': J['shunt']}; c['watch_s'] = 150e-6
    return c


def case(kind, who, u, plan, dur, *, hz=250, payload=0., faults=(), rotor=None, sup=None, host=None, loss=1e-4, own_limits=True, push=None):
    """rotor: inertia of the first joint's motor. sup: changes to the supervisor's settings. own_limits False: the drive's error limits are off."""
    Z = KINDS[kind]; A = {k: list(v) for k, v in Z['links'].items()}; n = len(Z['joints']); real = dict(A, m=[a * b for a, b in zip(A['m'], u['mass'])], c=[a * b for a, b in zip(A['c'], u['com'])], tip=payload * u['payload'])
    js = [drive(J, who, U, Z['v'], rotor if i == 0 else None) for i, (J, U) in enumerate(zip(Z['joints'], u['joints']))]
    if not own_limits and who == 'moteus':
        for j in js: j['options'].pop('servo.fault_position_error'); j['options'].pop('servo.fault_velocity_error')
    h = dict(hz=hz, home_err_rad=u['home'], plan=plan, fric_fixed_nm=[.8 * FRIC[0] * x['fric'] * x['cal'][0] for x in u['joints']], fric_load=[.8 * FRIC[1] * x['fric'] * x['cal'][1] for x in u['joints']], **link(hz, n)); h.update(host or {})
    L = limits(kind) if (sup or {}).get('on', 1) and not (sup or {}).get('watch_only') else {}
    s = dict(on=1, encoders=[x['sup'] for x in u['joints']], gate_s=2e-6 if who == 'reve' else 61e-6, volts=Z['v'] + 9, loss=loss, **{k: v for k, v in L.items() if k != 'silent_n'}); s['silent_n'] = L.get('silent_n', {}).get(str(hz), 99); s.update(sup or {})
    return dict(seed=u['seed'], duration_s=dur, joints=js, links=real, model=dict(A, tip=payload), bus=dict(v=Z['v'], r_ohm=.03, c_f=Z['cb'], clamp_on_v=Z['v'] + 5, clamp_off_v=Z['v'] + 3, clamp_ohm=1.5), host=h, supervisor=s, faults=list(faults), **(dict(push=push) if push else {}))


class Out(dict): tr = None; err = ''


def run(c, trace=2000, timeout=300):
    exe = compile_('arm'); c = copy.deepcopy(c); o = Out()
    with tempfile.TemporaryDirectory(dir=WORK) as d:
        for i, j in enumerate(c['joints']):                              # one file per joint: the maker's code keeps its state in file-scope variables
            if j.get('so'): shutil.copy(j['so'], f'{d}/j{i}.so'); j['so'] = f'{d}/j{i}.so'
        if trace: c['trace'] = dict(path=d + '/t.bin', hz=trace)
        Path(d, 'c.json').write_text(json.dumps(c)); p = sp.run([str(exe), d + '/c.json'], capture_output=True, text=True, timeout=timeout)
        if p.returncode: o.err = p.stderr.strip()[-300:] or f'signal {p.returncode}'; return o
        o.update(json.loads(p.stdout))
        if trace:
            n = len(c['joints']); a = np.fromfile(d + '/t.bin').reshape(-1, len(COLS) + n * len(JCOLS)); o.tr = {k: a[:, i] for i, k in enumerate(COLS)}
            for i, k in enumerate(JCOLS): o.tr[k] = a[:, len(COLS) + i::len(JCOLS)]
    return o


def many(cases, f=lambda c, r: r, trace=2000):
    compile_('arm'); w = int(os.environ.get('OMP_NUM_THREADS', 1))
    with ThreadPoolExecutor(w) as ex: return list(ex.map(lambda c: f(c, run(c, trace)), cases))


# ---- motions. B, LOW, C_ and the hard timings are capstone's
HOME, B, C_, LOW = [.40, .05, 0.], [.60, .35, 0.], [.62, -.15, 0.], [.45, .20, 0.]
PLANS = {
    'arm': {'lift': dict(start=HOME, moves=[dict(t=.2, dur=.38, to=B)]), 'lower': dict(start=B, moves=[dict(t=.2, dur=.45, to=C_)]), 'hold': dict(start=B, moves=[dict(t=.2, dur=.1, to=B)])},
    'heavy': {'lift': dict(joint_space=1, start=[-.5], moves=[dict(t=.2, dur=.3, to=[.5])]), 'lower': dict(joint_space=1, start=[.5], moves=[dict(t=.2, dur=.3, to=[-.5])]), 'hold': dict(joint_space=1, start=[0.], moves=[dict(t=.2, dur=.1, to=[0.])])}}


def save(name, d):
    RES.mkdir(exist_ok=True); p = RES / f'{name}.json'; t = p.with_suffix(f'.{os.getpid()}'); t.write_text(json.dumps(dict(label='our simulation; vendor control code executed in moteus rows, project code in Revision E rows', **d), indent=0, default=float) + '\n'); t.replace(p)


def load(name): return json.loads((RES / f'{name}.json').read_text())
