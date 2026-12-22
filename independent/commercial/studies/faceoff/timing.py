"""When each bought board really captures its current, how late its amplifier answers, and how to find the
difference on a bench. SPDX-License-Identifier: MIT
    QTHREADS=4 bin/heavy python3 -u -m studies.faceoff.run delay clock
ALL ESTIMATES from source code, manuals, datasheets and drawings. Nobody measured them.

Capture instant = trigger path + end of the converter's sampling phase, after the PWM centre.
Lag = gate driver delay + amplifier + filter resistors and capacitors. A slope read through a lag L looks L old, so
    turning error = -(back-EMF / inductance) x (lag - shunt lead - capture).          (test: Timing.test_slope_by_hand)
The bench has one pole; several short lags in a row delay a ramp by their sum, so the pole gets the sum.

Sources (sha256 starts): RM0440 Rev 9 7f8c15bc, DS12288 Rev 6 b018e20d, DS12589 Rev 6 c2e903e3, DS8626 Rev 12 1f41b4fa,
DRV8323 SLVSDJ3D 1f0e4231, DRV8301 a076588a, DRV8313 SLVSBA5D 4edfefe0, L6387E, VESC 6.4 drawing 19f3afaf p. 5,
VESC 6 MK5 drawing 4e59bcbb p. 6, ODrive v3.5 drawing 28e49793 p. 3, AS5047P 8de2e15e. Vendor code at vendor.lock pins."""
import json
import math
from bench import bm

SETTLE = math.log(100)                      # a one-pole amplifier settles to 1 % in ln(100) = 4.6 time constants
NS = 1e-9
# --- capture instants, ns after the PWM centre: (least, nominal, most)
# moteus fw/bldc_servo.cc:506-524, 672-757: timer -> DMA (30-60, OUR GUESS) -> LPTIM1 start, 3 kernel clocks at 85 MHz (RM0440 p. 1535;
# most: 3 PRESCALED clocks) -> count passes CMP=1 at 85/4 MHz (p. 1537; least: one count) -> converter latency 2.25 clocks (DS12288 table 66)
# -> 2.5 clocks of sampling (bldc_servo_structs.h:584).
G4 = 1e3 / 85
MOTEUS = (30 + 3 * G4 + 4 * G4 + 4.75 * G4, 45 + 3 * G4 + 8 * G4 + 4.75 * G4, 60 + 12 * G4 + 8 * G4 + 4.75 * G4)
# VESC: TIM2 one tick after the centre (motor/mcpwm_foc.c:110-125, mcpwm_foc.h:160), regular trigger 2 clocks at 42 MHz plus 1/84 MHz
# (DS8626 table 67 and note 7), then 15 clocks (hw_60_core.c:174, hw_edu_core.c:145).
VESC = (12 + 15e3 / 42, 24 + 17e3 / 42, 36 + 17e3 / 42)
# ODrive: Board/v3/Src/adc.c:81-114: injected trigger 3 clocks at 21 MHz, 3 clocks of sampling. TIM1 update is the trigger (tim.c:102).
ODRIVE = (3e3 / 21, 12 + 6e3 / 21, 24 + 6e3 / 21)
# G431: b_g431_hal.cpp:90-140: 170/16 MHz, latency 2 clocks (1.5-2.5), sampling 2.5. Lead 1's channel is second in its list: 15 clocks later.
G431 = tuple(x * 16e3 / 170 for x in (4., 4.5, 5.))
CAPTURE = {'c1': MOTEUS, 'n1': MOTEUS, 'x1': MOTEUS, 'vesc6': VESC, 'edu': VESC, 'odrive': ODRIVE, 'sfoc': G431}
SECOND_NS = 15 * 16e3 / 170                 # SimpleFOC on G431: lead 1 is read this much after leads 2 and 3
TICK_NS = {'c1': 4 * G4, 'n1': 4 * G4, 'x1': 4 * G4, 'vesc6': 1e3 / 84, 'edu': 1e3 / 84, 'odrive': 1e3 / 168, 'sfoc': 1e3 / 170}   # finest step of each board's trigger timer


