"""One simulated arm, several ways to drive it. SPDX-License-Identifier: MIT

OUR SIMULATION. Inside the moteus rows the maker's own control code runs, one separate copy per joint.
Inside the Revision E rows the project's pinned current loop runs, with our joint stiffness law around it.
"""
import copy, json, math, os, shutil, subprocess as sp, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from independent.commercial.bench import bm
from independent.commercial.studies.fleet import bus as fleet
HERE = Path(__file__).resolve().parent; WORK = bm.TOP / 'data/raw/capstone'; EXE = WORK / 'arm'
COLS = 't x y vx vy xp yp F vbus s Fp'.split(); JCOLS = 'q qd qref qplan tau iq qm vdrive'.split()
V = 36.
# Upper arm, forearm, hand. Masses include the next joint's actuator. ESTIMATES for a small arm of 0.75 m reach.
ARM = dict(l=[.35, .30, .10], m=[2.1, 1.2, .3], c=[.225, .20, .05], i=[.025, .012, .0008])
# Motors and gear friction: studies/faults/joints.py ('heavy' and 'arm'). Stiffness: project value at the shoulder
# (21,762 N.m/rad, near one measured robot ankle), scaled guesses below it. brake = 2.2 x the largest static load, our choice.
JOINTS = [
    dict(name='shoulder', r=.039, rds=.005, l=16e-6, kt=.08, ratio=8, jm=3.125e-4, k=21762., i_max=60., brake=45., cog=.02, so='libmoteus_x1', dead=875e-9, span=330., cell=.16, shunt=.0005, v_mot=9.),
    dict(name='elbow', r=.094, rds=.006, l=1e-4, kt=.05, ratio=8, jm=5.6e-5, k=5440., i_max=30., brake=16., cog=.01, so='libmoteus_n1', dead=118e-9, span=330., cell=.049, shunt=.0005, v_mot=9.),
    dict(name='wrist', r=.094, rds=.006, l=1e-4, kt=.05, ratio=8, jm=5.6e-5, k=1614., i_max=20., brake=3., cog=.01, so='libmoteus', dead=231e-9, span=82.5, cell=.025, shunt=.002, v_mot=9.)]
FRIC = (.4057, .0965); LASH = .00576
GAIN = dict(k=[900., 400., 60.], d=[12., 3., .8])                       # output side, N.m/rad and N.m.s/rad; scaled per drive by tune.py
STAGE = {'libmoteus_x1': 'moteus_x1', 'libmoteus_n1': 'moteus_n1', 'libmoteus': 'moteus_c1'}


_built = []
def build():
    if _built: return EXE
    WORK.mkdir(parents=True, exist_ok=True); src = [HERE / f for f in ('arm.cpp', 'arm.hpp', 'joint.hpp')] + [bm.HERE / f for f in ('plant.hpp', 'json.hpp', 'bm_api.h', 'bm_ext.h')]
    if not EXE.exists() or EXE.stat().st_mtime < max(p.stat().st_mtime for p in src):
        t = WORK / f'arm.{os.getpid()}.tmp'; sp.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-Wall', '-Wextra', '-Werror', '-Wno-misleading-indentation', str(HERE / 'arm.cpp'), '-o', str(t), '-ldl'], check=True); t.rename(EXE)
    _built.append(1); return EXE


_link = {}
def link(hz, adapter='mjcanfd', seed=1):
    """Frame arrival times of the fleet study's bus model: three drives on one CAN FD bus."""
    key = (hz, adapter, seed)
    if key not in _link:
        r = fleet.simulate(3, 1, hz, 'sync', adapter, payload='full', board='n1', cycles=700, seed=seed)
        _link[key] = dict(effect_us=np.round(r['effect'][5:-5], 1).tolist(), snapshot_us=np.round(r['snapshot'][5:-5], 1).tolist(), back_us=np.round(r['back'][5:-5], 1).tolist(), effect_typical_us=np.median(r['effect'][5:-5], axis=0).tolist())
    return _link[key]


