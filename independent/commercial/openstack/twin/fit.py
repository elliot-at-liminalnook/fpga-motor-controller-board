"""Find the four numbers level 2 needs per board, from runs of the maker's control code (level 1) with the link clamped.
usage: bin/light python3 -B -m independent.commercial.openstack.twin.fit [board ...]      (run from the repository root)

Everything else in level 2 is either a setting the drive was sent or a motor and gear number the robot file supplies.
Known answers, never shown to the fit: update delay in half-periods (n1 1, c1 2, x1 1: adapters/moteus/README.md) dead-time
voltage scale 1 (volts lost per lead = dead time x switching rate x supply) and charging-current scale 1 (capacitance x supply / dead time). fit.py stops if it lands far from them.
SPDX-License-Identifier: MIT"""
import json, math, sys, time
import numpy as np
from scipy.optimize import least_squares
from . import HERE, BOARDS, example, arm
CONFS = [dict(dq=200., pll=400.), dict(dq=600., pll=600.)]; AMPS = [.4, 2., 8.]; KNOWN = {'moteus_n1': 1, 'moteus_c1': 2, 'moteus_x1': 1}
NAMES = ['delay_halves', 'dead_scale', 'dead_i_scale']


def bench(board, conf, amp, seed):
    """Random torque steps, 2 ms each, rotor on a stiff friction-free gear, link clamped (1e6 kg.m2). Development data only."""
    pwm = BOARDS[board]['pwm']; j = example(drive=board, conf={'servo.pid_dq_hz': conf['dq'], 'motor_position.sources.0.pll_filter_hz': conf['pll'], 'servo.pid_position.kp': 1., 'servo.pid_position.kd': .1}, set=dict(fric_fixed_nm=0., fric_load=0., backlash_rad=0.), limits=dict(timeout_s=1.))
    g = np.random.default_rng(seed); n = 50; kt = j['motor']['kt_nm_a'] * j['gear']['ratio']; c = np.zeros((n, 9)); c[:, 0] = .001 + .002 * np.arange(n); c[:10, 0] = np.linspace(.001, .0011, 10); c[:, 1] = 10; c[:, 2] = np.nan; c[:, 4] = amp * kt * g.uniform(-1, 1, n); c[:, 7] = 99.; c[:, 8] = 1.
    c[10:, 0] = .04 + .002 * np.arange(n - 10); c[:, 0] += .4 / pwm      # never on a control tick: a tie would add one period at random
    return j, arm.link(j=1e6, gravity=0., free_t=0.), c, .12, 1 / pwm


def fit(board, verbose=True):
    sets = [bench(board, c, a, 100 + 10 * i + k) for i, c in enumerate(CONFS) for k, a in enumerate(AMPS)]; t0 = time.time()
    ref = [arm.run(j, l, c, T, level='switch', h=h, every=1) for j, l, c, T, h in sets]; w1 = time.time() - t0
    on = [float(r['t'][np.argmax(r['told_mode'] == 10)]) for r in ref]; extra = float(np.median(on)) - .001 - 256 / BOARDS[board]['pwm']
    amp = [max(.2, float(np.std(r['iq_a'][len(r['t']) // 2:]))) for r in ref]
    def err(x):
        f = dict(zip(NAMES, x), enable_extra_s=extra); out = []
        for (j, l, c, T, h), r, a in zip(sets, ref, amp):
            z = arm.run(j, l, c, T, level='joint', h=h, every=1, fit=f); m = r['t'] > .04; out.append((z['iq_a'] - r['iq_a'])[m] / a)
        return np.concatenate(out)
    x0 = [1.5, .5, 1.]; s = least_squares(err, x0, bounds=([0, 0, .05], [2.99, 4, 20]), diff_step=.02, x_scale=[1, 1, 1]); e0, e1 = np.sqrt((err(x0)**2).mean()), np.sqrt((s.fun**2).mean())
    J = s.jac; sd = np.sqrt(np.diag(np.linalg.pinv(J.T @ J)) * (s.fun**2).mean()); out = dict(zip(NAMES, (round(float(v), 4) for v in s.x)), enable_extra_s=round(extra, 5), sd=[round(float(v), 4) for v in sd], current_error_share=round(float(e1), 4), before_fit=round(float(e0), 4), per_run=[round(float(np.sqrt((p**2).mean())), 4) for p in np.split(s.fun, len(sets))])
    if verbose: print(board, out, f'{w1:.1f} s level 1, {time.time() - t0:.1f} s in all', flush=True)
    return out


if __name__ == '__main__':
    p = HERE / 'fit.json'; d = json.loads(p.read_text()) if p.exists() else dict(label='identified from vendor code executed on our simulated motor (mj5208, 25 C, clamped link); no hardware', command='bin/light python3 -B -m independent.commercial.openstack.twin.fit', names='delay_halves: PWM half-periods from sample to new voltage. dead_scale: lost volts per lead / (dead time x rate x supply). dead_i_scale: current that swings a node fully within the dead time / (capacitance x supply / dead time). enable_extra_s: start-up beyond the 256 calibration samples. sd: fit standard deviation, optimistic', boards={})
    for b in sys.argv[1:] or BOARDS:
        d['boards'][b] = r = fit(b)
        if abs(r['delay_halves'] - KNOWN[b]) > .35: raise SystemExit(f'{b}: fitted delay {r["delay_halves"]} is not the {KNOWN[b]} half-periods the board was given')
        p.write_text(json.dumps(d, indent=1) + '\n')
