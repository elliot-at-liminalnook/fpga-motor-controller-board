"""Can the available current readings recover a moving winding's mean?

A frame can repeat the same duty ratios for several switching periods.
An independent linear observer uses the available samples and known pulses.
This is a steady analytical screen, without the controller or analog circuit.
"""
import argparse
import cmath
from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import product
import math
import numpy as np

from . import buyer_motion as buyer, cycle_mean as cm, zero_codes as zero, joined
from .baseline import rounded, tab, save
from .held import HERE, EVIDENCE, canonical, digest, data_hash, need

wc = cm.wc
LAYOUTS = ('c1', 'x1', 'n1', 'custom')
# error in sample time, estimated L, estimated R, estimated supply, step conversion
CASES = {'linear': (0., 1., 1., 1., False), 'centered': (0., 1., 1., 1., True),
         'early': (-24., 1., 1., 1., True), 'late': (24., 1., 1., 1., True),
         'slow': (100., 1., 1., 1., True), 'wrong_L': (0., 1.10, 1., 1., True),
         'wrong_R': (0., 1., .80, 1., True), 'wrong_V': (0., 1., 1., .98, True),
         'combined': (24., 1.10, .80, .98, True)}


@dataclass(frozen=True)
class Schedule:
    repeats: int
    polarity: int
    times: tuple
    angle: float

    def __post_init__(self):
        need(self.repeats in (1, 3) and self.polarity in (-1, 1) and
             len(self.times) >= 2 and min(self.times) >= -.5 and max(self.times) <= 1. and
             self.times == tuple(sorted(set(self.times))) and math.isfinite(self.angle),
             'Unusable schedule')


@lru_cache(maxsize=16)
def schedule(d):
    if d.model != 'custom':
        # First reading of the interval, then the same instant in the next period.
        need(d.switching == d.update and d.groups == 1, 'Unmodeled commercial timing')
        return Schedule(1, 1, (0., 1.), 0.)
    k = d.job
    f = zero.frontend
    r = joined.setup(k, 3, 'spread' if k == 'P' else 8, 'zero', 0., 0., 'observed').run
    ticks = f.m.TICKS
    pitch = f.m.PULSE
    need(r.n == d.groups and r.carrier*d.update == d.switching and
         ticks*d.update == pitch and ticks % (8*r.n) == 0, 'Custom timing')
    # An effective pure delay, including half the no-drive time between pulses.
    # Numerically aligned with the linear, low-frequency approximation only.
    bridge = f.ranges.Rig(k).params()['delay_ns']*1.e-9 + 5./pitch
    age = r.shift/ticks + (r.lag*1.e-9 + bridge)*d.update
    return Schedule(r.carrier, -1, tuple((j+.5)/r.n-age for j in range(r.n)), .5-age)


@lru_cache(maxsize=32)
def motor(d, gear):
    u = wc.loaded(d.job, gear, 'region' if d.model == 'custom' else 'buy', 9).motor
    if d.model != 'custom':
        # Apply the n1 reader to exactly the same H load as the x1.
        u = replace(u, util=buyer.usable(d.model, d.switching, d.gain))
    need(u.G == gear, 'Transmission changed')
    return u


def voltage_frame(p, sign, clock, mid):
    """Center high pulses, or center their complementary low intervals."""
    v = sign*p.amps*p.z+p.emf
    need(abs(v)*math.sqrt(3.) <= p.v*p.axis.util, 'Outside duty range')
    legs = np.real(v*mid)
    neutral = .5*(legs.max(axis=1)+legs.min(axis=1))
    return .5+clock.polarity*(legs-neutral[:, None])/p.v


def response(width, clock, a, scale, t):
    """Stationary current due only to pulses from frame start, in A."""
    m = clock.repeats
    need(0. <= t <= 1.1, 'Pulse time')
    # Each leg receives a signed step at each edge. Remove the common voltage.
    x = np.zeros_like(width)
    for k in range(m):
        centered = t-(k+.5)/m
        h = .5*width/m
        x += (np.exp(-a*np.maximum(centered-h, 0.)) -
              np.exp(-a*np.maximum(centered+h, 0.)))
    return clock.polarity*scale*(x-x.mean(axis=1, keepdims=True))


def forced(w, prev, clock, a, scale, t):
    """The first readings of a control window can belong to its preceding frame."""
    if t < 0.:
        return (response(prev, clock, a, scale, 1.+t) -
                math.exp(-a*t)*response(prev, clock, a, scale, 1.))
    if t > 1.:
        need((t-1.)*2*clock.repeats < 1.-w.max(), 'Beyond quiet interval')
    return response(w, clock, a, scale, t)


