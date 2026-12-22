"""Gates G1, G3 and the level 0 part of G4 (SPEC.md section 3): the compiled firmware against levels 1 and 2. SPDX-License-Identifier: MIT
usage, from the repository root:  RTIMEOUT=300 independent/commercial/bin/light python3 -B -m independent.commercial.openstack.twin.gates NAME [NAME ...]
NAME: delay (run it first) swing hold ring quiet slip freeze slip_guard freeze_guard silent.  Needs level 0 built.  Results are merged into gates.json.
Levels 0 and 1 execute vendor code on our simulated motor and arm. Limits were fixed in SPEC.md before the results.
Friction-free gear without play throughout, because level 0 has no gear friction."""
import json, math, sys, time
import numpy as np
from . import HERE, arm, example, open as open_twin
from .study import event, ripple
TAU = 2 * math.pi; GEAR = dict(ratio=9., k_nm_rad=1614., d_nm_s_rad=1., backlash_rad=0., fric_fixed_nm=0., fric_load=0.); LIMIT_NM = 4.; F = .35; FILE = HERE / 'gates.json'


def controller():
    from independent.commercial.studies.brushed.onejoint.moteus_drive import library
    m = library(); q = m.QueryResolution(); q.position = q.velocity = q.torque = m.F32; return m, m.Controller(id=1, query_resolution=q)


def level0(j, lk, c, T, events=(), h=50e-6):
    """The arm of twin.cpp:tw_run in Python: speed first, then angle. Commands go out as the maker's frames, from a base the drive reports first."""
    j = dict(j, level='chip'); m, k = controller(); parse_reply = m.moteus.parse_reply; R = m.Register; N = j['gear']['ratio']; q, qd, tau = np.zeros(1), np.zeros(1), np.zeros(1); rows, reply, told, base = [], [], (0, 0), None; ev = sorted(events); n = round(T / h)
    frame = lambda t, r: t0.push(0, t, 0x8000 | r.source << 8 | r.destination, bytes(r.data))
    with open_twin([j]) as t0:
        frame(.002, k.make_stop(query=True))
        for i in range(n):
            now = i * h
            while ev and ev[0][0] <= now: _, kind, on, v = ev.pop(0); t0.fault(0, kind, on, v)
            t0.advance(now + h, q, qd, tau)
            if now >= lk['free_t']: qd += h * (tau - lk['damp'] * qd - lk['gravity'] * np.cos(q)) / lk['j']; q += h * qd
            for _, a, _, d in t0.pop():
                v = parse_reply(d); told = (int(v[R.MODE]), int(v.get(R.FAULT, 0))); reply.append(a)
                if base is None:
                    base = v[R.POSITION]
                    for x in c: frame(x[0], k.make_position(position=base + x[2] * N / TAU, velocity=x[3] * N / TAU, feedforward_torque=x[4] / N, kp_scale=x[5], kd_scale=x[6], maximum_torque=x[7] / N, watchdog_timeout=x[8], velocity_limit=-1., accel_limit=-1., query=True))
            x = t0.truth()[0]; rows.append((now + h, q[0], qd[0], tau[0], x[0], x[1], x[2], x[3], *told))
    r = dict(zip('t q qd tau rotor_rad rotor_rad_s iq_a motor_nm told_mode told_fault'.split(), np.array(rows).T)); r['enabled'] = (r['told_mode'] > 1).astype(float); r['reply'] = np.array(reply); return r


def joint(**conf): return example(motor='mj5208', set=GEAR, gear='cable', conf={'servo.pid_position.kp': 40., 'servo.pid_position.kd': .15, **conf})


