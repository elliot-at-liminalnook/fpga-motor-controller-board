"""Joints, drives and tests for the fast-loop question. SPDX-License-Identifier: MIT. All results: our simulation.
Every drive gets the same joint law (outer.c). The reference is an almost ideal current loop (240 kHz, no noise, no dead
time) under the same law on the same joint, so a difference is caused by the drive alone."""
import math
import numpy as np
from bench import bm

O = bm.TOP / 'build' / 'fastloop'
TAU = 2 * math.pi
# joint: (motor, gear preset or None, link inertia kg m2 at the output, lever m, press force N, wall N/m, what it stands for)
# Link inertias, levers and forces are OUR choices. Gear numbers: bench/joints.json. Wall 25,000 N/m is the stiffer
# surface of the project's contact contract (reve/reference/contract.json at e77d0b5); 250,000 is ten times harder.
JOINTS = {
    'dd_light': ('M83', None, 1e-4, .05, 14., 'direct drive, 9.9 uH motor, 50 mm light finger: built to favour a fast loop'),
    'dd_low': ('H-low', None, 1e-4, .05, 14., 'the same with the 8.8 uH motor of the project contract'),
    'dd_arm': ('M83', None, .01, .25, 6., 'direct-drive arm, 0.25 m'),
    'dd_mj': ('mj5208', None, 1.5e-5, .04, 8., 'direct drive on a common hobby motor with a light rotor (maker inertia), 28.6 uH, 40 mm'),
    'dd_mj_short': ('mj5208', None, 5e-6, .03, 10., 'the same motor with a 30 mm, very light link'),
    'dd_finger': ('P', None, 1e-5, .035, .5, 'small direct-drive finger, 900 uH motor'),
    'dd_extreme': ('H-low', None, 1e-5, .05, 14., 'INVENTED: the 8.8 uH motor with a rotor sixteen times lighter than its own. We have not found such a motor'),
    'cable': ('M83', 'cable', .02, .3, 20., 'cable stage 6:1'),
    'planetary': ('M83', 'planetary', .045, .4, 20., 'planetary 9:1 arm or leg'),
    'planetary_small': ('mj5208', 'planetary', .02, .3, 10., 'planetary 9:1 on a common hobby motor, 28.6 uH'),
    'spur': ('P', 'spur_servo', .003, .1, 10., 'geared servo 272:1'),
    'tendon': ('P', 'tendon', 5e-5, .035, 2., 'tendon finger 10:1'),
}
ROTOR = {'dd_extreme': 2e-5}
WALLS = {'wall': 25000., 'hard': 250000.}
# Current noise, converter codes RMS. n1 and x1: the maker's own plots (docs/independent-commercial/EVIDENCE-DRIVES.md, "Current noise").
# One n1 channel at zero current is worse, 4.2 to 4.7. No figure was found for c1, VESC 6 or a built Revision E: 0.6 is assumed for them.
NOISE = {'n1': 2.06, 'x1': 4.5}
REVE = {'bridge': {'deadtime_s': 180e-9, 'coss_f': 2 * 128e-9 / 50, 'coss_curve': .45}}
HOT = {'servo.fet_junction_hot_start': 0}            # moteus otherwise limits current just after power-up: adapters/moteus/README.md
# The maker's calibration guide says high-bandwidth uses need a higher slew limit than 10,000 A/s (vendor/moteus/docs/guides/calibration.md:62)
# and offers a speed feedforward, off by default (fw/bldc_servo_structs.h:609). 2000 Hz is beyond the tool's ceiling.
FAST = {'servo.max_current_desired_rate': 1e6, 'servo.bemf_feedforward': 1, 'servo.bemf_feedforward_override': 1}
moteus = lambda b, pwm, bw, **o: (b, bm.merge(bm.stage(f'moteus_{b}'), {'bridge': {'deadtime_s': 50e-9}, 'options': {**HOT, 'pwm_hz': pwm, 'servo.pid_dq_hz': bw, **o}}))
# "ceiling" is the bandwidth moteus_tool stops at: control rate / 30. Control runs at half the switching rate above 30 kHz.
# "tuned" is the setting studies/faceoff picked on development units.
DRIVES = {
    'ideal': ('smoke', {'board': {'pwm_hz': 240000, 'latch_halves': 1, 'adc_bits': 20, 'deadtime_s': 0}, 'sense': {'noise_codes': 0}, 'encoder': {'cpr': 2**22}, 'config': {'current_bw_hz': 15000}}),
    'Rev E 60 kHz fast': ('reve', bm.merge(REVE, {'options': {'variant': 1}})),
    'Rev E 60 kHz delayed': ('reve', bm.merge(REVE, {'options': {'variant': 2}})),
    'Rev E revised 20 kHz': ('reve', bm.merge(REVE, {'options': {'variant': 0}})),
    'moteus x1 15 kHz': moteus('x1', 15000, 500),
    'moteus n1 20 kHz, as calibrated': moteus('n1', 20000, 200),
    'moteus n1 15 kHz': moteus('n1', 15000, 500),
    'moteus n1 30 kHz': moteus('n1', 30000, 1000),
    'moteus n1 30 kHz, tuned': moteus('n1', 30000, 1500),
    'moteus n1 60 kHz': moteus('n1', 60000, 1000),
    'moteus n1 60 kHz, fast settings': moteus('n1', 60000, 2000, **FAST),
    'moteus c1 60 kHz, fast settings': moteus('c1', 60000, 2000, **FAST),
    'moteus c1 15 kHz': moteus('c1', 15000, 500),
    'moteus c1 30 kHz': moteus('c1', 30000, 1000),
    'moteus c1 60 kHz': moteus('c1', 60000, 1000),
    'VESC 6, as detected': ('vesc', bm.merge(bm.stage('vesc6'), {'options': {'tc_us': 1000}})),
    'VESC 6, tuned': ('vesc', bm.merge(bm.stage('vesc6'), {'options': {'tc_us': 1e6 / TAU / 1500, 'f_zv': 60000, 'cc_min_current': 0, 'cc_decoupling': 3}})),
}


