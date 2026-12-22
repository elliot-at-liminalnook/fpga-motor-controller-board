"""Braking energy on the shared supply of a 24- or 48-motor robot. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.regen.bus          (from independent/commercial, about 60 s) writes bus.json

OUR SIMULATION and hand calculation. Drive behaviour comes from maker source (see SOURCE) and was checked against the
makers' own code in vendor_check.py. No hardware was measured. Currents are peak phase amperes.
"""
import ctypes as ct, json, math, subprocess as sp
from pathlib import Path
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; LIB = TOP / 'build/regen_bus.so'

# ---- joints. H: revb/profiles.json via bench/motors.json and architecture/supervisor.py. Arm: architecture (kt, r, gear) ----
HEAVY = dict(kt=.08, r=.039, l=16e-6, gear=8, i=60., w=96., j=.2 / 64 + 3.125e-4)     # .2 kg m2 at the joint
ARM = dict(kt=.05, r=.1, l=50e-6, gear=8, i=16., w=96., j=.03 / 64 + 5e-5)                     # joint inertia and inductance are our estimates
FINGER = dict(kt=.02, r=.35, gear=10, i=2., w=120.)                                   # speed is our estimate
SYSTEMS = {'24 V (6 cells)': 25.2, '30 V (8 cells)': 33.6, '36 V (9 cells)': 37.8, '48 V (12 cells)': 50.4}   # full charge, 4.2 V a cell
LIMIT = {'x1 / n1': 54., 'c1': 51., 'r4': 44., 'r5': 34.}                             # vendor/moteus/docs/reference/hardware.md:17-21
NOMINAL_C = {'x1': 36 * 4.7e-6, 'c1': 12 * 4.7e-6, 'r5': 12 * 10e-6, 'n1': 40 * 4.7e-6}   # vendor/moteus/hw/*/bulk_capacitance.kicad_sch, n1 .sch
KEEP = {25.2: .7, 33.6: .6, 37.8: .55, 50.4: .4}      # ESTIMATE: share of nominal ceramic capacitance left at voltage. Swept 0.3 to 1.0
SOURCE = {
    'moteus voltage fault': 'vendor/moteus/fw/bldc_servo_control.h:1786 (unfiltered) and fw/bldc_servo_structs.h:518 (default 46 V r4, 56 n1, 54 c1, 56 x1, 36 r5)',
    'moteus flux braking': 'fw/bldc_servo_control.h:1472 on a 1 ms filter (:44, :590, :1902); starts 3 V below the fault (structs.h:658)',
    'moteus regen power limit': 'fw/bldc_servo_control.h:1431-1457, off by default (structs.h:669)',
    'moteus current slew': 'fw/bldc_servo_structs.h:597, 10,000 A/s',
    'moteus after a fault': 'fw/bldc_servo_control.h:1565-1574 and :743-748: 192 periods of current control with the integrator held at zero',
    'VESC voltage fault': 'vendor/bldc/motor/mc_interface.c:1916-1937: sum of overshoot over samples above 5 % of the limit; default 57 V (mcconf_default.h:63)',
    'VESC regen limit': 'mc_interface.c:2509-2518 on a 45 Hz filter (:54) then a slower one (:2591); ships at 1000 V, so off (mcconf_default.h:71)',
    'ODrive 0.5.6': 'vendor/ODrive/Firmware/MotorControl/main.cpp:300-305 trip at 1.07 x rated voltage; low_level.cpp:323-383 brake resistor from computed current; odrive_main.h:111 trips at 10 mA returned',
}


def power(j, i, w=None):
    """Electrical power returned to the bus: shaft power minus winding heat."""
    return j['kt'] * i * (w or j['w']) - 1.5 * j['r'] * i * i


def ceiling(j, w=None):
    """No controller can return more than this from one joint at this speed: (kt w)^2 / (6 R), at i = kt w / (3 R)."""
    return (j['kt'] * (w or j['w']))**2 / (6 * j['r'])


