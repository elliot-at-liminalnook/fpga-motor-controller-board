#!/usr/bin/env python3
"""Independent arithmetic for docs/independent-commercial/CLAIMS.md.

Imports no project code. Every "quoted" number is what the project wrote at the
first pinned commit, or at the second where NEWER is named; every "ours" is worked out here from first principles, project
inputs or pinned vendor constants. Standard library only.

    python3 -B -m independent.commercial.studies.claims.claims
"""
import collections
import csv
import gzip
import io
import json
import math
import subprocess
import sys

PIN = 'b4a964611aa18faf94900b588df1fafdd03a2535'
NEWER = 'e77d0b55911ec8ecc0bdb2764d9eac2b570b7374'   # adds the 60 kHz study
GF = 0.00980665                 # newton per gram-force
G = 9.80665
LEVER = 0.035                   # m, one powered finger hinge (PROTOCOL.md)
# Synthetic joints, revb/profiles.json at the pin. Not measured motors.
P = dict(kt=.02, gear=10, eff=.7, hold=2., peak=5.)
H = dict(kt=.08, gear=8, eff=.9, hold=30., peak=60., r=.039)


def pinned(path, commit=PIN):
    raw = subprocess.check_output(['git', 'show', f'{commit}:{path}'])
    return (gzip.decompress(raw) if path.endswith('.gz') else raw).decode()


def table(path, commit=PIN):
    return list(csv.DictReader(io.StringIO(pinned(path, commit))))


# ---- current, torque, force ------------------------------------------------
def count_mA(shunt_ohm, gain, atten=1., vref=3.3, bits=12):
    """Current represented by one converter code."""
    return 1e3 * vref / (2 ** bits * shunt_ohm * gain * atten)


def joint_torque(amps, j):
    """Joint torque from peak phase current through the forward gear model."""
    return amps * j['kt'] * j['gear'] * j['eff']


def stick_torque(load, eff):
    """Half-width of the band in which the project's gear model does not move
    when load torque stays fixed: (1-e)/(1+e) of the load (CLAMP.md, EFFORT.md)."""
    return load * (1 - eff) / (1 + eff)


def amps_for_force(newton, j=P, lever=LEVER):
    return newton * lever / (j['kt'] * j['gear'] * j['eff'])


def contact_um(turn, lever_mm=1e3 * LEVER, gear=1.):
    """Travel at the contact for a fraction of one encoder turn."""
    return 1e3 * 2 * math.pi * lever_mm * turn / gear


# ---- bus -------------------------------------------------------------------
def canfd_us(payload, arb=1e6, data=5e6):
    """Extended-ID CAN FD frame with worst-case stuffing, including the
    three-bit gap. Field lengths counted by hand; see the test."""
    head = 36                                    # SOF to BRS at the slow rate
    tail = 1 + 1 + 1 + 7 + 3                     # CRC delimiter, ACK x2, EOF, gap
    body = 1 + 4 + 8 * payload                   # ESI, length code, data
    crc = 4 + (17 if payload <= 16 else 21)      # stuff count and CRC
    crc += math.ceil(crc / 4)                    # fixed stuff bits
    slow_stuff = (head - 1) // 4
    fast_stuff = (head + body - 1) // 4 - slow_stuff
    return 1e6 * ((head + tail + slow_stuff) / arb + (body + fast_stuff + crc) / data)


def bus_rate_hz(axes, ask=24, reply=20, turn_us=0.):
    return 1e6 / (axes * (canfd_us(ask) + canfd_us(reply) + turn_us))


# ---- cost ------------------------------------------------------------------
def cost(custom, buy, adapter, axes=24):
    """Both robots keep the same functions. The adapter supplies them on the
    bought side, so only its price varies here, never its presence."""
    saving = buy - custom
    return dict(saving=saving, tie_adapter=adapter - saving / axes, adapters=adapter * axes)


def saving_at(price, custom=9912.8523, buy=11590.91, adapter=158.40991, axes=24):
    """Bought minus custom if the same adapter functions cost `price` per motor."""
    return buy - custom - (adapter - price) * axes


def recovery(rows, spend=100000.):
    """First fleet size whose recurring saving repays development."""
    for r in sorted(rows, key=lambda r: int(r['robots'])):
        n = int(r['robots'])
        if n * (float(r['buy_USD']) - float(r['custom_USD'])) >= spend:
            return n
    return None


# ---- energy and switching --------------------------------------------------
def rail_time_us(cap, v0, v1, watts):
    return 1e6 * .5 * cap * (v1 ** 2 - v0 ** 2) / watts


def filter_samples(fraction_left, alpha=1 / 15):
    """Updates for y += alpha*(x-y) to come within fraction_left of a step."""
    return math.ceil(math.log(fraction_left) / math.log(1 - alpha))