def volt_integral(mid, w, clock, angle, bus):
    """Exact rotating average voltage from the width of every rectangular pulse."""
    m = clock.repeats
    repeats = np.sinc(angle/math.tau)/np.sinc(angle/(m*math.tau))
    legs = clock.polarity*bus*repeats*w*np.sinc(w*angle/(math.tau*m))
    return cm.project(legs, mid, 0.)


@dataclass
class Frame:
    p: wc.Point
    clock: Schedule
    mid: np.ndarray
    width: np.ndarray
    previous: np.ndarray
    y: np.ndarray

    @classmethod
    def make(cls, p, clock, direction=1, n=243):
        need(n%2 and n%3 == 0 and n >= 15 and direction in (-1, 1), 'Motion grid')
        mid = np.exp((1j*math.tau/n)*np.arange(n))[:, None]*wc.PHASES
        w = voltage_frame(p, direction, clock, mid)
        prev = voltage_frame(p, direction, clock, cmath.exp(-1j*p.step)*mid)
        b = response(w, clock, p.a, p.v/p.axis.Rs, 1.)
        denominator = np.exp(1j*p.step*np.fft.fftfreq(n, 1./n))-math.exp(-p.a)
        y = np.fft.ifft(np.fft.fft(b, axis=0)/denominator[:, None], axis=0)
        need(np.max(abs(y.imag)) < 1.e-8 and np.max(abs(y.real.sum(axis=1))) < 1.e-8,
             'Inconsistent steady solution')
        return cls(p, clock, mid, w, prev, y.real)

    def sample(self, t):
        p = self.p
        k = forced(self.width, self.previous, self.clock, p.a, p.v/p.axis.Rs, t)
        rotation = self.mid*cmath.exp(1j*p.step*(t-.5))
        return math.exp(-p.a*t)*self.y+k-np.real(p.emf/p.z*rotation)

    def truth(self):
        # Direct work balance in the rotating frame, over the angular ensemble.
        v = volt_integral(self.mid, self.width, self.clock, self.p.step, self.p.v)
        return (v.mean()-self.p.emf)/self.p.z


def weights(z, times):
    """Reproduce the interval integral of the exponential and the constant."""
    h = np.exp(-z*np.array(times))
    avg = h.mean()
    c = h-avg
    power = float(np.vdot(c, c).real)
    need(power > 1.e-12, 'No separation in sample times')
    return 1./len(h) + np.conj(c)*((-np.expm1(-z)/z-avg)/power)


def estimate(mid, width, prev, clock, samples, resistance, L, volts, rate, theta):
    """Estimate one complete frame without the command, initial state or magnet strength."""
    need(resistance > 0. and L > 0. and volts > 0. and rate > 0. and
         len(samples) == len(clock.times) and all(s.shape == mid.shape and
         np.all(np.isfinite(s)) for s in samples), 'Estimator samples')
    a = resistance/(L*rate)
    z = complex(a, theta)
    scale = volts/resistance
    w = weights(z, clock.times)
    integrated = volt_integral(mid, width, clock, theta, volts)/(L*rate)
    end = response(width, clock, a, scale, 1.)
    result = (integrated-cm.project(end, mid, .5*theta))/z
    for u, t, sample in zip(w, clock.times, samples, strict=True):
        y = sample-forced(width, prev, clock, a, scale, t)
        result += u*cm.project(y, mid, theta*(t-.5))
    return result

def evaluate(d, frame, case):
    delay, L, R, V, quantize = CASES[case]
    p = frame.p
    samples = []
    for t in frame.clock.times:
        raw = frame.sample(t+delay*p.hz*1.e-9)
        if quantize:
            raw = np.floor(.5+raw*(1000./d.step))
            need(np.max(abs(raw)) < 2047, 'Reading out of range')
            raw *= d.step/1000.
        samples.append(raw)
    mean = frame.truth()
    angle = p.step*(frame.clock.angle-.5)
    raw = cm.project(np.mean(samples[:d.groups], axis=0), frame.mid, angle)
    corrected = estimate(frame.mid, frame.width, frame.previous, frame.clock, samples,
                         p.axis.Rs*R, p.inductance*L, p.v*V, p.hz, p.step)
    difference = corrected.mean()-mean
    if not quantize:
        need(abs(difference) < 1.e-8, 'Unexplained observer bias')
    limit = d.limit+.005*p.amps*1000.
    def reversal(v):
        return int(abs(mean.real) > .001 and abs(v) > .001 and mean.real*v < 0.)
    return dict(actual_mA=float(mean.real*1000.), limit_mA=limit,
        raw_mA=float(raw.mean().real*1000.), estimate_mA=float(corrected.mean().real*1000.),
        raw_error_mA=float((raw.mean()-mean).real*1000.), bias_mA=float(difference.real*1000.),
        raw_miss=int(abs(raw.mean().real-mean.real)*1000. > limit),
        miss=int(abs(difference.real)*1000. > limit), raw_sign=reversal(raw.mean().real),
        wrong_sign=reversal(corrected.mean().real),
        raw_spread_mA=float(raw.real.std()*1000.), estimate_spread_mA=float(corrected.real.std()*1000.))


