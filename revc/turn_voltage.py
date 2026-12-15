"""Recover the rotating average voltage of repeated, centered motor pulses.

Compare the exact inverse and a second-order approximation against direct
rectangular integrals. Preserve the duty guard. Model integer timer widths
separately from the unquantized voltage.
"""
import argparse
from functools import lru_cache
from hashlib import sha1
import json
import math
from pathlib import Path
import numpy as np

from . import sample_window as sw
from .held import HERE, EVIDENCE, digest, data_hash, canonical, need
from .baseline import rounded, save, tab

wc, zero = sw.wc, sw.zero
CLOCK = '62977c31c51f22a85962625894759f09cdf0ce4e7f709b3310cee2216439e9bb'
TRIALS = {'plain': ('none', 1., False), 'inverse': ('exact', 1., False),
          'polynomial': ('second', 1., False), 'low_speed': ('second', .95, False),
          'high_speed': ('second', 1.05, False), 'timer': ('none', 1., True),
          'correct_timer': ('second', 1., True)}


def reference(folder):
    zero.check_source(folder)
    p = folder/'pinned/fw/moteus.cc'
    raw = p.read_bytes()
    need(digest(p) == CLOCK, 'Clock source changed')
    tree = json.loads((folder/'moteus-tree.json').read_text())
    row = next(r for r in tree['tree'] if r['path'] == 'fw/moteus.cc')
    need(row['size'] == len(raw) and
         sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest() == row['sha'], 'Clock blob')
    text = (folder/'pinned/fw/bldc_servo.cc').read_text()
    need('pwm_counts_ = HAL_RCC_GetPCLK1Freq() * 2 / (2 * rate_config_.pwm_rate_hz);' in text
         and all('static_cast<uint16_t>(pwm.'+k+' * pwm_counts_);' in text for k in 'abc'),
         'Timer conversion')


@lru_cache(maxsize=16)
def timer(d):
    rate = 168000000 if d.model == 'custom' else 170000000
    count = rate//(2*d.switching)
    return count, rate/(2*count), rate/(2*count*sw.schedule(d).repeats)


def gain(theta, repeats):
    """Mean projection over the otherwise identical repeated pulses."""
    need(repeats in (1, 3) and abs(theta) <= .5, 'Angle outside studied domain')
    return float(np.sinc(theta/math.tau)/np.sinc(theta/(math.tau*repeats)))


def width_cap(util, theta, repeats):
    """Largest normalized line voltage span at the permitted duty extremes."""
    k = theta/(2.*repeats)
    return gain(theta, repeats)*math.cos(.5*k)*util*float(np.sinc(k*.5*util/math.pi))


def shape(initial, theta, repeats, method='second'):
    """Map centered voltage fractions into centered pulse widths.

    No motor constant or measured current is used. Caller checks the rail
    and timer guard after applying this inverse.
    """
    g = gain(theta, repeats)
    x = initial-.5
    radius = x.max(axis=-1, keepdims=True)
    need(np.all(np.isfinite(initial)) and np.all(np.abs(x) <= .5) and
         np.max(abs(x.min(axis=-1,keepdims=True)+radius)) < 1.e-11 and
         method in ('none', 'exact', 'second'), 'Noncentered voltage or method')
    if method == 'none' or theta == 0.:
        return initial
    k = theta/(2.*repeats)
    if method == 'second':
        return initial+(k*k/6.)*((repeats*repeats-1.)*x+initial**3-(.125+1.5*radius**2))
    # The common voltage centers the longest and shortest physical widths.
    y = k*radius/(g*math.cos(.5*k))
    offset = math.sin(.5*k)*np.sqrt(1.-y*y)
    return np.arcsin(offset+k*x/g)/k


def tick_width(w, d):
    count = timer(d)[0]
    if d.model == 'custom':
        # The Arm comparison commands high time. Its centered interval is low.
        return 1.-np.floor((1.-w)*count+.5)/count
    return np.floor(w*count)/count


