"""How often does each rule stop a healthy drive? Limits are tuned here, frozen, then scored once. SPDX-License-Identifier: MIT

    bin/light python3 -B -m independent.commercial.studies.weakout.stops bench STREAM FIRST COUNT WAY       from the repository root; run.sh has every line
    ... stops moves STREAM FIRST COUNT WAY

OUR SIMULATION, healthy machines only. Bench: one drive on a motor that turns at a set speed, full current reversed every few milliseconds, at once or over 4 ms; supply at half;
the maker's 100 Hz current loop; high speed; at the voltage limit; supply jumps of up to a third; field weakening. Reading noise 0.6, 4.7 or 9.4 codes (topics/SHOWDOWN.md's hopeful to pessimistic).
Moves: two random hard moves of the falling joint. A machine counts once, whatever it does.
"""
import json, math, subprocess as sp, sys, tempfile, os
import numpy as np
from independent.commercial.studies.weakout import joint as J
S, W, bm, WORK, HERE = J.S, J.W, J.S.bm, J.WORK, J.HERE
PLACES = ('', ', supply at half', ', factory current loop', ', high speed', ', voltage at its limit', ', supply jumps', ', field weakening'); WORKS = [a + b for a in ('eased', 'steps') for b in PLACES]
BOARD = {'x1': (('H', 'H-low', 'M83'), 60, 42, 330.), 'n1': (('small', 'mj5208'), 40, 36, 330.), 'c1': (('mj5208',), 20, 24, 82.5)}
WIDE = 'Revision E newest, monitor without the two current sums'; J.WAYS[WIDE] = (*J.WAYS['Revision E newest, monitor'][:3], {**J.WAYS['Revision E newest, monitor'][3], 'monitor_mask': 0xfff & ~(2 | 4)})      # RETURN and CURRENT off: they are what noise trips
RAW = False      # True: their monitor gets the sensor errors of our device model
SMALL = dict(pole_pairs=7, r_ohm=.094, l_h=1e-4, kt_nm_a=.05); SEED = 515


def rig():
    k = J.L.build(); exe = WORK / f'rig-{k}-{__import__("hashlib").sha256((HERE / "rig.cpp").read_bytes()).hexdigest()[:8]}'
    if not exe.exists(): t = f'{exe}.{os.getpid()}'; sp.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-I', str(J.L.D / 'src' / k), '-I', str(S.HERE), str(HERE / 'rig.cpp'), '-o', t, '-ldl'], check=True); os.replace(t, exe)
    return exe


