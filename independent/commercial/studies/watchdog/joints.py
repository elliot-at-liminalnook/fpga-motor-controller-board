#!/usr/bin/env python3
"""What a frozen drive does to three real joints before each watchdog acts.  SPDX-License-Identifier: MIT

  python3 -B -m studies.watchdog.joints      (from independent/commercial, twelve light jobs) -> results/joints.json

OUR SIMULATION of joint and motor; moteus runs as vendor code until the freeze. Joints: studies/faults/joints.py.
Times are the slowest ones found in the firmware (results/watchdog.json, vesc.json); 'never' is stock moteus.
"stopped clock" uses the bench's 0.548 x supply stuck vector, as the other studies do. Pins stuck fully on or off give 0 or 0.667 x supply:
"stopped clock, pins fully on". Inductance is constant in all of them: a motor whose iron saturates draws more.
Joints with a load get a brake which grips 20 ms after the transistors are off: this is a part outside the drive.
"""
import json, subprocess, sys
from pathlib import Path
from bench import bm
from studies.faults import joints as jt, matrix as mx, defend
HERE = Path(__file__).resolve().parent
TIMES = {'at once': 0., 'gate guard, 0.2 ms': 2e-4, 'IWDG, 1.1 ms': 1.09e-3, 'VESC nominal, 17.6 ms': 17.6e-3, 'VESC slowest, 43 ms': 43e-3, 'never (stock moteus)': None}
REAL = 2 / 3 / (.95 / 3**.5)      # hang_full's value 1 is .95 / sqrt(3) of the supply (bench/runner.cpp:201)
FREEZE = {'last duty kept': {'type': 'hang'}, 'stopped clock': {'type': 'hang_full', 'value': 1}, 'stopped clock, reversed': {'type': 'hang_full', 'value': -1},
          'stopped clock, pins fully on': {'type': 'hang_full', 'value': REAL}, 'stopped clock, pins fully on, reversed': {'type': 'hang_full', 'value': -REAL}}
KEEP = ('i_peak_a', 'out_rad', 'forward_rad', 'back_rad', 'speed_max', 'force_n', 'force_healthy_n', 'hot_s', 'angles', 'model_limit')


def jobs(joint, moving, fault, delay, angles=8, brake=True):
    J = jt.JOINTS[joint]; mx.ANGLES = angles; out = []
    for c, b, tf in mx.build(joint, 'moteus stock', moving, fault, {}, defend.braked(J) if brake else {}):
        if delay is not None:
            at = {k: c['faults'][0][k] for k in ('t', 'at_elec_rad') if k in c['faults'][0]}      # the same instant as the freeze
            x = [{**at, 'type': 'ext_off', 'delay_s': delay}] + ([{**at, 'type': 'ext_brake', 'delay_s': delay + defend.BRAKE_S}] if J['load'] and brake else [])
            c = bm.merge(c, {'faults': [*c['faults'], *x]})
        if 'fully on' in name(fault): c, b = (bm.merge(x, {'board': {'max_duty': 1.}}) for x in (c, b))
        out.append((c, b, tf))
    return out


def name(fault): return next((n for n, v in FREEZE.items() if v == fault), '')


def rows(joint, moving, fault, delays, **kw):
    """Worst angle for each delay. The healthy runs are shared."""
    js = [(d, j) for d in delays for j in jobs(joint, moving, fault, d, **kw)]; got = mx.run_set([j for _, j in js], jt.JOINTS[joint]); out = []
    for d in delays:
        w = mx.worst([r for r, (e, _) in zip(got, js) if e == d], 0); out.append(w if 'error' in w else {k: w[k] for k in KEEP})
    return out


def part(joint, moving, real):
    out = {}; k = f"{joint} | {'moving' if moving else 'still'}"
    for f, v in FREEZE.items():
        if ('fully on' in f) != real: continue
        for d, r in zip(TIMES, rows(joint, moving, v, list(TIMES.values()))): out[f'{k} | {f} | {d}'] = r
    if jt.JOINTS[joint]['load'] and not real: out[f'{k} | last duty kept | gate guard, 0.2 ms, no brake'] = rows(joint, moving, FREEZE['last duty kept'], [2e-4], brake=False)[0]
    return out


def main(a):
    if a: print(json.dumps(part(a[0], a[1] == 'moving', a[2] == 'real'), default=float)); return
    out = {}
    for real in ('bench', 'real'):
        for joint, m in ((j, m) for j in jt.JOINTS for m in ('still', 'moving')):
            out |= json.loads(subprocess.run([str(bm.TOP / 'bin/light'), sys.executable, '-B', '-m', 'studies.watchdog.joints', joint, m, real], cwd=bm.TOP, text=True, capture_output=True, check=True).stdout.splitlines()[-1]); print(joint, m, real, len(out), flush=True)
    (HERE / 'results/joints.json').write_text(json.dumps({'command': 'python3 -B -m studies.watchdog.joints', 'label': 'our simulation', 'rows': out}, indent=0, default=float) + '\n')


if __name__ == '__main__': main(sys.argv[1:])