def threshold_voltage(d, p, want, method):
    """Integrate over all angular positions by locating timer transitions.

    Use one phase and its two 120-degree copies. In the two outer sectors
    x = +/- radius. In the middle sector x = 1.5 * signed magnitude * cos(angle)
    and radius² = .75 * magnitude² - x²/3. The small correction is a monotone
    cubic in x within each sector.
    """
    need(method in ('none', 'second'), 'Timer threshold correction')
    if want == 0.:
        return 0.j
    count = timer(d)[0]
    m = sw.schedule(d).repeats
    k = p.step/(2.*m)
    a = k*k/6. if method == 'second' else 0.
    offset = .5 if d.model == 'custom' else 0.
    magnitude = abs(want)/p.v
    h = .5*math.sqrt(3.)*magnitude
    b = .75*magnitude
    # Quantizer boundaries are symmetric even when its output is biased.
    peak = h*(1.+a*(m*m-.25+h*h))
    start = math.ceil((.5-peak)*count+offset)
    stop = math.floor((.5+peak)*count+offset)
    j = np.arange(start, stop+1)
    if not len(j):
        return 0.j
    z = (j-offset)/count-.5
    center = np.abs(z) <= b*(1.+a*(m*m-.25+b*b))
    def shift(x):
        return x+a*((m*m-.25+x*x)*x+center*(2.*x*x-1.125*magnitude**2))
    x = z
    for _ in range(3):
        slope = 1.+a*(m*m-.25+3.*x*x+center*4.*x)
        x = x-(shift(x)-z)/slope
    need(np.max(abs(shift(x)-z)) < 2.e-14, 'Timer root')
    # Integration by parts. Each jump contributes its change times sin(angle).
    # An outer lobe crosses each threshold twice in opposite directions.
    sine = np.where(center, np.sqrt(np.maximum(0., 1.-(x/(1.5*magnitude))**2)),
                    math.sqrt(3.)*np.sqrt(np.maximum(0., 1.-(x/h)**2)))
    delta = np.cos(k*(j-.5)/count)*np.sinc(k/(math.tau*count))/count
    return (2./math.pi)*p.v*gain(p.step, m)*float(delta@sine)*want/abs(want)


def sweep_points():
    for d in zero.designs():
        if d.gain == 40:
            continue
        for gear in ((10,) if d.job == 'P' else (8, 12)):
            speed = 2. if d.job == 'P' else 12.
            peak = 5. if d.job == 'P' else 480./gear
            for factor in ((1.,) if d.job == 'P' else (1., .55)):
                for velocity in (0., -speed, speed, 2.*speed):
                    for amps in (0., -d.small*.001, d.small*.001, peak*.5, peak):
                        p = wc.Point(sw.motor(d, gear), 37.8, timer(d)[2], abs(amps), velocity, factor)
                        yield d, p, -1 if amps < 0. else 1


def evaluate(d, p, direction, n=1458):
    clock = sw.schedule(d)
    mid = np.exp((1j*math.tau/n)*np.arange(n))[:, None]*wc.PHASES
    nominal = direction*p.amps
    want = nominal*p.z+p.emf
    util = p.axis.util
    headroom = p.v*util-math.sqrt(3.)*abs(want)
    h2 = p.v*width_cap(util, p.step, clock.repeats)-math.sqrt(3.)*abs(want)
    if headroom >= 0.:
        initial = sw.voltage_frame(p, direction, clock, mid)
    for name, (mode, ratio, rounded_width) in TRIALS.items():
        rec = dict(model=d.model, job=d.job, gear=int(p.axis.G), L_uH=p.inductance*1.e6,
                   rate_Hz=p.hz, steps=timer(d)[0], request_A=nominal, speed_rad_s=p.speed,
                   angle_rad=p.step, room_V=headroom, corrected_room_V=h2, mode=name,
                   status='voltage', grid_q_mA=None, grid_only_miss=None, rest_max_mA=None,
                   largest_change_ticks=None, real_mA=None, q_bias_mA=None,
                   d_mA=None, vector_error_mA=None, limit_mA=d.limit+5.*p.amps, miss=None)
        if headroom >= 0.:
            width = shape(initial, p.step*ratio, clock.repeats, mode)
            change = float(np.max(np.abs(width-initial))*timer(d)[0])
            rec.update(largest_change_ticks=change)
            if rounded_width:
                width = tick_width(width, d)
            # Reject any rounded result outside the prescribed settling interval.
            if (np.max(np.abs(width-.5)) > .5*util+1.e-12 or
                    (mode == 'exact' and h2 < 0.)):
                rec['status'] = 'guard'
            else:
                positions = sw.volt_integral(mid, width, clock, p.step, p.v)
                grid = ((positions-p.emf)/p.z).real*1000.
                rec.update(grid_q_mA=float(grid.mean()),
                           grid_only_miss=int(abs(grid.mean()-nominal*1000.)>rec['limit_mA']))
                if p.speed == 0.:
                    rec.update(rest_max_mA=float(np.max(np.abs(grid-nominal*1000.))))
                fundamental = (threshold_voltage(d, p, want, mode) if rounded_width
                               else positions.mean())
                actual = (fundamental-p.emf)/p.z
                error = (actual-nominal)*1000.
                if mode == 'exact':
                    need(abs(error) < 1.e-6, 'Inverse failed')
                rec.update(status='modeled', real_mA=float(actual.real*1000.),
                    q_bias_mA=float(error.real), d_mA=float(-error.imag),
                    vector_error_mA=float(abs(error)), miss=int(abs(error.real)>rec['limit_mA']))
        yield rounded(rec)


