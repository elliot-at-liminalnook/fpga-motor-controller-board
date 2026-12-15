"""Compare two fractional timer implementations on the same ordered commands.

A native C calculation produces whole counts. Independent code integrates
rectangular leg voltages and computes exact frame means for a linear motor.
"""
import argparse
from contextlib import contextmanager
import cmath
import math
import numpy as np
from pathlib import Path
from tempfile import TemporaryDirectory

from . import turn_voltage as turn
from .held import HERE, WORK, EVIDENCE, digest, data_hash, canonical, need
from .baseline import rounded, tab, save
from .upstream import isolate

sw = turn.sw
COUNT, UNIT, FRAMES, WINDOW = 1400, 4096, 1600, 1000
MINIMUM, MAXIMUM = 112, 1288
CC = ['gcc', '-std=c11', '-O2', '-Wall', '-Wextra', '-Werror', '-fno-strict-aliasing',
      '-fsanitize=undefined', '-fno-sanitize-recover=undefined', 'carry_test.c', '-o', 'calculate']


def points():
    for d, p, k in turn.sweep_points():
        if d.model != 'custom' or p.amps > d.small*.001:
            continue
        # Zero speed has no angle ensemble. Challenge three distinct positions.
        for deg in ((0., 15., 30.) if p.speed == 0. else (17.,)):
            yield d, p, k, deg


def stimulus(d, p, direction, deg, n=FRAMES):
    need(p.hz == 20000 and turn.timer(d)[0] == COUNT and sw.schedule(d).polarity == -1,
         'Only the custom timing')
    mid = np.exp(1j*(np.arange(n)*p.step+math.radians(deg)))[:,None]*sw.wc.PHASES
    initial = sw.voltage_frame(p, direction, sw.schedule(d), mid)
    ideal = turn.shape(initial, p.step, 3, 'second')
    desired = np.floor((1.-ideal)*COUNT*UNIT+.5).astype(np.int64)
    need(desired.min() >= MINIMUM*UNIT and desired.max() <= MAXIMUM*UNIT, 'Voltage guard')
    return mid, desired


def package(inputs):
    words = []
    for x in inputs:
        need(x.ndim == 2 and x.shape[1] == 3 and x.dtype == np.int64 and
             np.min(x) >= MINIMUM*UNIT and np.max(x) <= MAXIMUM*UNIT, 'Untrusted pulse request')
        for mode in (1, 3):
            msg = np.zeros((len(x)+1, 4), '<u4')
            msg[1:,0] = mode
            msg[1:,1:] = x
            words.append(msg)
    return np.concatenate(words)