# ---- what the tasks need ---------------------------------------------------
def sine_delay_ms(amplitude, rms_limit, hz):
    """Largest pure delay whose RMS error on a sine stays at the limit."""
    return 1e3 * 2 * math.asin(rms_limit * math.sqrt(2) / (2 * amplitude)) / (2 * math.pi * hz)


def sine_bandwidth_hz(amplitude, rms_limit, hz):
    """Smallest first-order bandwidth with the same RMS error, no preview."""
    q = rms_limit * math.sqrt(2) / amplitude
    return hz * math.sqrt(1 - q * q) / q


def contact_ms(newton, stiffness, speed):
    """Time to press to a force at constant speed. Ignores moving inertia."""
    return 1e3 * newton / (stiffness * speed)


def series(a, b):
    return a * b / (a + b)


def slide_ms(distance, deficit_g):
    """Time to slide a distance from rest with a given unsupported weight share."""
    return 1e3 * math.sqrt(2 * distance / (deficit_g * G))


def pendulum_pole(length):
    return math.sqrt(G / length)


def fall_ms(length, start_deg=3., stop_deg=15.):
    """Uncontrolled linear inverted pendulum, theta = theta0*cosh(p*t)."""
    return 1e3 * math.acosh(stop_deg / start_deg) / pendulum_pole(length)


def balance(length, delay_ms, wn=6., zeta=.9, start=3., stop=1., dt=1e-4):
    """Delayed proportional-derivative balance. Returns peak and 1 s angle, deg.
    Torque is unlimited and wheel travel is not scored."""
    p2 = pendulum_pole(length) ** 2
    kp, kd = p2 + wn * wn, 2 * zeta * wn
    lag = int(round(delay_ms * 1e-3 / dt))
    old = collections.deque([(start, 0.)] * (lag + 1), maxlen=lag + 1)
    x, v, peak = start, 0., start
    for _ in range(int(round(stop / dt))):
        a, b = old[0]
        v += dt * (p2 * x - kp * a - kd * b)
        x += dt * v
        old.append((x, v))
        peak = max(peak, abs(x))
    return peak, x


def balance_exact(length, wn=6., zeta=.9, start=3., t=1.):
    """Zero-delay closed form, underdamped."""
    wd = wn * math.sqrt(1 - zeta ** 2)
    return start * math.exp(-zeta * wn * t) * (
        math.cos(wd * t) + zeta * wn / wd * math.sin(wd * t))


# ---- raw recounts ----------------------------------------------------------
def recount():
    """Count pass/fail changes from raw rows rather than the project's text."""
    groups = collections.defaultdict(dict)
    for r in table('revc/force/evidence/receiver_motion_cases.csv'):
        ok = r['usable'] == r['trigger'] == r['track'] == '1'
        groups[r['task'], r['i']][r['run']] = ok
    pairs = table('revc/force/evidence/clock_pairs.csv')
    peaks = [float(r['phase_upper_A']) for r in table('revc/evidence/winding-matched.csv')
             if r['status'] == 'calculated']
    return dict(
        force_combinations=len(groups),
        force_models=len(next(iter(groups.values()))),
        force_failed=sum(not all(g.values()) for g in groups.values()),
        force_verdict_changed=sum(len(set(g.values())) > 1 for g in groups.values()),
        lifts=sum(int(r['n']) for r in pairs),
        lift_verdict_changed=sum(int(r['lift_changed']) for r in pairs),
        winding_cases=len(peaks), winding_over_72=sum(p > 72 for p in peaks))


def finger_jobs():
    """Short drum, 192 units: (passed +/-1 gf, passed all seven jobs)."""
    out = collections.defaultdict(lambda: [0, 0])
    for line in pinned('revd/evidence/sensing.jsonl.gz').splitlines():
        r = json.loads(line)
        if r['arm'] == 'short' and r['level'] in ('full', '2k', '1k', '12bit', '10bit', 'quad'):
            out[r['level']][0] += r['adjust']
            out[r['level']][1] += r['all']
    return {k: tuple(v) for k, v in out.items()}


# 'collision' is the row the note prints as "Slow abruptly".
MOTIONS = ('rest', 'positive', 'negative', 'reverse', 'collision', 'vibrate', 'light')


def torque_tests(conditions=MOTIONS):
    """Motor-torque passes per loop over the seven main motions, at NEWER."""
    out = collections.defaultdict(lambda: [0, 0])
    for r in table('reve/evidence/slots_check-trials.csv.gz', NEWER):
        if r['condition'] in conditions:
            out[r['mode']][0] += int(r['good'])
            out[r['mode']][1] += 1
    return {k: tuple(v) for k, v in out.items()}