def stop_energy(j, i, fric_fixed=0., fric_load=0., n=20000):
    """Joules returned while a constant current stops the joint. Gear friction helps it stop. Negative power counts as zero."""
    w, e, t = j['w'], 0., 0.
    dw = w / n
    for _ in range(n):
        out = j['kt'] * i * j['gear']                       # torque of the motor at the joint
        fr = fric_fixed + fric_load * out                  # bench/joints.json planetary, taken from motion before the motor sees it
        acc = (out + fr) / j['gear'] / j['j']
        dt = dw / acc; e += max(0., power(j, i, w - dw / 2)) * dt; w -= dw; t += dt
    return e, t


def rise_time(c, p, v0, v1): return .5 * c * (v1 * v1 - v0 * v0) / p


class P(ct.Structure):
    _fields_ = [(k, ct.c_double) for k in 'vs rb lb t_open'.split()] + [('diode', ct.c_int)] + [(k, ct.c_double) for k in 'c0 cx esrx clamp_on clamp_off clamp_r clamp_delay'.split()] + \
        [('clamp_follow', ct.c_int), ('clamp_at_branch', ct.c_int), ('nb', ct.c_int), ('active', ct.c_int)] + \
        [(k, ct.c_double) for k in 'rh lh cb tvs_n tvs_vbr tvs_rd own_n own_vbr own_rd nh kth rph lph ih jh wh0 na kta rpa lpa ia ja wa0 vtrip vlow tpump kp toff tend dt'.split()]
class R(ct.Structure):
    _fields_ = [(k, ct.c_double) for k in 'main_peak branch_peak t_peak clamp_J clamp_W tvs_J tvs_A returned_J drawn_J t_trip wh_end wa_end batt_J low own_J own_W'.split()]


def build():
    LIB.parent.mkdir(exist_ok=True)
    if not LIB.exists() or LIB.stat().st_mtime < (HERE / 'bus.c').stat().st_mtime:
        sp.run(['gcc', '-O2', '-Wall', '-shared', '-fPIC', '-o', str(LIB), str(HERE / 'bus.c'), '-lm'], check=True)
    f = ct.CDLL(str(LIB)).run; f.argtypes = [ct.POINTER(P), ct.POINTER(R), ct.POINTER(ct.c_double), ct.c_int]; return f


def robot(v, joints=24, share=None, **over):
    """Default: battery opens at t = 0 while every moving joint brakes hard. 24 joints: 4 branches of 2 heavy + 2 arm.
    48: 8 such branches. Fingers add capacitance only: at rated current their windings use more than they return.
    Each x1 carries its own suppressor diode (default: highest breakdown voltage); own_n=0 removes them. The c1 boards' diodes are left out.
    toff: 100 us from trip to gates off, the value the maker's code gives in vendor.json."""
    nb = 4 if joints == 24 else 8; k = KEEP.get(v, .5) if share is None else share
    d = dict(vs=v, rb=.03, lb=1e-6, t_open=0., diode=0, c0=joints / 3 * NOMINAL_C['c1'] * k, cx=0., esrx=1., clamp_on=0., clamp_off=0., clamp_r=0., clamp_delay=0.,
             clamp_follow=0, clamp_at_branch=0, nb=nb, active=nb, rh=.012, lh=1e-6, cb=4 * NOMINAL_C['x1'] * k, tvs_n=0., tvs_vbr=0., tvs_rd=1., own_n=4., own_vbr=TVS_BOARD['x1'][2], own_rd=(TVS_BOARD['x1'][3] - TVS_BOARD['x1'][2]) / TVS_BOARD['x1'][4],
             nh=2., kth=HEAVY['kt'], rph=HEAVY['r'], lph=HEAVY['l'] * OVERSHOOT**2, ih=HEAVY['i'], jh=HEAVY['j'], wh0=HEAVY['w'], na=2., kta=ARM['kt'], rpa=ARM['r'], lpa=ARM['l'], ia=ARM['i'], ja=ARM['j'], wa0=ARM['w'],
             vtrip=0., vlow=10., tpump=0., kp=0., toff=1e-4, tend=.12, dt=1e-7)
    for key in over:
        if key not in d: raise KeyError(key)
    d.update(over); return d