def unit(stream, i):
    """Hidden differences of one arm. Sizes are our estimates: friction 50-150 %, play 30-150 %, gear stiffness 50-150 %, link mass 3 % sd."""
    g = np.random.default_rng([bm.SEEDS[stream], i, 991]); u = dict(joints=[], mass=(1 + .03 * g.standard_normal(3)).tolist(), com=(1 + .02 * g.standard_normal(3)).tolist(), payload=float(1 + .05 * g.standard_normal()), home=float(1e-3 * g.standard_normal()), seed=int(g.integers(1, 2**30)))
    for j, J in enumerate(JOINTS):
        d = {k: bm.device(stream, 3 * i + j, s) for k, s in (('moteus', J['span']), ('reve', 200. * .0005 / J['shunt']))}
        u['joints'].append(dict(dev=d, fric=float(g.uniform(.5, 1.5)), lash=float(g.uniform(.3, 1.5)), k=float(g.uniform(.5, 1.5)), cell=float(g.standard_normal()) * J['cell'] / 1.96, cal=(1 + .15 * g.standard_normal(2)).tolist(), ph=float(g.uniform(-3, 3)),
                                sup=dict(cpr=16384, noise_rad=1e-4, mount_rad=float(g.uniform(-3, 3)), ecc=[[1, .0015, float(g.uniform(-3, 3))], [2, .0007, float(g.uniform(-3, 3))]])))
    return u


def nominal():
    d = {k: {'motor': {'theta_e0_rad': .7}, 'bridge': {}, 'sense': {'cal_samples': 64}, 'encoder': {}, 'config': {}, 'seed': 1} for k in ('moteus', 'reve')}
    return dict(joints=[dict(dev=d, fric=1., lash=1., k=1., cell=0., cal=[1, 1], ph=0., sup=dict(cpr=16384)) for _ in JOINTS], mass=[1] * 3, com=[1] * 3, payload=1., home=0., seed=1)


# Drive safety settings: position error in motor turns, speed error in turns/s (tune.py). Supervisor windows in rad and rad/s at the output.
DRIVE_LIMIT = [(.12, 9.), (.12, 9.), (.20, 12.)]
WINDOW = dict(pos_rad=[.05, .05, .08], vel_rad_s=[1.5, 1.5, 2.5], over_rad_s=[6., 9., 12.])
SCALE = {'moteus': (1., 1.), 'reve': (1., 1.), 'ideal': (1., 1.)}


def settings():
    """Gains, supervisor windows and contact thresholds found on development units (study.py tune, window)."""
    for name in ('tune', 'press', 'window'):
        p = HERE / 'results' / f'{name}.json'
        if not p.exists(): continue
        d = json.loads(p.read_text())
        if name == 'tune': SCALE.update({k: tuple(v) for k, v in d['chosen'].items()})
        elif name == 'press': PRESS.update(d['chosen'])
        else: WINDOW.update(d['window']); CONTACT.update(d['contact'])


PRESS = {k: dict(ki=8., comp=1.) for k in ('ideal', 'moteus', 'reve')}
CONTACT = {}
def drive(j, who, u, *, setup=True, scale=None, node=False):
    """who: moteus, reve or ideal. setup=False: safety settings as the maker ships them."""
    J, U = JOINTS[j], u['joints'][j]; dev = copy.deepcopy(U['dev']['reve' if who == 'reve' else 'moteus']); dev.pop('seed', None); ks, ds = scale or SCALE[who]
    N = J['ratio']; k, d = GAIN['k'][j] * ks, GAIN['d'][j] * ds; kg = J['k'] * U['k']; jl = 1 / (1 / .1 + 1 / (J['jm'] * N * N))
    c = dict(kind=who, i_max_a=J['i_max'], kp=k / N**2, kd=d / N**2, timeout_s=.02 if setup else .1, fv_hz=200.,
             motor=dict(pole_pairs=7, r_ohm=J['r'], l_h=J['l'], kt_nm_a=J['kt'], **dev['motor']), bridge=dict(rds_ohm=J['rds'], **dev['bridge']), sense=dev['sense'], encoder=dict(cpr=16384, **dev['encoder']), config=dict(dev['config']),
             mech=dict(rotor_j=J['jm'], ratio=N, k_nm_rad=kg, d_nm_s_rad=2 * .05 * math.sqrt(kg * jl), backlash_rad=LASH * U['lash'], fric_fixed_nm=FRIC[0] * U['fric'], fric_load=FRIC[1] * U['fric'], brake_nm=J['brake'], cogging=[[42, J['cog'], U['ph']]]),
             bus=dict(v=V, r_ohm=.05, c_f=470e-6))
    if who == 'moteus':
        c['so'] = bm.adapter(J['so']); c['bridge']['deadtime_s'] = J['dead']; c['config']['current_bw_hz'] = 1100.
        o = {'servo.fet_junction_hot_start': 0}
        if setup: o.update({'servo.timeout_mode': 10, 'servo.fault_position_error': DRIVE_LIMIT[j][0], 'servo.fault_velocity_error': DRIVE_LIMIT[j][1], 'servo.max_current_A': J['i_max'], 'servo.max_voltage': V + 10})
        c['options'] = o
        if node: c['bridge'].update(bm.stage(STAGE[J['so']])['bridge'])
    elif who == 'reve':
        c['so'] = bm.adapter('reve_heavy'); c['bridge']['deadtime_s'] = 100e-9; c['board'] = {'shunt_ohm': J['shunt']}; c['config']['current_bw_hz'] = 1100.; c['watch_s'] = 150e-6
        if node: c['bridge'].update(bm.stage('reve_held')['bridge'])
    return c