def points():
    for d in zero.designs():
        if d.model not in LAYOUTS:
            continue
        for gear, factor in ([(10, 1.)] if d.job == 'P' else product((8, 12), (1., .55))):
            for speed, direction in product((1, -1), (-1, 0, 1)):
                p = wc.Point(motor(d, gear), 37.8, d.update, d.small*abs(direction)*.001,
                             (2. if d.job == 'P' else 12.)*speed, factor)
                yield d, p, direction


def compare(d, p, direction, n=729, cases=CASES):
    clock = schedule(d)
    f = Frame.make(p, clock, direction or 1, n)
    for name in cases:
        yield rounded(dict(model=d.model, job=d.job, gear=int(p.axis.G), gain=d.gain,
            PWM_Hz=d.switching, update_Hz=p.hz, speed_rad_s=p.speed, L_uH=p.inductance*1.e6,
            R_mohm=p.axis.Rs*1.e3, bus_V=p.v, request_mA=d.small*direction, case=name,
            angles=n, **evaluate(d, f, name)))


def summaries(rows):
    for job, name, gain in sorted({(r['job'], r['model'], r['gain']) for r in rows}):
        for case in CASES:
            g = [r for r in rows if (r['job'],r['model'],r['gain'],r['case']) == (job,name,gain,case)]
            yield rounded(dict(job=job, model=name, gain=gain, case=case, trials=len(g),
                delivered_misses=sum(abs(r['actual_mA']-r['request_mA']) > r['limit_mA'] for r in g),
                raw_misses=sum(r['raw_miss'] for r in g), misses=sum(r['miss'] for r in g),
                raw_wrong=sum(r['raw_sign'] for r in g), wrong=sum(r['wrong_sign'] for r in g),
                max_raw_error_mA=max(abs(r['raw_error_mA']) for r in g),
                max_error_mA=max(abs(r['bias_mA']) for r in g)))


def mesh_test(points, rows):
    for d, p, direction in points:
        if p.speed < 0 or direction != 1:
            continue
        for case in ('centered', 'combined'):
            ref, = [r for r in rows if r['job'] == d.job and r['model'] == d.model
                    and r['gain'] == d.gain and r['gear'] == p.axis.G and r['case'] == case
                    and abs(r['L_uH']-p.inductance*1.e6) < 1.e-6 and r['speed_rad_s'] > 0.
                    and r['request_mA'] > 0.]
            finer, = compare(d, p, direction, 6561, [case])
            yield rounded(dict(job=d.job, model=d.model, gain=d.gain, gear=int(p.axis.G),
                L_uH=p.inductance*1.e6, case=case, coarse=ref['angles'], fine=finer['angles'],
                delta_raw_mA=ref['raw_mA']-finer['raw_mA'],
                delta_estimate_mA=ref['estimate_mA']-finer['estimate_mA'],
                delta_actual_mA=ref['actual_mA']-finer['actual_mA'],
                change=int(any(ref[s] != finer[s] for s in ('miss','raw_miss','wrong_sign','raw_sign')))))


def verify(record=False):
    pts = list(points())
    rows = [r for d, p, k in pts for r in compare(d, p, k)]
    scales = list(mesh_test(pts, rows))
    summary = list(summaries(rows))
    need(len(rows) == 1242 and len(summary) == 72 and len(scales) == 46, 'Window coverage')
    doc = dict(inputs=wc.ins.inputs(), cases=CASES, sample_schedules={}, tables={},
               bus_V=37.8, upstream=zero.face.REV)
    for d in zero.designs():
        if d.model in LAYOUTS:
            doc['sample_schedules'][d.model+'_'+d.job] = vars(schedule(d))
    for name in ('sample_window.py', 'cycle_mean.py', 'winding_cycle.py', 'buyer_motion.py',
                 'zero_codes.py','frontend.py','ranges.py','joined.py','m4/live.cpp',
                 'evidence/zero-codes.json','evidence/cycle-mean.json','evidence/buyer-motion.json'):
        doc['inputs']['revc/'+name] = digest(HERE/name)
    for name, items in [('groups', summary), ('sweep', rows), ('mesh', scales)]:
        body = tab(items)
        save(EVIDENCE/('sample-window-'+name+'.csv'), body, record)
        doc['tables'][name] = data_hash(body.encode())
        print(name, len(items))
    save(EVIDENCE/'sample-window.json', canonical(doc), record)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record', action='store_true')
    verify(parser.parse_args().record)
