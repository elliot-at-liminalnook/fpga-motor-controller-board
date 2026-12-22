"""How fast is level 2 for a whole robot, on one core? SPDX-License-Identifier: MIT
usage, from the repository root:  independent/commercial/bin/light python3 -B -m independent.commercial.openstack.twin.speed     (writes speed.json)
Drives only, then drives with openstack/robot's 24-joint body. Every joint moves and gets commands at 500 Hz; exchange every 50 us through numpy.
Processor seconds per simulated second: below 1 is faster than real time. The machine's load at the time is recorded, because it matters."""
import json, math, os, platform, sys, time
import numpy as np
from . import HERE, example, open as open_twin
H = 50e-6; CONF = {'servo.pid_position.kp': 40., 'servo.pid_position.kd': .15}


def drives(n, T=.5, body=False, level='joint'):
    j = [example(f'j{i}', drive=('moteus_n1', 'moteus_c1', 'moteus_x1')[i % 3], conf=CONF, level=level, set=None if not body else dict(ratio=9.)) for i in range(n)]; tau, w = np.zeros(n), np.linspace(3, 9, n); amp = .05 if body else .3
    if body:
        from .. import robot
        r = robot.open(str(HERE.parent / f'robot/robots/robot{n}.urdf')); r.reset(np.zeros(n)); plan = robot.open(str(HERE.parent / f'robot/robots/robot{n}.urdf')); ff = lambda q, a: plan.inverse(q, 0 * q, a)
        q, qd = r.q, r.qd; pre = r.inverse(q, 0 * q, 0 * q)
        for k, x in enumerate(j): x['preload_nm'] = float(pre[k])
    else: r = None; q, qd = np.zeros(n), np.zeros(n)
    with open_twin(j) as t:
        a, b = time.perf_counter(), time.process_time(); td = 0.
        for i in range(round(T / H)):
            now = i * H
            if i % 40 == 0:
                x = 1 - np.cos(w * now); v = w * np.sin(w * now); p = amp * x; acc = amp * w * w * np.cos(w * now); f = ff(p, acc) if body else np.cos(p) + .02 * acc
                for k in range(n): t.command(k, now, dict(mode='position', pos_rad=9 * p[k], vel_rad_s=9 * amp * v[k], ff_nm=f[k] / 9, max_torque_nm=2.))
            z = time.process_time(); t.advance(now + H, q, qd, tau); td += time.process_time() - z
            if body: r.step(H, tau); q, qd = r.q, r.qd
            else: qd += H * (tau - .02 * qd - np.cos(q)) / .02; q += H * qd
        cpu, wall = time.process_time() - b, time.perf_counter() - a; err = float(abs(q - amp * (1 - np.cos(w * T))).max()); m = t.truth()[:, 9].min()
    return dict(joints=n, body=body, level=level, simulated_s=T, cpu_s_per_s=round(cpu / T, 4), drives_only_cpu_s_per_s=round(td / T, 4), wall_s_per_s=round(wall / T, 4), per_joint_cpu_s_per_s=round(td / T / n, 5), worst_joint_error_rad=round(err, 4), all_enabled=bool(m > 0))


if __name__ == '__main__':
    r = []
    for kw in (dict(n=1), dict(n=24), dict(n=48), dict(n=24, body=True), dict(n=48, body=True), dict(n=3, level='switch', T=.1)): r.append(drives(**kw)); print(r[-1], flush=True)
    cpu = next((l.split(':')[1].strip() for l in open('/proc/cpuinfo') if l.startswith('model name')), platform.processor())
    (HERE / 'speed.json').write_text(json.dumps(dict(label='our simulation, processor time on one core of a shared computer', cpu=cpu, load_average=os.getloadavg(), command='bin/light python3 -B -m independent.commercial.openstack.twin.speed', runs=r), indent=1) + '\n')