def joint(name):
    m, gear, jl, arm, force, _ = JOINTS[name]
    M, g = {**bm.MOTORS[m], **({'rotor_j': ROTOR[name]} if name in ROTOR else {})}, bm.JOINTS[gear]['gear'] if gear else None
    n = g['ratio'] if g else 1
    return dict(motor=m, M=M, gear=gear, g=g, N=n, Jl=jl, J=jl + M['rotor_j'] * n * n, arm=arm, F=force)


def case(jn, drive, law, *, wall=None, gap=0., duration=.3, more=None, load_nm=0., noise=None, wall_c=18.):
    j = joint(jn)
    lib, d = DRIVES[drive]
    if lib == 'reve' and j['motor'] == 'P':
        lib = 'reve_small'
    mech = bm.joint(j['gear'], j['Jl'], rotor_j=j['M']['rotor_j'], load_nm=load_nm) if j['gear'] else {'mech': {'load': {'j': j['Jl'], 'torque_nm': load_nm}}}
    mech = bm.merge(mech, {'mech': {'rotor_j': j['M']['rotor_j']}})
    if wall:
        mech = bm.merge(mech, {'mech': {'load': {'wall': {'pos_rad': gap, 'k_n_m': wall, 'c_n_s_m': wall_c, 'arm_m': j['arm']}}}})
    amps = {'moteus_c1': 20.}.get('moteus_' + lib, 60.)
    base = {'sense': {'noise_codes': .6, 'bandwidth_hz': 1.06e6}, 'config': {'i_max_a': min(j['M']['i_max_a'], amps)}, 'commands': [{'t': 0, 'mode': 'current', 'iq_a': 0.}], 'options': {'o_' + k: float(v) for k, v in law.items()}}
    c = bm.case(str(O / f'o_{lib}.so'), j['motor'], duration=duration, free=True, more=bm.merge(bm.merge(base, mech), d))
    c = bm.merge(c, more)
    noise = NOISE.get(lib) if noise is None else noise      # after `more`: a simulated unit carries its own 0.6
    return c if noise is None else bm.merge(c, {'sense': {'noise_codes': noise}})