def delay():
    """Clamped link, torque steps of +-1 A at moments that drift against the drive's clock. Time to half of each step, level 0 minus level 1."""
    j = joint(**{'servo.pid_position.kp': 1., 'servo.pid_position.kd': .1, 'servo.pid_dq_hz': 1000.}); lk = arm.link(j=1e6, gravity=0.); kt = j['motor']['kt_nm_a'] * 9; n = 60; c = np.zeros((n, 9)); c[:, 0] = .02 + .0021137 * np.arange(n); c[:, 1] = 10; c[:, 4] = kt * (-1.)**np.arange(n); c[:, 7] = 9; c[:, 8] = .1; T = float(c[-1, 0]) + .003; h = 1e-5
    out = {}
    for level, r in (('chip', level0(j, lk, c, T, h=h)), ('switch', arm.run(j, lk, c, T, level='switch', h=h, every=1)), ('joint', arm.run(j, lk, c, T, level='joint', h=h, every=1))):
        x = []
        for k in range(20, n):
            m = (r['t'] >= c[k, 0]) & (r['t'] < c[k, 0] + .002); s = np.sign(c[k, 4]); y = r['iq_a'][m] * s; i = int(np.argmax(y > 0)); x.append(1e6 * (r['t'][m][i] - c[k, 0]))
        out[level] = dict(median_us=round(float(np.median(x)), 1), min_us=round(min(x), 1), max_us=round(max(x), 1), steps=len(x))
        if level == 'chip': out['reply_us'] = round(1e6 * float(np.median(r['reply'][-30:] - c[-30:, 0])), 1)
    out['late_s'] = round(1e-6 * (out['chip']['median_us'] - out['switch']['median_us']), 7); return out


def cases():
    g = {'servo.fault_velocity_error': 9., 'servo.fault_position_error': .12}; kd = 'servo.pid_position.kd'; cruise = arm.minjerk([(.05, .6, 0., 2.)])
    return dict(swing=(joint(), arm.swing(.3, 1.), 1., (), None), hold=(joint(), arm.hold(), .5, (), None), ring=(joint(**{kd: .6}), arm.swing(.3, 1.), 1., (), None), quiet=(joint(), arm.swing(.3, 1.), 1., (), None),
                slip=(joint(), cruise, .6, [(F, 'enc_jump', 1, .45)], None), freeze=(joint(), cruise, .6, [(F, 'enc_freeze', 1, 0.)], None), slip_guard=(joint(**g), cruise, .5, [(F, 'enc_jump', 1, .45)], None), freeze_guard=(joint(**g), cruise, .5, [(F, 'enc_freeze', 1, 0.)], None), silent=(joint(), cruise, .6, (), F))


def gate(name, late):
    j, ref, T, ev, stop = cases()[name]; lk = arm.link(free_t=.07); a = lk['gravity']; mk = lambda d: arm.stream(ref, T, gravity=a, inertia=lk['j'], tmax=LIMIT_NM, late=d + 1.3e-5, stop=stop); t0 = time.time()
    r = {'chip': level0(j, lk, mk(0.), T, ev)}; w = time.time() - t0; r |= {k: arm.run(j, lk, mk(late), T, level=k, events=ev, every=1) for k in ('switch', 'joint')}; z = r['chip']; o = dict(level0_s_per_s=round(w / T, 1)); end = ev[0][0] if ev else (stop + .1 if stop else 9.)
    for k in ('switch', 'joint'):
        m = (z['t'] > .1) & (z['t'] < end); d = r[k]['q'] - z['q']; o[k] = dict(angle_mrad=round(1e3 * float(np.sqrt((d[m]**2).mean())), 4), mean_motor_torque_share=round(float(abs((r[k]['motor_nm'] - z['motor_nm'])[m].mean())) * 9 / LIMIT_NM, 5), peak_gear_nm=[round(float(abs(x['tau'][m]).max()), 3) for x in (z, r[k])])
        if name in ('ring', 'quiet', 'swing'): o[k]['ring_hz_rms'] = [[round(v, 4) for v in ripple(dict(t=x['t'], y=x['tau']), 'y')] for x in (z, r[k])]
        if end < 9: x, y = event(z, end), event(r[k], end); o[k]['event'] = [x, y]; o[k]['same_event'] = x['code'] == y['code'] and x['ends'] == y['ends']
    return o


if __name__ == '__main__':
    d = json.loads(FILE.read_text()) if FILE.exists() else dict(label='levels 0 and 1: vendor code executed on our simulated motor and arm. level joint: our simulation. No hardware', command='RTIMEOUT=300 bin/light python3 -B -m independent.commercial.openstack.twin.gates NAME ...', level0={})
    for n in sys.argv[1:]:
        d['level0'][n] = r = delay() if n == 'delay' else gate(n, d['level0']['delay']['late_s']); print(n, json.dumps(r), flush=True); FILE.write_text(json.dumps(d, indent=1) + '\n')
