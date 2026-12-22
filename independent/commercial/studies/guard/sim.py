"""Every arrangement against the drive makers' real control code, on one heavy joint and a three-joint arm. SPDX-License-Identifier: MIT

OUR SIMULATION. moteus rows run the maker's control code, one copy per joint; Revision E rows run the project's pinned loop (b4a9646) with our joint
law around it. Adapted from studies/watcher/sim.py (snapshot 2026-12-22 06:57:48 UTC, snap/SHA256SUMS). Machines and motions are the same.
"""
import copy, json, math, os, shutil, subprocess as sp, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from independent.commercial.bench import bm
from independent.commercial.studies.fleet import bus as fleet
HERE = Path(__file__).resolve().parent; WORK = bm.TOP / 'build/guard'; RES = HERE / 'results'
COLS = 't x y vx vy xp yp F vbus s Fp'.split(); JCOLS = 'q qd qref qplan tau iq qm vdrive'.split()
M = dict(r=.039, rds=.005, l=16e-6, kt=.08, ratio=8, jm=3.1e-4, k=21762., i_max=60., cog=.02, so='libmoteus_x1', dead=875e-9, span=330., shunt=.0005)
S_ = dict(r=.094, rds=.006, l=1e-4, kt=.05, ratio=8, jm=5.6e-5, i_max=30., cog=.01, so='libmoteus_n1', dead=118e-9, span=330., shunt=.0005)
KINDS = {
    'arm': dict(v=36., links=dict(l=[.35, .30, .10], m=[2.1, 1.2, .3], c=[.225, .20, .05], i=[.025, .012, .0008]), cb=1e-3, vmax=[5, 7, 6],
                joints=[dict(M, brake=45., kp=540., kd=14.4), dict(S_, k=5440., brake=16., kp=240., kd=3.6), dict(S_, k=1614., i_max=20., brake=3., kp=36., kd=.96, so='libmoteus', dead=231e-9, span=82.5, shunt=.002)]),
    'heavy': dict(v=42., links=dict(l=[.4], m=[17.6], c=[.1], i=[.024]), cb=1.7e-3, vmax=[6.5], joints=[dict(M, brake=37.8, kp=400., kd=13.)])}
FRIC = (.4057, .0965); LASH = .00576; BUS = {250: 6, 500: 4}
WHY = 'ok track fast over cross law silent drive sensor limit host wire'.split(); bit = lambda *k: sum(1 << WHY.index(x) for x in k)
# Arrangements. a: the watcher program with calm_s and settle_s, everything else its own. The rest: guard.c with these rules.
ARR = {'a': dict(arrangement=1, calm_s=.30, settle_s=.15), 'b': dict(arrangement=2, graded=1, rules=bit('silent', 'drive', 'wire')), 'c': dict(arrangement=3, graded=0, rules=bit('silent', 'drive', 'cross', 'sensor')),
       'd': dict(arrangement=4, graded=1, rules=bit('silent', 'drive', 'cross', 'sensor', 'law', 'track', 'fast', 'over', 'host')), 'f': dict(arrangement=5, graded=1, vote=1, rules=bit('silent', 'drive', 'cross', 'sensor', 'law', 'wire', 'over', 'host'))}
ARR['e'] = ARR['f']                                  # the same card program; the drive differs
ACCEL = 2000.                                        # motor turns/s2 with which a drive that lost its orders stops. The factory's 50 lets this joint coast on for 0.2 s
INDRIVE = 'bfe'                                      # drives with our checks and a fault wire. moteus also gets the watchdog; Revision E has its own
LIM = {'arm': dict(track=[.08, .10, .12], fast=[1.2, 2., 2.5], over=[9., 11., 11.], cross=[.017, .018, .021], law=[8., 4., 1.5]), 'heavy': dict(track=[.10], fast=[1.5], over=[10.], cross=[.020], law=[8.])}
WIDE = {'arm': dict(over=[12., 15., 15.]), 'heavy': dict(over=[13.])}      # f and e: speed only as a last-resort pause
# r_mid, r_tol: the winding is assumed 1.2 times its cold set-up resistance, and the room grows with current by a quarter of that. So -10 % to +50 % passes: copper is 39 % up at 100 K. dead: the check allows for the dead time the board is known to have
CHECK = {'emf': 150., 'sum': .15, 'r_tol': .25, 'r_mid': 1.2, 'dead': 1.}                # winding-voltage gap, electrical rad/s (3.5 rad/s at the joint); three-current sum, share of the drive's peak