def run(d, trace=0):
    r = R(); buf = (ct.c_double * (6 * trace))() if trace else None
    if build()(ct.byref(P(**d)), ct.byref(r), buf, trace): raise ValueError('bad case')
    out = {k: getattr(r, k) for k, _ in R._fields_}
    if trace: out['trace'] = [list(buf[6 * k:6 * k + 6]) for k in range(trace)]
    return out


# ---- bought parts --------------------------------------------------------------------------------------------
def odrive_clamp(ohm, delay=20e-6):
    """ODrive Regen Clamp: resistor on when output is 2.5 V over input, off at 0.5 V, 800 uF on board. The delay is NOT published."""
    return dict(clamp_on=2.5, clamp_off=.5, clamp_r=ohm, clamp_delay=delay, clamp_follow=1)
def pololu(n, on=33.):
    """n Pololu 33 V, 4.1 ohm shunt regulators, one on each branch or grouped. Modelled as on/off with 0.5 V band; delay not published."""
    return dict(clamp_on=on, clamp_off=on - .5, clamp_r=4.1 / n, clamp_delay=20e-6)
def comparator_clamp(on, ohm, delay=5e-6): return dict(clamp_on=on, clamp_off=on - 1, clamp_r=ohm, clamp_delay=delay)
LANDING = dict(na=0., jh=2 * 60 * 9.81 * .5 / 8 / 96**2, tend=.3)
STOCK = dict(vtrip=56., tpump=192 / 15000, kp=HEAVY['l'] * 2 * math.pi * 500)       # moteus x1: 15 kHz, loop at the tool's 500 Hz ceiling


# Vishay SMCJ, document 88394, 09-Jan-2024, page 2: breakdown min, max, clamping V, at A, breakdown rise in % per C (maximum). Lowest stand-off above a full battery.
TVS = {25.2: ('SMCJ26A', 28.9, 31.9, 42.1, 35.6, .097), 33.6: ('SMCJ36A', 40.0, 44.2, 58.1, 25.8, .100), 37.8: ('SMCJ40A', 44.4, 49.1, 64.5, 23.3, .101), 50.4: ('SMCJ51A', 56.7, 62.7, 82.4, 18.2, .104)}
# Already on the boards. Vishay SMBJ-D, document 87606, 09-Jan-2024, page 2, same columns; no temperature figure given, .1 assumed.
# x1 D3: vendor/moteus/hw/x1/power_input.kicad_sch:4738. n1 D12, across V+ and V-: hw/n1/moteus_n1.sch:10583. c1 D1: hw/c1/power_input.kicad_sch:1253. r5: hw/r5/power_input.kicad_sch:3083
TVS_BOARD = {'x1': ('SMBJ51D', 57.6, 61.8, 81.2, 7.4, .1), 'n1': ('SMBJ51D', 57.6, 61.8, 81.2, 7.4, .1), 'c1': ('SMBJ48D', 54.1, 58.1, 76.3, 7.9, .1), 'r5': ('SMBJ33D', 37.3, 40.0, 52.5, 11.5, .1)}
OVERSHOOT = 76 / 60      # the maker's loop overshoots a sudden 60 A request to 76 A on our motor (vendor code on our bench); it matters only for the energy left in the windings at a trip
TRIP = {25.2: 34., 33.6: 40., 37.8: 44., 50.4: 53.}     # as vendor_check.py
BACKUP = {25.2: 40., 33.6: 50.}


def tvs(v, per_branch, worst=True, temp=25.):
    _, lo, hi, vc, ic, k = TVS[v]
    return dict(tvs_n=float(per_branch), tvs_vbr=(hi if worst else lo) * (1 + k / 100 * (temp - 25)), tvs_rd=(vc - hi) / ic)