def audit(x, out, mode):
    need(mode in (1, 3) and out.shape == (len(x), 3, 3) and
         out.min() >= MINIMUM and out.max() <= MAXIMUM, 'Pulse bounds')
    # Independent reference. Round the entire prefix, then take first differences.
    exact = (mode*x).cumsum(axis=0, dtype=np.int64)
    counts = (exact+UNIT//2)//UNIT
    target = np.diff(counts, axis=0, prepend=0)
    v = out.astype(np.int64)
    need(np.array_equal(v[:,0], v[:,2]) and np.max(np.ptp(v, axis=1)) <= 1,
         'Asymmetric pulses')
    need(np.array_equal(v.sum(axis=1)*mode, target*3), 'Lost timer remainder')
    need(np.all(v[:,0] == v[:,1]) or mode == 3, 'Unexpected middle write')
    r = exact-counts*UNIT
    need(r.min() >= -UNIT//2 and r.max() < UNIT//2, 'Prefix discrepancy')
    return float(abs(r).max())/(UNIT*mode)


@contextmanager
def execute(inputs):
    raw = package(inputs)
    WORK.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix='carry-', dir=WORK) as directory:
        wd = Path(directory)
        for k in ('carry.h','carry_test.c'):
            (wd/k).write_bytes((HERE/'m4'/k).read_bytes())
        raw.tofile(wd/'in.bin')
        cc = isolate(['gcc', '--version'], wd, {}).stdout.splitlines()[0]
        isolate(CC, wd, {})
        job = isolate(['./calculate'], wd, {})
        n = 2*sum(map(len, inputs))
        need(not job.stderr and job.stdout == f'8192 remainder cases, {2*len(inputs)} resets, {n} applied sequences\n'
             and (wd/'out.bin').stat().st_size == n*36, 'C record length')
        data = np.fromfile(wd/'out.bin', '<u4').reshape(n,3,3)
        info = dict(compiler=cc, flags=CC, result=job.stdout.strip(), stimuli=digest(wd/'in.bin'),
                    response=digest(wd/'out.bin'))
        yield data, info


def records(p, mid, pulses, initial):
    """Mean over a control frame from the frame boundary and rotating voltage.

    Each of the three periods has its own symmetric on-times. Calculate the
    actual low intervals at their respective centers, removing the neutral.
    """
    need(pulses.shape == (len(mid),3,3) and np.isfinite(pulses).all()
         and np.min(pulses) >= MINIMUM and np.max(pulses) <= MAXIMUM,
         'Illegal time sequence')
    voltage = np.zeros(len(mid), complex)
    impulse = np.zeros_like(voltage)
    for j in range(3):
        low = 1.-pulses[:,j]/COUNT
        center = (j+.5)/3.
        area = -(p.v/3.)*low*np.sinc(p.step*low/(3.*math.tau))
        voltage += sw.cm.project(area, mid, p.step*(center-.5))
        end = -(2.*p.v/p.axis.Rs)*math.exp(-p.a*(1.-center))*np.sinh(low*(p.a/6.))
        impulse += sw.cm.project(end, mid, .5*p.step)
    decay = cmath.exp(-complex(p.a,p.step))
    impulse -= (1.-decay)*p.emf/p.z
    state = np.empty(len(mid)+1, complex)
    state[0] = initial
    for i in range(len(mid)):
        state[i+1] = decay*state[i]+impulse[i]
    avg = (voltage-p.emf-p.inductance*p.hz*np.diff(state))/p.z
    return avg, state, voltage


def score(d, p, direction, deg, mid, sequence, label, prefix):
    command = p.amps*direction
    avg, state, volts = records(p, mid, sequence, command)
    # Hand check against steady dc phase resistance plus endpoint flux change.
    if p.speed == 0.:
        legs = sequence[-WINDOW:].mean(axis=(0,1))*p.v/COUNT
        phase = sum((legs-legs.mean())*mid[-1].real)*(2./3.)
        total = (phase-p.inductance*p.hz*(state[-1]-state[-WINDOW-1]).real/WINDOW)/p.axis.Rs
        need(abs(avg[-WINDOW:].real.mean()-total) < 1.e-9, 'Stationary voltage balance')
    cum = np.cumsum(np.r_[0., (avg[-WINDOW:].real-command)*1000.])
    err = np.diff(cum)
    block = (cum[20:]-cum[:-20])/20.
    bias = float(err.mean())
    limit = d.limit+5.*p.amps
    band = np.fft.rfft(err-err.mean())/WINDOW
    return rounded(dict(job=d.job, mode=label, gear=int(p.axis.G), L_uH=p.inductance*1.e6,
        velocity_rad_s=p.speed, angle_deg=deg, request_mA=command*1000., prefix_ticks=prefix,
        mean_mA=command*1000.+bias, bias_mA=bias, limit_mA=limit, miss=int(abs(bias)>limit),
        rms_AC_mA=float(err.std()), band_20_100_mA=float(np.linalg.norm(band[1:6])*math.sqrt(2.)),
        worst_1ms_mA=float(abs(block).max()), worst_frame_mA=float(abs(err).max()),
        field_mean_mA=float(-avg[-WINDOW:].imag.mean()*1000.),
        carrier_changes=int(np.sum(sequence[:,0]!=sequence[:,1])),
        max_boundary_A=float(abs(state).max()),
        voltage_error_uV=float(abs(volts[-WINDOW:].mean()-command*p.z-p.emf)*1.e6)))


def groups(rows):
    for motor in ('P','H'):
        for motion in (False, True):
            for label in ('round','repeat','palindrome'):
                selected = [r for r in rows if r['job']==motor and r['mode']==label and
                            bool(r['velocity_rad_s'])==motion]
                yield rounded(dict(job=motor, moving=int(motion), mode=label, trials=len(selected),
                    misses=sum(r['miss'] for r in selected),
                    one_ms_out=sum(r['worst_1ms_mA']>r['limit_mA'] for r in selected),
                    **{k:max(abs(r[k]) for r in selected) for k in
                     ['bias_mA','rms_AC_mA','band_20_100_mA','worst_1ms_mA','worst_frame_mA']}))


def verify(record=False):
    pts = list(points())
    cases = [stimulus(*p) for p in pts]
    rows = []
    with execute([v[1] for v in cases]) as (out, meta):
        for i, (params, (mid, desired)) in enumerate(zip(pts, cases, strict=True)):
            n = i*2*FRAMES
            simple = np.repeat(((desired+UNIT//2)//UNIT)[:,None,:], 3, axis=1)
            rows.append(score(*params, mid, simple, 'round', None))
            for method, mode in [('repeat', 1), ('palindrome', 3)]:
                subset = out[n:n+FRAMES]
                n += FRAMES
                prefix = audit(desired, subset, mode)
                rows.append(score(*params, mid, subset, method, prefix))
    summary = list(groups(rows))
    need(len(pts) == 90 and len(rows) == 270 and len(summary) == 12, 'Carry coverage')
    doc = dict(inputs={}, bus_V=37.8, frames=FRAMES, window=WINDOW, unit=UNIT, count=COUNT,
               compiled=meta, tables={})
    for k in ('pulse_carry.py','m4/carry.h','m4/carry_test.c','turn_voltage.py','upstream.py',
              'evidence/turn-voltage.json'):
        doc['inputs']['revc/'+k] = digest(HERE/k)
    for name, items in [('groups', summary),('sweep', rows)]:
        body=tab(items)
        save(EVIDENCE/('pulse-carry-'+name+'.csv'), body, record)
        doc['tables'][name] = data_hash(body.encode())
        print(name,len(items))
    save(EVIDENCE/'pulse-carry.json',canonical(doc),record)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record', action='store_true')
    verify(parser.parse_args().record)