_link = {}
def link(hz, n, seed=1):
    if (hz, n) not in _link:
        f = WORK / f'link{hz}_{n}.json'
        if not f.exists():
            r = fleet.simulate(BUS[hz], 1, hz, 'sync', 'mjcanfd', payload='compact', board='n1', cycles=700, seed=seed); z = {k: r[k][5:-5, -n:] for k in ('effect', 'snapshot', 'back')}
            t = f.with_suffix(f'.{os.getpid()}'); t.write_text(json.dumps(dict(effect_us=z['effect'].round(1).tolist(), snapshot_us=z['snapshot'].round(1).tolist(), back_us=z['back'].round(1).tolist(), effect_typical_us=np.median(z['effect'], 0).tolist(), snapshot_typical_us=np.median(z['snapshot'], 0).tolist()))); t.replace(f)
        _link[hz, n] = json.loads(f.read_text())
    return _link[hz, n]


def unit(stream, i, kind='arm'):
    """Hidden differences of one machine, as in studies/watcher. ESTIMATES. Machine numbers from 5000 up are used by no earlier study."""
    n = len(KINDS[kind]['joints']); i += 5000
    g = np.random.default_rng([bm.SEEDS[stream], i, 4242]); u = dict(joints=[], mass=(1 + .03 * g.standard_normal(n)).tolist(), com=(1 + .02 * g.standard_normal(n)).tolist(), payload=float(1 + .05 * g.standard_normal()), home=float(1e-3 * g.standard_normal()), seed=int(g.integers(1, 2**30)))
    for j, J in enumerate(KINDS[kind]['joints']):
        u['joints'].append(dict(dev={k: bm.device(stream, 1000 + 3 * i + j, s) for k, s in (('moteus', J['span']), ('reve', 200. * .0005 / J['shunt']))}, fric=float(g.uniform(.5, 1.5)), lash=float(g.uniform(.3, 1.5)), k=float(g.uniform(.5, 1.5)), cal=(1 + .15 * g.standard_normal(2)).tolist(), ph=float(g.uniform(-3, 3)),
                                sup=dict(cpr=16384, noise_rad=1e-4, mount_rad=float(g.uniform(-3, 3)), ecc=[[1, .0015, float(g.uniform(-3, 3))], [2, .0007, float(g.uniform(-3, 3))]])))
    return u


def drive(J, who, U, v, vmax, checks, watchdog):
    chk = dict(check_speed=2.5 * vmax * J['ratio'], check_emf=checks['emf'], check_sum_a=checks['sum'] * J['i_max'], check_shorts=1, check_volts=v + 8, check_r_tol=checks.get('r_tol', 0.), check_r_mid=checks.get('r_mid', 1.), check_dead_v=checks.get('dead', 0.), check_own_shorts=1) if checks else {}
    dev = copy.deepcopy(U['dev']['reve' if who == 'reve' else 'moteus']); dev.pop('seed', None); N = J['ratio']; kg = J['k'] * U['k']; jl = 1 / (1 / .1 + 1 / (J['jm'] * N * N))
    c = dict(kind=who, i_max_a=J['i_max'], kp=J['kp'] / N**2, kd=J['kd'] / N**2, timeout_s=.02, fv_hz=200., motor=dict(pole_pairs=7, r_ohm=J['r'], l_h=J['l'], kt_nm_a=J['kt'], **dev['motor']), bridge=dict(rds_ohm=J['rds'], **dev['bridge']), sense=dev['sense'], encoder=dict(cpr=16384, **dev['encoder']), config=dict(dev['config']),
             mech=dict(rotor_j=J['jm'], ratio=N, k_nm_rad=kg, d_nm_s_rad=2 * .05 * math.sqrt(kg * jl), backlash_rad=LASH * U['lash'], fric_fixed_nm=FRIC[0] * U['fric'], fric_load=FRIC[1] * U['fric'], brake_nm=J['brake'], cogging=[[42, J['cog'], U['ph']]]), bus=dict(v=v, r_ohm=.05, c_f=470e-6))
    c['config']['current_bw_hz'] = 1100.
    if who == 'moteus':
        c['so'] = bm.adapter(J['so']); c['bridge']['deadtime_s'] = J['dead']
        c['options'] = {'servo.fet_junction_hot_start': 0, 'servo.timeout_mode': 10, 'servo.max_current_A': J['i_max'], 'servo.max_voltage': v + 10, 'servo.default_accel_limit': ACCEL}
        if watchdog: c['watch_s'] = 200e-6           # studies/watchdog: longest time to all-off after a program freeze, emulated firmware
    else: c['so'] = bm.adapter('reve_heavy'); c['bridge']['deadtime_s'] = 100e-9; c['board'] = {'shunt_ohm': J['shunt']}; c['watch_s'] = 150e-6
    c.update(chk); return c