# SMCJ on 8 x 8 mm copper pads. Fig. 5 of document 88394 read by eye: seconds, C per W. A sum of seven first-order terms fits it (test: within 12 %).
ZTH = ((.001, .2), (.01, .8), (.1, 2.4), (1., 7.5), (10., 25.), (100., 62.))
FOSTER = ((.0008, .1), (.005, .43), (.05, 1.15), (.5, 3.3), (5., 14.), (40., 38.), (250., 18.))
def zth(t): return sum(r * -math.expm1(-t / tau) for tau, r in FOSTER)
def pulse_rating(temp, seconds=.036):
    """Fig. 1 (550 W at 10 ms, 8 x 8 mm pads) carried on as 1/sqrt(time) beyond its end, times the safe-area line of Fig. 2 (100 % at 25 C, 0 at 150 C). EXTRAPOLATED."""
    return 550 * math.sqrt(.01 / seconds) * (150 - temp) / 125


def hot_diodes(v, count, temp=25., trials=200, seed=1, tempco=1., band=None, step=4e-4, **case):
    """Electrical and thermal sharing between parallel diodes during one stop. Breakdown voltages are drawn evenly over the maker's band
    (band=(lo, hi) overrides). A diode that heats up conducts at a higher voltage and so hands current to its neighbours."""
    import numpy as np
    _, lo, hi, vc, ic, k = TVS[v]; rd = (vc - hi) / ic; lo, hi = band or (lo, hi)
    d = robot(v, **{**tvs(v, count / 4, temp=temp), **case}); tr = np.array(run(d, 1200)['trace']); tr = tr[:1 + int(np.argmax(tr[:, 0]))]; tt = np.arange(0, d['tend'], step); P = np.interp(tt, tr[:, 0], tr[:, 5])
    b0 = np.random.default_rng(seed).uniform(lo, hi, (trials, count)); x = np.zeros((len(FOSTER), trials, count)); top = np.full((trials, count), temp); pk = np.zeros((trials, count)); vmax = np.zeros(trials); e = np.zeros((trials, count))
    for p in P:
        b = b0 * (1 + tempco * k / 100 * (temp + x.sum(0) - 25)); a, z = np.zeros(trials), np.full(trials, 300.)
        for _ in range(26):
            m = (a + z) / 2; q = (np.maximum(m[:, None] - b, 0) / rd).sum(1) * m; a, z = np.where(q < p, m, a), np.where(q < p, z, m)
        w = np.maximum(a[:, None] - b, 0) / rd * a[:, None]; e += w * step
        if p > 1: vmax = np.maximum(vmax, a)
        for j, (tau, r) in enumerate(FOSTER): x[j] += (w * r - x[j]) * -math.expm1(-step / tau)
        top = np.maximum(top, temp + x.sum(0)); pk = np.maximum(pk, w)
    q = lambda y: float(np.quantile(y, .99))
    return dict(part=TVS[v][0], diodes=count, start_C=temp, tempco_share=tempco, hottest_peak_W=q(pk.max(1)), hottest_J=q(e.max(1)), hottest_junction_C=q(top.max(1)), bus_V=q(vmax), extrapolated_rating_W=pulse_rating(temp), absorbed_J=float(e.sum(1).mean()))


def compact(r): return {k: float(f'{x:.4g}') for k, x in r.items() if k != 'trace'}


