"""Boards, electronics and tunings compared in the face-off. SPDX-License-Identifier: MIT
Sources for every number are in the adapter READMEs and bench/stages.json; the ones this study adds are cited here."""
import math
from bench import bm
from studies.faceoff import timing
from studies.faceoff.build import OUT, STAGE

M = bm.merge
TICKS = {'sense': {'bandwidth_hz': 1.06e6}}                # bench/baseline.py. Used for Revision E (its authors' assumption) and for the matched comparison.
# Until 2026-12-22 every bought board used it too, with capture exactly at the PWM centre. Both were wrong: see timing.py.
# dead time: the value each maker (or project file) SETS. 'long' is the longest its published loss fit implies (moteus only).
# amps: most current the firmware or a page allows; volts: highest usable bus.
BOARDS = {
    'c1': dict(so='c1', dead=50e-9, long=231e-9, stage='moteus_c1', shunt=.002, gain=20, vref=3.3, amps=20, volts=51),
    'n1': dict(so='n1', dead=50e-9, long=118e-9, stage='moteus_n1', shunt=.0005, gain=20, vref=3.3, amps=100, volts=54),
    'x1': dict(so='x1', dead=50e-9, long=875e-9, stage='moteus_x1', shunt=.0005, gain=20, vref=3.3, amps=120, volts=54),
    'vesc6': dict(so='vesc6', dead=None, stage='vesc6', shunt=.0005, gain=20, vref=3.3, amps=120, volts=57),
    'edu': dict(so='edu', dead=None, stage='vesc_edu', shunt=.0005, gain=50, vref=3.3, amps=50, volts=27),
    'odrive': dict(so='odrive', dead=None, stage='odrive36', shunt=.0005, gain=40, vref=3.3, amps=60, volts=56),
    'sfoc': dict(so='sfoc', dead=None, stage='g431_esc1', shunt=.003, gain=64 / 7, vref=3.3, amps=40, volts=25),
    'reve': dict(so='reve_heavy', small='reve_small', dead=400e-9, stage='reve_held', shunt=.0005, gain=50, vref=5., amps=60, volts=60),
    'reve_new': dict(so='new_heavy', small='new_small', dead=STAGE['gap_s'], coss=2 * STAGE['q_c'] / 50, curve=.45, shunt=.0005, gain=50, vref=5., amps=60, volts=60)}
NAMES = {'c1': 'moteus c1', 'n1': 'moteus n1', 'x1': 'moteus x1', 'vesc6': 'VESC 6', 'edu': 'VESC EDU', 'odrive': 'ODrive 0.5.6', 'sfoc': 'SimpleFOC, G431', 'reve': 'Revision E, b4a9646', 'reve_new': 'Revision E, e77d0b5'}
MOTORS = ('P', 'H', 'M83', 'mj5208')
OD = {'bEMF_FF_enable': 1}                               # the board trips without it: adapters/odrive/README.md, "Tuning followed"
MAKER = {'c1': {'servo.pid_dq_hz': 200}, 'n1': {'servo.pid_dq_hz': 200}, 'x1': {'servo.pid_dq_hz': 200},     # moteus_tool --cal-bw-hz default
         'vesc6': {'tc_us': 1000}, 'edu': {'tc_us': 1000}, 'odrive': {**OD, 'current_control_bandwidth_rad_s': 1000},
         'sfoc': {'current_bw_hz': 750},                  # maker: 5 to 10 % of the 10 kHz loop; the middle
         'reve': {'gain_hz': 1100}, 'reve_new': {}}


def grid(b):
    """Settings searched on development units. Everything here is a user setting, not a code change."""
    if b in ('c1', 'n1', 'x1'):
        base = {'c1': 30000, 'n1': 20000, 'x1': 15000}[b]
        return [({'servo.pid_dq_hz': f, 'csa_gain': g, 'pwm_hz': p}) for p in sorted({base, 30000}) for f in (700, 1000, 1500) if f <= p / 15 for g in (20, 40)]
    if b in ('vesc6', 'edu'):
        return [{'tc_us': 1e6 / 6.283185 / f, 'f_zv': z, 'cc_min_current': 0, 'cc_decoupling': d} for z in (30000, 60000) for f in (700, 1100, 1500) for d in (0, 3)]
    if b == 'odrive':
        return [{**OD, 'current_control_bandwidth_rad_s': 6.283185 * f, 'csa_gain': g} for f in (440, 550) for g in (40, 80)]
    if b == 'sfoc':
        return [{'current_bw_hz': f} for f in (400, 500, 750)]
    if b == 'reve':
        return [{'gain_hz': f} for f in (800, 1100, 1400)]
    return [{}]


def small(b, motor):
    return motor == 'P' and 'small' in BOARDS[b]


def usable(b, motor):
    return bm.MOTORS[motor]['vbus'] <= BOARDS[b]['volts']


def scale(b, motor, opt=None):
    """(amperes per converter code, half range in amperes)"""
    k = BOARDS[b]
    g, s = (opt or {}).get('csa_gain', k['gain']), .005 if small(b, motor) else k['shunt']
    return k['vref'] / 4096 / (s * g), k['vref'] / 2 / (s * g)


def electronics(b, *, long=False):
    k = BOARDS[b]
    br = {'coss_f': k['coss'], 'coss_curve': k['curve']} if 'coss' in k else bm.stage(k['stage'], high=long)['bridge']
    dead = k.get('long', k['dead']) if long else k['dead']
    return {'bridge': {**br, **({'deadtime_s': dead} if dead else {})}}


def dead_ns(b):
    return {'vesc6': 357., 'edu': 48., 'odrive': 223., 'sfoc': 800.}.get(b) or 1e9 * BOARDS[b]['dead']