def first_gear(test, seconds, share='0.1'):
    """Lowest reduction at which the modeled x1 clears every lift screen."""
    return min(float(r['ratio']) for r in table('reve/evidence/lift.csv')
               if r['test'] == test and float(r['seconds']) == seconds
               and r['rotor_share'] == share and r['all_pass'] == '1')


# ---- comparison ------------------------------------------------------------
def checks(rows=None):
    rows = rows or table('revc/evidence/installed-choice-programs.csv')
    choice = [r for r in rows if r['custom'] == 'region' and r['alternative'] == 'buy'
              and r['axes'] == '24']
    one = next(r for r in choice if r['robots'] == '1')
    c = cost(9913, 11591, 158.41)
    bill = table('revc/evidence/robot-bill-development.csv')[0]
    shaft = 60 * H['kt'] * H['gear'] * 12      # motor side, before gear loss
    copper = 1.5 * H['r'] * 60 ** 2
    return [  # name, unit, project value, ours, relative tolerance, project source
        ('Custom H current step', 'mA', 48.83, count_mA(.0005, 50, .66), .001, 'docs/rev-e/READOUT.md'),
        ('moteus x1 current step', 'mA', 80.57, count_mA(.0005, 20), .001, 'docs/rev-c/BUYER-INTERFACE.md'),
        ('moteus c1 current step', 'mA', 20.14, count_mA(.002, 20), .001, 'docs/rev-c/BUYER-INTERFACE.md'),
        ('Joint torque from 50 mA, H', 'N m', .0288, joint_torque(.05, H), .001, 'docs/rev-c/FORCE.md'),
        ('Standing load at 30 A, H', 'N m', 17.28, joint_torque(30, H), .001, 'docs/rev-c/ACTUATOR.md'),
        ('Finger torque per 1 gf', 'uN m', 343.23, GF * LEVER * 1e6, .001, 'docs/rev-c/force/CLAMP.md'),
        ('No-motion band, high end', 'N m', .200, .14 / .7, .005, 'docs/rev-c/force/CLAMP.md'),
        ('CAN FD ask and reply, one axis', 'us', 215.2, canfd_us(24) + canfd_us(20), .02, 'revc/evidence/fleet-native.csv'),
        ('48-axis payload each way at 1 kHz', 'Mbit/s', 18.432, 48 * 48 * 8 * 1000 / 1e6, .001, 'docs/rev-e/EVALUATION.md'),
        ('Installed saving, one robot', 'USD', 1678.0575, c['saving'], .001, 'revc/evidence/installed-choice-programs.csv'),
        ('Adapter price at which costs tie', 'USD', 88.490842, c['tie_adapter'], .002, 'revc/evidence/installed-choice-programs.csv'),
        ('Robots to repay $100,000', 'robots', 57, recovery(choice), 0., 'docs/rev-c/INSTALLED-CHOICE.md'),
        ('Tie from unrounded row', 'USD', float(one['recurring_tie_USD']),
         cost(*(float(one[k]) for k in ('custom_USD', 'buy_USD', 'market_adapter_USD')))['tie_adapter'], 1e-5, 'revc/evidence/installed-choice-programs.csv'),
        ('H power at 60 A and 12 rad/s', 'W', 671.4, shaft + copper, .002, 'docs/rev-c/BUYER-RATES.md'),
        ('Bus rise 50.4 to 54 V at 250.2 W', 'us', 353.01, rail_time_us(470e-6, 50.4, 54, 250.2), .001, 'docs/rev-e/INTERLOCK.md'),
        ('x1 usable voltage share at 15 kHz', '', .91, 1 - 4 * 15e3 * 1.5e-6, .001, 'docs/rev-c/BUYER-INTERFACE.md'),
        ('Twist torque from half counts', 'N m', 3.56,
         7.2 * 21600 * (.5 / 4096 / 8 + .5 / 65536), .01, 'docs/rev-c/FORCE.md'),
        ('Tie in the second basket', 'USD', 88.80,
         float(bill['purchase_adapter_each']) - float(bill['robot_saving_USD']) / 24, .001, 'docs/rev-c/ROBOT-BILL.md'),
        ('Servo output encoder, one count', 'um', 53.7, contact_um(1 / 4096), .002, 'docs/rev-c/force/affordable/team/MOTORS.md'),
        ('12-count motor encoder, one count', 'um', 32.3, contact_um(1 / 12, 6.2, 100.37), .002, 'docs/rev-d/SENSING.md'),
        ('0.01 degree of motor angle at 8:1', 'um', .76, contact_um(.01 / 360, gear=8), .01, 'docs/rev-c/force/FOLLOW.md'),
    ]