def run(c, dt=1 / 60000):
    """Traces on one 60 kHz grid. Motor torque is the mean over each control interval of that drive."""
    r = bm.run(c, trace=True)
    if not r.ok:
        return dict(err=r.err or 'refused')
    z, t = r.tr, np.arange(0, r.tr['t'][-1], dt)
    f = lambda k: np.interp(t, z['t'], z[k])
    return dict(err='', t=t, F=f('force'), T=f('torque'), out=f('tout'), q=f('thl'), w=f('wl'), th=f('th'), peak=r['force_peak_n'], fault=r['tele_fault'], off=None if r['enabled_end'] and not r['tele_fault'] else (r['disabled_t'] or 0.), limited=r['model_limit'], hz=r['control_hz'])


def contact(jn, k):
    """Hand numbers for a joint pressed on a wall: stiffness seen by the rotor and by the whole joint, all at the output."""
    j = joint(jn)
    kc = k * j['arm']**2
    ks = j['g']['k_nm_rad'] if j['g'] else math.inf
    ke = kc if ks == math.inf else 1 / (1 / kc + 1 / ks)
    return dict(kc=kc, ke=ke, f_hz=math.sqrt(ke / j['J']) / TAU, f_rotor_hz=math.sqrt((kc if ks == math.inf else ke) / (j['J'] if ks == math.inf else j['M']['rotor_j'] * j['N']**2)) / TAU)


# ---- tests. Each returns (law, case keywords)
def press(jn, wall):
    """Rest against the wall at 1x the press force, then step to 2x: pure torque plus a light damper."""
    j, c = joint(jn), contact(jn, WALLS[wall])
    kd = 2 * .2 * math.sqrt(c['ke'] * j['J']) / j['N']**2
    ff = j['F'] * j['arm'] / j['N']
    return dict(ff=ff, step=ff, ts=.15, kd=kd), dict(wall=WALLS[wall], duration=.3)


def impact(jn, wall, speed, run=.05):
    """Fly at `speed` (hand, m/s) into the wall under stiffness and damping, and keep pressing with the press force."""
    j = joint(jn)
    K = j['J'] * (TAU * 10)**2
    D = 2 * .7 * math.sqrt(K * j['J'])
    n2 = j['N']**2
    gap = min(run, speed * .1) / j['arm']
    return dict(kp=K / n2, kd=D / n2, v0=speed / j['arm'] * j['N'], q1=(gap + j['F'] * j['arm'] / K) * j['N']), dict(wall=WALLS[wall], gap=gap, duration=.02 + gap * j['arm'] / speed + .2)


def crash(jn):
    """The rotor meets a hard stop at the speed Revision E's slowdown test starts from (144 rad/s for M83, 450 for mj5208).
    With nothing geared down that is a hand speed no robot uses; it is here because it is the hardest case for the loop."""
    j = joint(jn)
    return impact(jn, 'hard', {'mj5208': 450., 'P': 60.}.get(j['motor'], 144.) / j['N'] * j['arm'], 1e9)


def shake(jn, wall, share=.3, hz=417.):
    """Press with the press force while something outside shakes the output at 417 Hz: a square wave of `share` of the press torque."""
    law, kw = press(jn, wall)
    law = {**law, 'step': 0.}
    a = share * joint(jn)['F'] * joint(jn)['arm']
    half = .5 / hz
    n = int(.15 / half)
    kw['more'] = {'faults': [{'t': .1 + k * half, 'until': .1 + (k + 1) * half, 'type': 'ext_torque', 'value': a if k % 2 == 0 else -a} for k in range(n)]}
    kw['duration'] = .25
    return law, kw


STRONG = 4.8                    # share of press torque in `shake_strong`: the reviewer's middle value, 3.4 N.m on dd_light


def own_shake(jn):
    """Share of the press torque that equals the outside torque of Revision E's 417 Hz test on this motor: J * 0.05 v * w."""
    j = joint(jn)
    return j['M']['rotor_j'] * j['N'] * .05 * {'mj5208': 450., 'P': 60.}.get(j['motor'], 144.) * TAU * 417 / (j['F'] * j['arm'])


TESTS = {'press': lambda j: press(j, 'wall'), 'press_hard': lambda j: press(j, 'hard'), 'touch': lambda j: impact(j, 'wall', .12), 'hit': lambda j: impact(j, 'hard', 1.), 'crash': crash,
         # shake_big: the outside torque of Revision E's 417 Hz test on M83, 5.9 N.m peak against 0.7 N.m of press, on the direct joints
         'shake': lambda j: shake(j, 'wall'), 'shake_big': lambda j: shake(j, 'wall', share=5.9 / (joint(j)['F'] * joint(j)['arm'])), 'shake_hard': lambda j: shake(j, 'hard'),
         'shake_strong': lambda j: shake(j, 'hard', share=STRONG)}