def case(way, stream, i, work, board='x1', options=None):
    """One machine, one kind of work. Machine, noise, speed and orders depend on stream, i and work only, never on the drive."""
    who, lib, opt, joint = J.WAYS[way]; rev = who == 'reve'; motors, top, v, span = BOARD[board]; g = np.random.default_rng([bm.SEEDS[stream], i, SEED]); name = motors[i % len(motors)]; m = SMALL if name == 'small' else {k: bm.MOTORS[name].get(k, bm.MOTORS[name].get('lq_h')) for k in SMALL}
    noise = float(g.choice([.6, 4.7, 9.4])); bw = float(g.choice([500, 1100, 2000])); lerr = float(g.uniform(-.1, .25)); g = np.random.default_rng([bm.SEEDS[stream], i, SEED, WORKS.index(work)])
    if 'supply at half' in work: v *= .5
    base = v / math.sqrt(3) / (m['kt_nm_a'] / 1.5); share = g.uniform(.85, .98) if 'limit' in work else g.uniform(.6, .8) if 'high' in work else g.uniform(1.02, 1.15) if 'weakening' in work else g.uniform(0, .35)
    speed = min(share * base, 2 * math.pi * 1000 / m['pole_pairs']) * (-1 if g.random() < .5 else 1); t, orders, sign, end = .02, [], 1, .08
    while t < end:
        n = 40 if work.startswith('eased') else 1
        for k in range(1, n + 1): orders.append([round(t + 1e-4 * k, 7), float(sign * top * (2 * k / n - 1) * .99)])
        sign = -sign; t += g.uniform(.001, .006) + (.004 if n > 1 else 0)
    supply = [[float(x), float(v * g.uniform(2 / 3, 1.1))] for x in np.arange(.022, end, .004)] if 'jumps' in work else []
    d = bm.device(stream, 50000 + i, 200. if rev else span); d.pop('seed'); d['motor'].pop('theta0_rad', None); d['sense']['noise_codes'] = noise; joint.get('monitor') and not RAW and J.calibrated(d['sense']); d['config'].update(l_err=lerr, current_bw_hz=100. if 'factory' in work and not rev else 1100. if rev else bw)
    x = dict(kind=who, i_max_a=top, kp=0, kd=0, fv_hz=200., timeout_s=.02, watch_s=150e-6 if rev else 0, motor={**m, **d['motor']}, bridge=dict(rds_ohm=.005, deadtime_s=100e-9 if rev else {'x1': 875e-9, 'n1': 118e-9, 'c1': 231e-9}[board], **d['bridge']), sense=d['sense'], encoder=dict(cpr=16384, **d['encoder']), config=d['config'],
             **(dict(monitor_from_s=.012) if joint.get('monitor') else {}), mech=dict(rotor_j=1e6, ratio=1, k_nm_rad=1e-6), bus=dict(v=v, r_ohm=.02, c_f=1.5e-3), options={}, board={'shunt_ohm': .0005} if rev else {}, so=str(WORK / f'{lib or J.LIBS[board]}.so'), **joint)
    if not rev: x['options'] = {'servo.fet_junction_hot_start': 0, 'servo.max_voltage': 60, 'servo.max_current_A': top, **({'servo.fw.enable': 1} if 'weakening' in work else {}), **(J.options(board, opt) if options is None else {**J.CHECK2, **options})}
    return dict(seed=int(g.integers(1, 2**30)), duration_s=end, speed=float(speed), noise=noise, orders=orders, supply=supply, joint=x)


def run(c):
    exe = rig()
    with tempfile.NamedTemporaryFile('w', suffix='.json', dir=WORK) as f: json.dump(c, f); f.flush(); p = sp.run([str(exe), f.name], capture_output=True, text=True, timeout=120)
    return json.loads(p.stdout) if p.returncode == 0 else dict(error=p.stderr[-200:])


def bench(stream, first, count, way, board='x1', options=None):
    out = []
    for i in range(first, first + count):
        for w in WORKS:
            if 'weakening' in w and J.WAYS[way][0] == 'reve': continue      # its loop has no such mode
            c = case(way, stream, i, w, board, options); r = run(c); out.append(dict(machine=i, work=w, board=board, way=way, noise=c['noise'], **r))
    return out


AMPS = (4, 6, 8, 10, 12, 15, 18, 22, 26, 30, 36, 45, 60); VOLTS = (.3, .4, .5, .6, .7, .85, 1., 1.2, 1.4, 1.7, 2., 2.5, 3., 4., 6.); STEPS = (3, 5, 8, 12, 18); FILTERS = (2e-4, 3e-4, 5e-4)
def asked(a, n): return {'ext_asked.error_A': a, 'ext_asked.steps': n}
def volts(v, f): return {'ext_asked.error_V': v, 'ext_asked.filter_s': f}


def needed(stream, i, work, board, make, ladder):
    """The smallest limit of the ladder at which this healthy run is not stopped by the rule (74 or 75), by halving; None: even the largest stops it. A wider limit never stops more often."""
    bad = lambda x: run(case('moteus, check at 2', stream, i, work, board, make(x))).get('fault') in (74, 75); lo, hi = -1, len(ladder)
    while hi - lo > 1:
        m = (lo + hi) // 2
        if bad(ladder[m]): lo = m
        else: hi = m
    return ladder[hi] if hi < len(ladder) else None