def needs():
    k_pad = series(8800, 2000)
    out = collections.OrderedDict()
    out['touch 1 gf +/-0.5 gf, as P current, mA'] = 1e3 * amps_for_force(.5 * GF)
    out['fragile +/-0.01 N, mA'] = 1e3 * amps_for_force(.01)
    out['adjust +/-0.25 gf, mA'] = 1e3 * amps_for_force(.25 * GF)
    out['hold mean +/-0.02 N, mA'] = 1e3 * amps_for_force(.02)
    out['strong +/-0.08 N, mA'] = 1e3 * amps_for_force(.08)
    out['one custom P count, gf'] = joint_torque(count_mA(.005, 50, .66) / 1e3, P) / LEVER / GF
    out['one moteus c1 count, gf'] = joint_torque(count_mA(.002, 20) / 1e3, P) / LEVER / GF
    out['modeled finger friction at 0.14 N m, gf'] = stick_torque(.14, .7) / LEVER / GF
    out['modeled finger friction at 1 N, gf'] = stick_torque(LEVER, .7) / LEVER / GF
    out['H friction at 17.28 N m, N m'] = stick_torque(17.28, .9)
    out['H friction over one x1 count'] = stick_torque(17.28, .9) / joint_torque(count_mA(.0005, 20) / 1e3, H)
    out['H friction over one custom count'] = stick_torque(17.28, .9) / joint_torque(count_mA(.0005, 50, .66) / 1e3, H)
    out['H friction over 50 mA target'] = stick_torque(17.28, .9) / joint_torque(.05, H)
    out['track 5 Hz, pure delay limit, ms'] = sine_delay_ms(.1, .025, 5)
    out['track 5 Hz, first-order bandwidth, Hz'] = sine_bandwidth_hz(.1, .025, 5)
    out['surprise 1 N at 20 mm/s, stiffest pad alone, ms'] = contact_ms(1, 8800, .02)
    out['surprise 1 N at 20 mm/s, pad plus 2 kN/m spring, ms'] = contact_ms(1, k_pad, .02)
    out['slip 2 mm, whole weight unsupported, ms'] = slide_ms(.002, 1)
    out['slip 2 mm, 45% of weight unsupported, ms'] = slide_ms(.002, .45)
    out['arm 5 N rise, 25 kN/m wall, 0.12 m/s, ms'] = contact_ms(5, 25000, .12)
    out['arm 5 N rise, same wall, 0.02 m/s, ms'] = contact_ms(5, 25000, .02)
    out['balance fall 3 to 15 deg, 0.3 m, ms'] = fall_ms(.3)
    out['balance delay ceiling sqrt(2)/p, 0.3 m, ms'] = 1e3 * math.sqrt(2) / pendulum_pole(.3)
    for d in (0, 5, 20, 50, 100):
        out[f'balance 0.3 m, {d} ms delay, peak deg / angle at 1 s'] = balance(.3, d)
    out['VESC 0.5 mohm gain 20 count, mA'] = count_mA(.0005, 20)
    out['VESC 60_100 0.3 mohm gain 20 count, mA'] = count_mA(.0003, 20)
    out['one 5 Mbit/s bus, 3 axes, Hz'] = bus_rate_hz(3)
    out['one 5 Mbit/s bus, 12 axes, Hz'] = bus_rate_hz(12)
    out['one 5 Mbit/s bus, 24 axes, Hz'] = bus_rate_hz(24)
    out['5 us skew at 12 rad/s and 0.4 m, um'] = 5e-6 * 12 * .4 * 1e6
    out['bought minus custom, $50 adapter, USD'] = saving_at(50)
    out['10-bit motor encoder, one count, um'] = contact_um(1 / 1024, 6.2, 100.37)
    out['1/15 filter, updates to see 53 V of a 50.4 to 54 V step'] = filter_samples(1 / 3.6)
    return out


def main():
    rows = checks()
    bad = 0
    print(f'{"Number":38s} {"Project":>12s} {"Ours":>12s}  Unit')
    for name, unit, quoted, ours, tol, source in rows:
        ok = abs(ours - quoted) <= tol * abs(quoted) + 1e-12
        bad += not ok
        print(f'{name:38s} {quoted:12.4f} {ours:12.4f}  {unit:7s}{"ok" if ok else "DIFFERS"}  {source}')
    print('\nRaw recount ' + json.dumps(recount()))
    print('Finger jobs, 192 units, (1 gf, all seven) ' + json.dumps(finger_jobs()))
    print('Motor-torque tests, (passed, tried) ' + json.dumps(torque_tests()))
    print('First x1 gear: nominal lift %g, stressed lift %g, stressed 2 s hold %g' % (
        first_gear('nominal', .2), first_gear('combined', .2), first_gear('combined', 2)))
    print('\nDerived here')
    for k, v in needs().items():
        text = ' / '.join(f'{x:.4g}' for x in v) if isinstance(v, tuple) else f'{v:.4g}'
        print(f'  {k}: {text}')
    return bad


if __name__ == '__main__':
    sys.exit(1 if main() else 0)