def native(b, motor, opt, *, unit=None, stream='development', noise=.6, long=False, fixes=(), drift=False, kelvin=35., case=1, lead_ns=0, wait_ns=None):
    """One case fragment plus library path. `unit` None gives the nominal device. case 0, 1, 2: least, nominal, most
    lag of a bought board. wait_ns: extra delay of the current reading; the 'timing' fix takes it from the coast test."""
    k, opt = BOARDS[b], dict(opt)
    if b == 'c1':                                          # the start-up heat estimate otherwise throttles runs this short: adapters/moteus/README.md
        opt['servo.fet_junction_hot_start'] = 0
    more = M(TICKS, electronics(b, long=long))
    if 'gain' in fixes:
        opt = {**opt, **({'csa_gain': 40} if b in ('c1', 'n1', 'x1') else {'csa_gain': 80} if b == 'odrive' and bm.MOTORS[motor]['i_max_a'] <= 30 else {})}
    apc, half = scale(b, motor, opt)
    if b == 'odrive' and 'csa_gain' in opt:
        more = M(more, {'board': {'csa_gain': opt['csa_gain']}})
    if unit is not None:
        d = bm.device(stream, unit, half)
        if drift:                                          # zero error of a board that has warmed by `kelvin` since it was started
            opt.update({f'fx_zero_{c}': z * kelvin / apc for c, z in zip('abc', d['sense']['offset_tc_a_k'])}, fx_zero_t=.02)
        more = M(d, more)
    if b[:4] != 'reve':
        gain = opt.get('csa_gain', k['gain'])
        more = M(more, timing.fragment(b, gain, more if unit is not None else None, case, lead_ns * 1e-9))
        if wait_ns is None:
            wait_ns = timing.stored()[b, gain, stream, unit, case, lead_ns] if 'timing' in fixes else 0
        reads, gap = (8, 250.) if 'average' in fixes else (1, 0.)
        split = 0
        if b == 'sfoc':                                    # lead 1 is converted after lead 3
            split, gap = (6, timing.SECOND_NS / 6) if reads > 1 else (1, timing.SECOND_NS)
            opt['fx_split'] = split
        if reads > 1 or split:
            opt.update(fx_os=reads, fx_os_ns=gap)
        at = more['board']['sample_offset_s'] + 1e-9 * (wait_ns + (.5 * (reads - 1) + split) * gap)
        more = M(more, {'board': {'sample_offset_s': at}})
        if b in ('c1', 'n1', 'x1'):                        # AS5047P answers with the angle of the previous read (datasheet, fig. 15); the firmware predicts one update ahead (motor_position.h:1359)
            p = opt.get('pwm_hz') or {'c1': 30000, 'n1': 20000, 'x1': 15000}[b]
            more = M(more, {'encoder': {'latency_s': (2 if p > 30000 else 1) / p}})
    if 'fraction' in fixes and b in ('c1', 'n1', 'x1'):    # moteus stores the zero as a whole code, rounded down
        opt['fx_zfrac'] = 1
    if 'encoder' in fixes and unit is not None:            # a stored angle table that removes 80 % of the once and twice per turn error: OUR ESTIMATE
        more = M(more, {'encoder': {'ecc': [[n, .2 * a, ph] for n, a, ph in more['encoder']['ecc']]}})
    if 'deadtime' in fixes and b != 'reve_new':            # the newer Revision E path already does this
        opt.update(fx_dt_ns=dead_ns(b), fx_c_nf=1e9 * bm.STAGES[k['stage']]['coss_f'])
    more = M(more, {'sense': {'noise_codes': noise}, 'options': opt, 'config': {'i_max_a': min(k['amps'], bm.MOTORS[motor]['i_max_a'])}})
    return str(OUT / f"fo_{k['small'] if small(b, motor) else k['so']}.so"), more


# ---- matched electronics: 80.6 mA per code, 0.6 code noise, 200 ns, 4 nF, one reading per event, 20 kHz control where the code allows
# moteus predicts one update ahead because its AS5047P encoder answers one read late. First run with a fresh angle, which made it
# 46 mA worse than Revision E's law at 12 A. That was our bench, not its algorithm. Both are kept.
MATCH = {'moteus': dict(so='n1', opt={'servo.pid_dq_hz': 1000, 'latch_halves': 1}, board={}, late=1 / 20000),
         'moteus, angle not late': dict(so='n1', opt={'servo.pid_dq_hz': 1000, 'latch_halves': 1}, board={}),
         'VESC': dict(so='vesc6', opt={'tc_us': 1e6 / 6283.185, 'f_zv': 40000, 'cc_min_current': 0}, board={}),
         'SimpleFOC': dict(so='sfoc_m', opt={'current_bw_hz': 1000, 'loop_hz': 20000, 'foc_compute_us': 20, 'spi_clock_hz': 10000000}, board={'shunt_ohm': .01 / (64 / 7)}),
         'ODrive': dict(so='odrive', opt={**OD, 'current_control_bandwidth_rad_s': 6.283185 * 550, 'csa_gain': 20}, board={'csa_gain': 20}),
         'Revision E law': dict(so='match', opt={'gain_hz': 1000}, board={})}


def matched(name, motor, *, unit=None, stream='development', noise=.6):
    k = MATCH[name]
    more = M(TICKS, {'bridge': {'coss_f': 4e-9, 'deadtime_s': 200e-9}, 'board': k['board'], 'options': k['opt'], 'encoder': {'latency_s': k.get('late', 0)}})
    if unit is not None:
        more = M(bm.device(stream, unit, 165), more)
    return str(OUT / f"fo_{k['so']}.so"), M(more, {'sense': {'noise_codes': noise}, 'config': {'current_bw_hz': 1000}})