def groups(rows):
    for model, job in sorted({(r['model'], r['job']) for r in rows}):
        for case in TRIALS:
            part = [r for r in rows if r['job'] == job and r['model'] == model and r['mode'] == case]
            valid = [r for r in part if r['status'] == 'modeled']
            zero = [r for r in valid if r['speed_rad_s'] == 0. and 0 < r['request_A'] <= .05]
            small = [r for r in valid if r['speed_rad_s'] != 0. and abs(r['request_A']) <= .05]
            yield rounded(dict(model=model, job=job, mode=case, total=len(part), evaluated=len(valid),
                voltage=sum(r['status']=='voltage' for r in part),
                guard=sum(r['status']=='guard' for r in part), moving_small=len(small),
                rest_miss=sum(r['miss'] for r in zero),
                moving_miss=sum(r['miss'] for r in small), all_miss=sum(r['miss'] for r in valid),
                largest_change_ticks=max(r['largest_change_ticks'] for r in valid),
                worst_rest_mA=max(abs(r['q_bias_mA']) for r in zero),
                worst_motion_mA=max(abs(r['q_bias_mA']) for r in small),
                max_error_mA=max(abs(r['q_bias_mA']) for r in valid)))


def direct_average(d, p, v, mode, count):
    """Independent three-leg angular integration of the quantized voltage.

    Rotate to make v real. Integrate one leg over a half-turn because the
    other two have equal fundamental content. Use midpoint samples.
    """
    if not v:
        return 0.
    clock = sw.schedule(d)
    m = clock.repeats
    total = 0.
    for i in range(0, count, 16384):
        phi = (np.arange(i, min(i+16384, count))+.5)*math.pi/count
        first = np.cos(phi)
        second = -.5*first+math.sqrt(.75)*np.sin(phi)
        third = -.5*first-math.sqrt(.75)*np.sin(phi)
        largest = np.maximum(first, second)
        smallest = np.minimum(first, third)
        r = .5*(largest-smallest)*abs(v)/p.v
        x = clock.polarity*(first-.5*(largest+smallest))*abs(v)/p.v
        w = .5+x
        if mode == 'second':
            w += (p.step/m)**2/24.*((m*m-1)*x+w**3-(.125+1.5*r*r))
        width = tick_width(w, d)
        # Integral of each rectangular voltage against cos(electrical angle).
        avg = np.zeros(len(phi))
        if p.step == 0.:
            avg = width
        else:
            for cycle in range(m):
                a = (cycle+.5)/m-.5
                b = width/(2.*m)
                avg += (np.sin((a+b)*p.step)-np.sin((a-b)*p.step))/p.step
        total += float(first@avg)
    return 2.*total/count*clock.polarity*p.v*v/abs(v)


def refinements(points):
    for d, p, k in points:
        if k < 0 or p.factor != 1. or p.amps != d.small*.001 or p.axis.G == 8 or p.speed <= 0.:
            continue
        if p.speed != (2. if d.job == 'P' else 12.):
            continue
        want = p.amps*p.z+p.emf
        for name in ('none', 'second'):
            ref = threshold_voltage(d, p, want, name)
            for n in (1458, 43740, 524880):
                sample = direct_average(d, p, want, name, n)
                delta = (sample-ref)/p.z
                if n == 524880:
                    need(abs(delta) < .00005, 'Threshold and independent angular integral disagree')
                yield rounded(dict(model=d.model, job=d.job, mode=name, half_turn_points=n,
                    predicted_mA=((ref-p.emf)/p.z).real*1000.,
                    integrated_mA=((sample-p.emf)/p.z).real*1000.,
                    vector_error_mA=float(abs(delta)*1000.)))


def verify(folder=zero.face.LOC, record=False):
    reference(folder)
    points = list(sweep_points())
    rows = [r for d, p, k in points for r in evaluate(d, p, k)]
    summary = list(groups(rows))
    checks = list(refinements(points))
    need(len(checks) == 30, 'Angular cross-checks')
    need(len(rows) == 1960 and len(summary) == 35, 'Voltage coverage')
    doc = dict(source='https://github.com/mjbots/moteus', commit=zero.face.REV,
        authors='mjbots Robotic Systems, LLC and contributors', license='Apache-2.0',
        scope='Calculated timing using source constants. No firmware operation.',
        clock_sha256=CLOCK, cases=TRIALS, bus_V=37.8, angles=1458, inputs={}, tables={})
    for n in ('turn_voltage.py','sample_window.py','zero_codes.py','m4/step.c',
              'evidence/sample-window.json','evidence/zero-codes.json'):
        doc['inputs']['revc/'+n] = digest(HERE/n)
    for name, data in [('groups', summary), ('sweep', rows), ('mesh', checks)]:
        body = tab(data)
        save(EVIDENCE/('turn-voltage-'+name+'.csv'), body, record)
        doc['tables'][name] = data_hash(body.encode())
        print(name, len(data))
    save(EVIDENCE/'turn-voltage.json', canonical(doc), record)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder', type=Path, default=zero.face.LOC)
    parser.add_argument('--local', action='store_true', required=True)
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    verify(args.folder, args.record)