def case(kind, who, arr, u, plan, dur, *, hz=250, payload=0., faults=(), sup=None, host=None, loss=1e-4, push=None, checks=None, armed=True):
    Z = KINDS[kind]; A = {k: list(v) for k, v in Z['links'].items()}; n = len(Z['joints']); real = dict(A, m=[a * b for a, b in zip(A['m'], u['mass'])], c=[a * b for a, b in zip(A['c'], u['com'])], tip=payload * u['payload'])
    own = arr in INDRIVE; js = [drive(J, who, U, Z['v'], vm, checks if checks else CHECK if own else None, own and who == 'moteus') for J, U, vm in zip(Z['joints'], u['joints'], Z['vmax'])]
    h = dict(hz=hz, home_err_rad=u['home'], plan=plan, fric_fixed_nm=[.8 * FRIC[0] * x['fric'] * x['cal'][0] for x in u['joints']], fric_load=[.8 * FRIC[1] * x['fric'] * x['cal'][1] for x in u['joints']], **link(hz, n)); h.update(host or {})
    L = LIM[kind]; s = dict(on=1, encoders=[x['sup'] for x in u['joints']], gate_s=2e-6 if who == 'reve' else 61e-6, volts=Z['v'] + 30, loss=loss, silent_n=3 if hz == 250 else 4, **ARR[arr])
    if armed: s.update({k: L[k] for k in ('track', 'fast', 'over', 'cross')}, law=L['law'])
    if arr in 'bfe' and armed: s['silent_n'] = 12
    if arr in 'fe' and armed: s.update(over=WIDE[kind]['over'], host_s=.10)
    if not armed: s.update(watch_only=1, on=0, silent_n=99, host_s=9)
    s.update(law_kp=[J['kp'] for J in Z['joints']], law_kd=[J['kd'] for J in Z['joints']], twist=[1 / J['k'] for J in Z['joints']], tmax=[J['kt'] * J['i_max'] * 8 for J in Z['joints']])
    if own or who == 'reve': s['fault_wire_s'] = 5e-6
    if arr not in 'bef': s.pop('fault_wire_s', None)
    s.update(sup or {})
    if n == 1: s = {k: v[:1] if isinstance(v, list) else v for k, v in s.items()}
    return dict(seed=u['seed'], duration_s=dur, joints=js, links=real, model=dict(A, tip=payload), bus=dict(v=Z['v'], r_ohm=.03, c_f=Z['cb'], clamp_on_v=Z['v'] + 5, clamp_off_v=Z['v'] + 3, clamp_ohm=1.5), host=h, supervisor=s, faults=list(faults), **(dict(push=push) if push else {}))


class Out(dict): tr = None; err = ''


def run(c, trace=2000, timeout=300):
    c = copy.deepcopy(c); o = Out()
    with tempfile.TemporaryDirectory(dir=WORK) as d:
        for i, j in enumerate(c['joints']):                              # one file per joint: the maker's code keeps its state in file-scope variables
            shutil.copy(j['so'], f'{d}/j{i}.so'); j['so'] = f'{d}/j{i}.so'
        if trace: c['trace'] = dict(path=d + '/t.bin', hz=trace)
        Path(d, 'c.json').write_text(json.dumps(c)); p = sp.run([str(WORK / 'arm'), d + '/c.json'], capture_output=True, text=True, timeout=timeout)
        if p.returncode: o.err = p.stderr.strip()[-300:] or f'signal {p.returncode}'; return o
        o.update(json.loads(p.stdout))
        if trace:
            n = len(c['joints']); a = np.fromfile(d + '/t.bin').reshape(-1, len(COLS) + n * len(JCOLS)); o.tr = {k: a[:, i] for i, k in enumerate(COLS)}
            for i, k in enumerate(JCOLS): o.tr[k] = a[:, len(COLS) + i::len(JCOLS)]
    return o


HOME, B, C_, LOW = [.40, .05, 0.], [.60, .35, 0.], [.62, -.15, 0.], [.45, .20, 0.]
PLANS = {
    'arm': {'lift': dict(start=HOME, moves=[dict(t=.2, dur=.38, to=B)]), 'lower': dict(start=B, moves=[dict(t=.2, dur=.45, to=C_)]), 'hold': dict(start=B, moves=[dict(t=.2, dur=.1, to=B)])},
    'heavy': {'lift': dict(joint_space=1, start=[-.5], moves=[dict(t=.2, dur=.3, to=[.5])]), 'lower': dict(joint_space=1, start=[.5], moves=[dict(t=.2, dur=.3, to=[-.5])]), 'hold': dict(joint_space=1, start=[0.], moves=[dict(t=.2, dur=.1, to=[0.])])}}


def save(name, d): RES.mkdir(exist_ok=True); p = RES / f'{name}.json'; t = p.with_suffix(f'.{os.getpid()}'); t.write_text(json.dumps(d, indent=0, default=float) + '\n'); t.replace(p)
def load(name): return json.loads((RES / f'{name}.json').read_text())