HOME = [.40, .05, 0.]
def case(who, u, plan, dur, *, hz=500, adapter='mjcanfd', payload=0., calibrated=True, cells=False, sup=True, setup=True, faults=(), wall=None, host=None, scale=None, node=False, gear=None, sup_more=None, clamp=True, dry=False, notice=False):
    A = {k: list(v) for k, v in ARM.items()}; real = dict(A, m=[a * b for a, b in zip(A['m'], u['mass'])], c=[a * b for a, b in zip(A['c'], u['com'])], tip=payload * u['payload'])
    js = [drive(j, who, u, setup=setup, scale=scale, node=node) for j in range(3)]
    if gear:
        for c in js: c['mech'].update(gear)
    h = dict(hz=hz, home_err_rad=u['home'], plan=dict(start=HOME, **plan), **link(hz, adapter))
    if calibrated: h.update(fric_fixed_nm=[.8 * FRIC[0] * x['fric'] * x['cal'][0] for x in u['joints']], fric_load=[.8 * FRIC[1] * x['fric'] * x['cal'][1] for x in u['joints']])   # studies/commission had no confirmation results yet: fitted friction assumed within 15 % (1 sd), and 80 % of it applied
    h['cell_bias_nm'] = [x['cell'] for x in u['joints']]
    if cells:
        h.update(cells=1, cell_ki=PRESS[who]['ki'])
        if 'force' in plan:
            for a in ('fric_fixed_nm', 'fric_load'): h[a] = [x * PRESS[who]['comp'] for x in h.get(a, [0, 0, 0])]
    if notice: h['contact_nm' if cells else 'contact_pos_rad'] = CONTACT['cell_nm' if cells else 'pos_rad']
    h.update(host or {})
    s = dict(on=int(sup), encoders=[x['sup'] for x in u['joints']], gate_s=2e-6 if who == 'reve' else 20e-6, bus_v=46., **WINDOW); s.update(sup_more or {}); s['watch_only'] = int(dry)
    b = dict(v=V, r_ohm=.03, c_f=1e-3); b.update(dict(clamp_on_v=41., clamp_off_v=39., clamp_ohm=1.5) if clamp else {})
    c = dict(seed=u['seed'], duration_s=dur, joints=js, links=real, model=dict(A, tip=payload), bus=b, host=h, supervisor=s, faults=list(faults))
    if wall: c['wall'] = wall
    return c


class Out(dict):
    tr = None; err = ''


def run(c, trace=True, timeout=300):
    build(); c = copy.deepcopy(c); o = Out()
    with tempfile.TemporaryDirectory(dir=WORK) as d:
        for i, j in enumerate(c['joints']):                              # one file per joint: the maker's code keeps its state in file-scope variables
            if j.get('so'): shutil.copy(j['so'], f'{d}/j{i}.so'); j['so'] = f'{d}/j{i}.so'
        if trace: c['trace'] = dict(path=d + '/t.bin', hz=trace if trace is not True else 4000)
        Path(d, 'c.json').write_text(json.dumps(c)); p = sp.run([str(EXE), d + '/c.json'], capture_output=True, text=True, timeout=timeout)
        if p.returncode: o.err = p.stderr.strip()[-300:] or f'signal {p.returncode}'; return o
        o.update(json.loads(p.stdout))
        if trace:
            n = len(c['joints']); a = np.fromfile(d + '/t.bin').reshape(-1, len(COLS) + n * len(JCOLS)); o.tr = {k: a[:, i] for i, k in enumerate(COLS)}
            for i, k in enumerate(JCOLS): o.tr[k] = a[:, len(COLS) + i::len(JCOLS)]
    return o


def many(cases, f=lambda c, r: r, trace=True):
    build(); w = int(os.environ.get('OMP_NUM_THREADS', 1))
    with ThreadPoolExecutor(w) as ex: return list(ex.map(lambda c: f(c, run(c, trace)), cases))