START = {'press': .15, 'press_hard': .15, 'touch': None, 'hit': None, 'crash': None, 'shake': .12, 'shake_big': .12, 'shake_hard': .12, 'shake_strong': .12}


def score(test, jn, r, ref):
    """What the wall feels, against the same joint with an almost ideal current loop. Per cent of the final press level.
    Two verdicts. `screen` moves the project's own 2 % RMS, 5 % peak torque screen to the wall; for the two impacts, where a few
    microseconds of timing shift the whole bounce, it asks for peak force within 5 % and impulse over 50 ms within 2 %.
    `task` is coarser: peak at most 20 % above ideal, settled force within 10 % plus gear friction, no lasting oscillation."""
    if r['err'] or r['off'] is not None:
        return dict(ok=False, why=r['err'] or f'stopped at {r["off"]}, fault {r["fault"]}')
    j, hit = joint(jn), START[test] is None
    level = j['F'] * (2 if test.startswith('press') else 1)
    n = min(len(r['t']), len(ref['t']))
    first = lambda x: int(np.argmax(x['F'][:n] > 0))
    s = first(ref) if hit else int(START[test] * 60000)
    k = slice(s, n)
    dF, dT = r['F'][k] - ref['F'][k], (r['T'][k] - ref['T'][k]) * j['N'] / j['arm']
    end, end0 = r['F'][n - 3000:n], ref['F'][n - 3000:n]
    rms = lambda x: float(np.sqrt(np.mean(x**2)))
    d = dict(ok=True, force_rms=100 * rms(dF) / level, force_max=100 * float(np.abs(dF).max()) / level, motor_rms=100 * rms(dT) / level, motor_max=100 * float(np.abs(dT).max()) / level,
             peak_n=float(r['peak']), peak_ideal_n=float(ref['peak']), settled_n=float(end.mean() - end0.mean()), swing_n=float(np.abs(end - end.mean()).max()), swing_ideal_n=float(np.abs(end0 - end0.mean()).max()),
             hand_um=1e6 * j['arm'] * float(np.abs(r['q'][k] - ref['q'][k]).max()), level_n=level, lost=float(np.mean(r['F'][k] <= 0)), lost_ideal=float(np.mean(ref['F'][k] <= 0)))
    if hit:
        late = lambda x: x['F'][first(x) + 3000:n]                      # 50 ms after the touch the hand should be resting
        after = lambda x: x['F'][first(x) + int(np.argmax(x['F'][first(x) + 5:n] <= 0)) + 5:n]
        rest = float(end0.mean())
        far = lambda x: np.flatnonzero(np.abs(x['F'][:n] - rest) > .2 * level)
        ms = lambda x: float((far(x)[-1] - first(x)) / 60) if len(far(x)) else 0.
        d.update(second_n=float(after(r).max()), second_ideal_n=float(after(ref).max()), settle_ms=ms(r), settle_ideal_ms=ms(ref), late_rms=100 * rms(late(r) - rest) / level if len(late(r)) else math.nan)
        imp = lambda x: float(x['F'][first(x):first(x) + 3000].sum() / 60000)
        d.update(impulse_ns=imp(r), impulse_ideal_ns=imp(ref))
        d['screen'] = abs(d['peak_n'] / d['peak_ideal_n'] - 1) <= .05 and abs(d['impulse_ns'] / d['impulse_ideal_ns'] - 1) <= .02
    else:
        d['screen'] = d['force_rms'] <= 2 and d['force_max'] <= 5
    slack = (j['g']['fric_fixed_nm'] + j['g']['fric_load'] * level * j['arm']) / j['arm'] if j['g'] else 0
    d['task'] = bool(d['peak_n'] <= 1.2 * d['peak_ideal_n'] and abs(d['settled_n']) <= .1 * level + slack and d['swing_n'] <= max(.2 * level, 1.2 * d['swing_ideal_n']))
    return d