def tune(stream, first, count, board):
    return [dict(machine=i, work=w, board=board, amps={n: needed(stream, i, w, board, lambda a: asked(a, n), AMPS) for n in STEPS}, volts={f'{f:g}': needed(stream, i, w, board, lambda v: volts(v, f), VOLTS) for f in FILTERS}) for i in range(first, first + count) for w in WORKS]


def moves(stream, first, count, way, n=2):
    """Healthy hard moves of the falling joint, both gears by turns, with the three noises by turns."""
    out = []
    for i in range(first, first + count):
        ratio = ('8:1', '15:1')[i % 2]; J.gear('heavy', ratio); g = np.random.default_rng([bm.SEEDS[stream], i, SEED + 1]); noise = (.6, 4.7, 9.4)[i // 2 % 3]
        for k in range(n):
            a, b, T, load = W.random_move(g, 'heavy'); c = S.case('heavy', J.WAYS[way][0], S.unit(stream, i, 'heavy'), dict(joint_space=1, start=a.tolist(), moves=[dict(t=.2, dur=T, to=b.tolist())]), .2 + T + .1, faults=[dict(type='none', t=9.)], sup=dict(brake_s=J.BRAKE, grip_s=J.BRAKE, fault_wire_s=J.J0.J.WIRE)); J.dress(c, way)
            for x in c['joints']: x['sense']['noise_codes'] = noise
            r = S.run(c); out.append(dict(machine=i, move=k, way=way, ratio=ratio, noise=noise, error=r.err) if r.err else dict(machine=i, move=k, way=way, ratio=ratio, noise=noise, told=r['told_t'][0] >= 0, mon_why=int(r['mon_why'][0]), fault=int(r['drive_fault'] or 0), stopped=r['trip_t'] is not None, why=r['trip_why'], out_top=round(r['out_top'][0], 2)))
    return out


def _jobs():
    """The confirmation runs, as arguments of the lines above. 240 machines for the heavy joint, 60 for each small board; their numbers are used nowhere else."""
    out = []
    for k in range(4):
        for n, w in (('check', 'moteus, check at 2'), ('asked', 'moteus, check and asked rule'), ('voltage', 'moteus, check and voltage rule'), ('both', 'moteus, check and both rules'), ('early', 'Revision E early, monitor'), ('newest', 'Revision E newest, monitor'), ('newest without two rules', WIDE)): out.append(['bench', 'confirmation', 36000 + 60 * k, 60, w, f'conf_bench {n}, x1_{k}', 'x1'])
        for n, w in (('both', 'moteus, check and both rules'), ('outside', 'moteus, check and outside sensors'), ('early', 'Revision E early, monitor'), ('newest', 'Revision E newest, monitor'), ('newest without two rules', WIDE)): out.append(['moves', 'confirmation', 37000 + 60 * k, 60, w, f'conf_moves {n}_{k}'])
        for b in ('n1', 'c1'):
            for n, w in (('check', 'moteus, check at 2'), ('both', 'moteus, check and both rules')): out.append(['bench', 'confirmation', 38000 + 15 * k, 15, w, f'conf_bench {n}, {b}_{k}', b])
    return out


JOBS = _jobs()
if __name__ == '__main__' and sys.argv[1] == 'job': sys.argv[1:] = [str(a) for a in JOBS[int(sys.argv[2])]]

if __name__ == '__main__':
    what, stream, first, count, way, name = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6]; rig()
    rows = {'tune': lambda: tune(stream, first, count, way), 'bench': lambda: bench(stream, first, count, way, *(sys.argv[7:8])), 'moves': lambda: moves(stream, first, count, way)}[what]()
    d = WORK / 'parts'; d.mkdir(exist_ok=True); t = d / f'{name}.tmp'; t.write_text(json.dumps(rows)); os.replace(t, d / f'{name}.json'); print(name, len(rows))