def lags(b, gain):
    """{'part': (least, nominal, most)} in ns."""
    same = lambda x: (x, x, x)
    if b in ('c1', 'n1', 'x1'):              # DRV8323 p. 8 tPD 150; p. 16 settling 150 ns x gain/5; most: 10 MHz unity gain / gain. 22 R and 1000 pF on each output (hw/*/current_sense, n1 .sch R22-24, C34-36)
        return dict(driver=same(150), amplifier=(30 * gain / SETTLE, 30 * gain / SETTLE, 1e3 * gain / (2 * math.pi * 10)), filter=same(22))
    if b == 'odrive':                        # DRV8301: tpd 45, settling 1.2 us at gain 40, 2.4 at 80. Output 22 R, 2200 pF; input 120 R, 2200 pF (least: that filter exactly cancels the shunt's inductance)
        return dict(driver=same(45), amplifier=same(30 * gain / SETTLE), filter=(48, 48 + 264, 48 + 264))
    if b == 'vesc6':                         # DRV8301; AD8418 250 kHz from a DISTRIBUTOR LISTING, datasheet not readable; 100 R 4.7 nF (6.4) or 1 k 1 nF (MK5, extra filter off as hw_60_core.c:85 sets it). MK6 drawing not published
        return dict(driver=same(45), amplifier=same(1e6 / (2 * math.pi * 250)), filter=(470, 1000, 1000))
    if b == 'edu':                           # DRV8313 INx to OUTx 275-500. Amplifier and filter UNKNOWN: 1 MHz to 250 kHz assumed
        return dict(driver=(290, 390, 490), amplifier=(150, 400, 637), filter=(0, 0, 470))
    if b == 'sfoc':                          # L6387E 110/105; op-amp 13 MHz typical, 7 least (DS12589 table 74), at gain 64/7. Input network not modelled
        return dict(driver=same(108), amplifier=(112, 112, 208), filter=same(0))
    raise KeyError(b)


def lag_ns(b, gain, case=1):
    return sum(v[case] for v in lags(b, gain).values())


def late_ns(b, gain, case=1, lead_ns=0):
    """How old a reading is, seen from the PWM centre. case 0: least lag, latest capture. 2: the opposite."""
    return lag_ns(b, gain, case) - lead_ns - CAPTURE[b][2 - case]


def fragment(b, gain, d, case=1, lead_s=0.):
    """Case fragment: the board's own capture instant, driver delay (per-lead scatter kept) and lag."""
    p = lags(b, gain)
    drv = p['driver'][case] * NS
    old = (d or {}).get('bridge', {})
    move = lambda k: [max(0., x - 100e-9 + drv) for x in old.get(k, [100e-9] * 3)]
    return {'board': {'sample_offset_s': CAPTURE[b][2 - case] * NS}, 'bridge': {'prop_on_s': move('prop_on_s'), 'prop_off_s': move('prop_off_s')},
            'sense': {'bandwidth_hz': 1 / (2 * math.pi * (p['amplifier'][case] + p['filter'][case]) * NS), **({'shunt_lead_s': lead_s} if lead_s else {})}}


# --- finding the delay without any current probe
MARKS = (.1, .3, .5)


def word(th, enc):
    """What the encoder reports, including its error, in radians."""
    a = th * enc.get('sign', 1) + enc.get('mount_rad', 0)
    s = a + sum(q * math.sin(k * a + ph) for k, q, ph in enc.get('ecc', []))
    n = enc.get('cpr', 16384)
    return math.floor(s / (2 * math.pi) * n) * 2 * math.pi / n


def slowing(so, motor, more, on, w0):
    """Deceleration while coasting, from three encoder readings. on: current loop active, asked for zero."""
    fr = {'coulomb_nm': .03 * bm.MOTORS[motor]['kt_nm_a'] * 10, 'viscous': 2e-5}      # bearings: OUR GUESS; it cancels
    cmds = [{'t': 0, 'mode': 'stop'}] + ([{'t': .06, 'mode': 'current', 'iq_a': 0.}] if on else [])
    c = bm.case(so, motor, speed=w0, duration=MARKS[-1] + .002, free=True, more=bm.merge(more, {'mech': {'friction': fr}, 'commands': cmds}))
    r = bm.run(c, trace={'decimate': 1})
    if not r.ok or (on and r['disabled_t'] is not None):
        raise RuntimeError(f'coast failed: {r.err or r["disabled_t"]}')
    t, th = r.tr['t'], r.tr['th']
    a, b, d = (word(float(th[min(range(len(t)), key=lambda k: abs(t[k] - m))]), c['encoder']) for m in MARKS)
    return -(d - 2 * b + a) / (MARKS[1] - MARKS[0]) ** 2


def find(run_on, off, tick_ns, tries=(0., 600.), rounds=4):
    """run_on(extra delay in ns) -> slowing. The right delay makes the powered motor coast as if switched off.
    One straight line is not enough: a wrong delay also changes the speed at which the error acts (first try missed VESC 6 by
    300 ns). So the last two tries are joined again, up to `rounds` times."""
    (x0, x1), (y0, y1) = tries, [run_on(x) - off for x in tries]
    for _ in range(rounds):
        x = min(4000., max(0., x1 - y1 * (x1 - x0) / (y1 - y0)))
        if abs(x - x1) < max(tick_ns, 10):
            break
        x0, y0, x1, y1 = x1, y1, x, run_on(x) - off
    return round(x / tick_ns) * tick_ns


def stored():
    from studies.faceoff import run
    return {(r['board'], r['gain'], r['stream'], r['unit'], r['case'], r['lead_ns']): r['delay_ns'] for r in run.load('delay')}