def study():
    out = {'label': 'our simulation; drive laws from maker source', 'source': SOURCE}
    out['one_joint'] = {n: dict(returned_W_at_rated=power(j, j['i']), ceiling_W=ceiling(j), ceiling_at_A=j['kt'] * j['w'] / 3 / j['r']) for n, j in (('heavy', HEAVY), ('arm', ARM), ('finger', FINGER))}
    fr = dict(fric_fixed=.4057, fric_load=.0965)
    out['stop_energy_heavy'] = [dict(brake_A=i, no_friction_J=stop_energy(HEAVY, i)[0], planetary_friction_J=stop_energy(HEAVY, i, **fr)[0], seconds=stop_energy(HEAVY, i)[1]) for i in (5, 10, 20, 40, 60)]
    out['motion_energy_J'] = dict(heavy=.5 * HEAVY['j'] * HEAVY['w']**2, arm=.5 * ARM['j'] * ARM['w']**2, landing_30kg_from_0_3m=30 * 9.81 * .3)
    out['project_example'] = dict(hand_s=rise_time(470e-6, 250.2, 50.4, 54.), unrounded_power_W=power(HEAVY, 60.))
    # time from full battery to the drive's limit, and stored energy, per braking heavy joint with its share of the robot's capacitance
    out['window'] = [dict(system=s, drive=n, limit_V=lim, room_V=round(lim - v, 2), project_470uF_250W_us=1e6 * rise_time(470e-6, 250.2, v, lim) if lim > v else 0.,
                          robot24_all_brake_us=1e6 * rise_time(robot(v)['c0'] + 4 * robot(v)['cb'], 8 * power(HEAVY, 60.) + 8 * power(ARM, 16.), v, lim) if lim > v else 0.,
                          robot24_room_J=.5 * (robot(v)['c0'] + 4 * robot(v)['cb']) * (lim**2 - v**2) if lim > v else 0.) for s, v in SYSTEMS.items() for n, lim in LIMIT.items()]
    rows = []
    def add(sysname, what, joints=24, **k):
        d = robot(SYSTEMS[sysname], joints, **k); r = run(d); rows.append(dict(system=sysname, joints=joints, fix=what, **compact(r)))
    weak = dict(own_vbr=TVS_BOARD['x1'][1])
    for s, v in SYSTEMS.items():
        name = TVS[v][0]; cl = robot(v)['c0'] + 800e-6
        add(s, 'battery stays connected and accepts everything', t_open=1.)
        add(s, 'nothing (no trip), without the boards\' own diodes', own_n=0.)
        add(s, 'nothing (no trip)')
        add(s, 'nothing (no trip), boards\' diodes at their lowest voltage', **weak)
        add(s, 'stock moteus trip, without the boards\' own diodes', own_n=0., **STOCK)
        add(s, 'stock moteus trip', **STOCK)
        add(s, 'settings only: quiet trip at %g V' % TRIP[v], vtrip=TRIP[v])
        add(s, 'quiet trip at 56 V', vtrip=56.)
        for m in (4, 8, 16):    # 1, 2 or 4 diodes at each heavy or arm drive
            add(s, f'suppressor diodes {name}, {m * 4} a robot', **tvs(v, m))
        for c in (60., 85.): add(s, f'suppressor diodes {name}, 64 a robot, at {c:g} C', **tvs(v, 16, temp=c))
        if v in BACKUP: add(s, f'suppressor diodes {name}, 64 a robot, at 85 C, backup trip at {BACKUP[v]:g} V', vtrip=BACKUP[v], **tvs(v, 16, temp=85.))
        if v == 37.8: add(s, f'suppressor diodes {name}, 64 a robot, and a trip at 46 V', vtrip=46., **tvs(v, 16))
        for ohm in (2., .7, .5): add(s, f'ODrive clamp {ohm} ohm', c0=cl, **odrive_clamp(ohm))
        add(s, 'comparator clamp 0.7 ohm', **comparator_clamp(v + 2., .7))
        add(s, 'one 10 mF 63 V capacitor', cx=10e-3, esrx=.04)
        add(s, 'eight 10 mF 63 V capacitors', cx=80e-3, esrx=.005)
        if v < 30:
            for n in (4, 8): add(s, f'{n} Pololu 33 V boards', **pololu(n))
        for tag, k in (('one heavy joint', dict(active=1, nh=1., na=0.)), ('four heavy joints', dict(active=2, na=0.)), ('hard landing, 60 kg from 0.5 m on 8 joints', LANDING)):
            add(s, f'{tag}: nothing (no trip)', **k); add(s, f'{tag}: ODrive clamp 0.7 ohm', c0=cl, **k, **odrive_clamp(.7))
            add(s, f'{tag}: 64 suppressor diodes at 85 C', **k, **tvs(v, 16, temp=85.))
        add(s, f'suppressor diodes {name}, 64 a robot', joints=48, **tvs(v, 8))
        add(s, f'suppressor diodes {name}, 128 a robot', joints=48, **tvs(v, 16))
        add(s, 'ODrive clamp 0.5 ohm', joints=48, c0=robot(v, 48)['c0'] + 800e-6, **odrive_clamp(.5))
    out['robot'] = rows
    # how slow may the clamp be?
    slow = []
    for s, v in SYSTEMS.items():
        for share in (.3, KEEP[v], 1.):
            for lh in (.3e-6, 1e-6, 5e-6):
                ok = 0.
                for d in (0., 5e-6, 10e-6, 20e-6, 50e-6, 100e-6, 200e-6, 500e-6, 1e-3, 2e-3):
                    q = robot(v, share=share, lh=lh, tend=.02); q.update(odrive_clamp(.7, d)); q['c0'] += 800e-6
                    if run(q)['branch_peak'] < 54.: ok = d
                    else: break
                slow.append(dict(system=s, capacitance_kept=share, branch_wire_uH=lh * 1e6, slowest_ok_delay_us=ok * 1e6))
    out['clamp_delay_allowed_x1'] = slow
    # clamp behind a one-way switch on one branch
    out['branch_cut_from_central_clamp'] = {s: compact(run(dict(robot(x, tend=.05), nb=1, active=1, c0=1e-6))) for s, x in SYSTEMS.items()}
    out['hot_diodes'] = [hot_diodes(v, n, c) for v in (25.2, 33.6, 37.8) for n in (64, 128) for c in (25., 60., 85.)]
    out['hot_diodes'] += [dict(note='128: ' + a, **hot_diodes(33.6, 128, c, **k)) for a, k in (('half the temperature coefficient', dict(tempco=.5)), ('hard landing', LANDING)) for c in (60., 85.)]
    out['hot_diodes'] += [dict(note='half the temperature coefficient', **hot_diodes(33.6, 64, 60., tempco=.5)), dict(note='every diode at the top of its band', **hot_diodes(33.6, 64, 85., trials=1, band=(44.2, 44.2))),
                          dict(note='hard landing', **hot_diodes(33.6, 64, 60., **LANDING))]
    out['faster_joint'] = {f'{k}x speed': ceiling(HEAVY, 96 * k) for k in (1, 1.5, 2)}
    return out


def tidy(x):
    if isinstance(x, dict): return {str(k): tidy(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [tidy(v) for v in x]
    return float(f'{x:.5g}') if isinstance(x, float) else x


if __name__ == '__main__':
    o = tidy(study()); (HERE / 'bus.json').write_text(json.dumps(o, indent=1) + '\n')
    for k in ('one_joint', 'stop_energy_heavy', 'motion_energy_J', 'project_example', 'window', 'clamp_delay_allowed_x1', 'branch_cut_from_central_clamp', 'hot_diodes', 'faster_joint'):
        print(k); [print('  ', r) for r in (o[k] if isinstance(o[k], list) else [o[k]])]
    for r in o['robot']: print(f"{r['system']:16s}{r['joints']:3d} {r['fix']:44s} peak {r['branch_peak']:6.1f} at {1e3 * r['t_peak']:6.2f} ms  returned {r['returned_J']:6.1f} J own {r['own_J']:5.1f} J clamp {r['clamp_J']:6.1f} J {r['clamp_W']:6.0f} W diodes {r['tvs_J']:5.1f} J {r['tvs_A']:5.0f} A  trip {1e3 * r['t_trip']:.2f} low {r['low']:.1f} w_end {r['wh_end']:.0f}")
