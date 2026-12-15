"""Compare integer and fractional zero learning when the shaft is still.

Independent finite probability calculations. No purchased firmware execution,
current feedback, power stage, physical noise measurements or inferred torque.
"""
import argparse
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha1
import json
from itertools import product
import math
from pathlib import Path
import re
import numpy as np

from . import buyer_interface as face, frontend, m4zero
from .baseline import rounded, tab, save
from .held import HERE, EVIDENCE, canonical, digest, data_hash, need

COUNT = 256
FOC = 'ed8f863c4849cf2a6e1e7262ad2c3a5f936491100c296b2abae2fe5da7518eaa'
ANGLES = {0: ((0, 1, -1), math.sqrt(3.)), 90: ((-2, 1, 1), 3.)}
OFFSETS = {'center': (0., 0., 0.), 'common': (.375, .375, .375),
           'shift': (.375, 0., -.25), 'near': (-1./256., 0., 0.)}
METHODS = ('integer', 'fraction')
WIDTHS = (0., .125, .5)


@dataclass(frozen=True)
class Pathway:
    model: str
    job: str
    gain: int
    step: float  # mA per code
    switching: int
    update: int
    groups: int

    @property
    def small(self):
        return 5. if self.job == 'P' else 50.

    @property
    def limit(self):
        return .4 * self.small


def designs():
    for k in ('P', 'H'):
        for name, gain in product(('c1',) if k == 'P' else ('x1', 'n1'), (20, 40)):
            d = face.limit(name, gain=gain)
            yield Pathway(name, k, gain, d['mA_per_code'], d['rate_Hz'], d['interrupt_Hz'], 1)
        f = frontend.Test(frontend.drive(k, 'observe', 3, 'zero',
            option='spread' if k == 'P' else 'middle', speed=0.))
        yield Pathway('custom', k, 50, 3300./(4096.*f.scale), 60000, 20000, f.run.n)


def audit(files):
    def compact(name):
        return re.sub(r'\s+', '', re.sub(r'//[^\n]*', '', files['fw/' + name]))

    a = compact('bldc_servo.cc')
    h = compact('bldc_servo_structs.h')
    need('constexprintkCalibrateCount=256;' in a and m4zero.LENGTH == COUNT
         and 'if(calibrate_count_<kCalibrateCount)' in a, 'Zero count changed')
    for i in (1, 2, 3):
        n = f'calibrate_adc{i}_'
        v = f'adc_cur{i}_'
        need(f'uint32_t{n}=0;' in a and f'{n}+=status_.{v}raw;' in a
             and f'constuint16_tnew_adc{i}_offset={n}/kCalibrateCount;' in a
             and f'status_.{v}offset=new_adc{i}_offset;' in a
             and f'(status_.{v}raw-status_.{v}offset)*adc_scale_;' in a
             and f'uint16_t{v}raw=0;' in h and f'uint16_t{v}offset=2048;' in h,
             f'Recheck calibration channel {i}')
    need('DqTransformdq{sin_cos,cur_a,cur_b,cur_c};' in compact('bldc_servo_control.h')
         and 'kSqrt3_4=0.86602540378f;' in compact('math.h'), 'Angle convention changed')


def check_source(folder):
    src = face.inputs(folder)
    face.firmware(src)
    audit(src)
    path = folder / 'pinned/fw/foc.h'
    raw = path.read_bytes()
    need(digest(path) == FOC, 'Transformation changed')
    tree = json.loads((folder/'moteus-tree.json').read_text())
    key = next(v for v in tree['tree'] if v['path'] == 'fw/foc.h')
    need(len(raw) == key['size'] and
         sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest() == key['sha'], 'Blob')
    return {n: data_hash(t.encode()) for n, t in src.items() if n.startswith('fw/')} | {'fw/foc.h': FOC}


def convert(raw, method):
    """Learn a reference in code units, relative to midscale."""
    need(method in METHODS and len(raw) == COUNT and all(type(v) is int and 0 < v < 4095
         for v in raw), 'Missing or invalid measured zero')
    s = sum(raw)
    return (s // COUNT if method == 'integer' else s / COUNT) - 2048


def noise_cdf(x, width):
    """Noise is the sum of two independent uniforms from -width to +width."""
    if x <= -2.*width:
        return 0.
    if x >= 2.*width:
        return 1.
    return ((2.*width+x)**2/(8.*width**2) if x < 0.
            else 1. - (2.*width-x)**2/(8.*width**2))


def readings(position, width):
    need(0. <= width <= .5 and math.isfinite(position), 'Code coordinates')
    c = math.floor(position+.5)
    if width == 0.:
        return c, np.array([1.])
    # Support is at most one whole code either side of the nearest integer.
    l, r = (noise_cdf(c+d-position, width) for d in (-.5, .5))
    return c-1, np.array([l, r-l, 1.-r])


def mean_variance(x, width):
    start, mass = readings(x, width)
    k = np.arange(len(mass))+start
    mean = float(k @ mass)
    return mean, float((k-mean)**2 @ mass)


@lru_cache(maxsize=256)
def trained(bias, width, method):
    """Distribution of the stored offset in units of one 256th of a code."""
    need(method in METHODS and abs(bias) <= .5, 'Calibration range')
    first, mass = readings(bias, width)
    n = 1
    while n < COUNT:
        mass = np.convolve(mass, mass)
        n *= 2
    need(n == COUNT and abs(mass.sum()-1.) < 1.e-10, 'Lost calibration probability')
    if method == 'integer':
        # Preserve the exact floor on raw unsigned numbers, even below midscale.
        bins = np.arange(len(mass)) // COUNT
        sums = np.bincount(bins, weights=mass)
        mass = np.zeros((len(sums)-1)*COUNT+1)
        mass[::COUNT] = sums
    return first*COUNT, mass


def distribution(angle, offsets, width, method):
    coeff, norm = ANGLES[angle]
    lower, p = 0, np.array([1.])
    for a, b in zip(coeff, offsets, strict=True):
        if not a:
            continue
        start, mass = trained(b, width, method)
        lower += a*start + min(a, 0)*(len(mass)-1)
        stretched = np.zeros((len(mass)-1)*abs(a)+1)
        stretched[::abs(a)] = mass[::-1] if a < 0 else mass
        p = np.convolve(p, stretched)
    need(abs(p.sum()-1.) < 1.e-10 and min(p) >= 0., 'Lost joint probability')
    return (lower+np.arange(len(p)))/(COUNT*norm), p


def analyze(d, angle, offset, width, method):
    coeff, norm = ANGLES[angle]
    rotation = np.array(coeff)/norm
    stored, prob = distribution(angle, OFFSETS[offset], width, method)
    for command in (-d.small, 0., d.small):
        phase = 1.5*rotation*command/d.step
        raw = [mean_variance(t+b, width) for t, b in zip(phase, OFFSETS[offset], strict=True)]
        observed = float(rotation @ [v[0] for v in raw])
        variance = float((rotation**2) @ [v[1] for v in raw])
        residual = (observed-stored)*d.step - command
        tolerance = d.limit + .005*abs(command)
        samples = d.groups*d.update//20  # 50 ms
        def chance(c):
            return float(prob[c].sum())
        yield rounded(dict(job=d.job, model=d.model, gain=d.gain, code_mA=d.step,
            angle_deg=angle, offset=offset, half_uniform_codes=width, zero=method,
            request_mA=command, tolerance_mA=tolerance,
            mean_bias_mA=float(residual@prob), rms_bias_mA=math.sqrt(float(residual**2@prob)),
            miss_probability=chance(abs(residual)>tolerance+1.e-10),
            reversed_probability=chance((residual+command)*command < -1.e-9),
            spread_50ms_mA=d.step*math.sqrt(variance/samples), samples=samples))


def examples(d):
    # A single low sample on phase A during calibration, then a steady input.
    a = [2048]*(COUNT-1) + [2047]
    for name in METHODS:
        zero = convert(a, name)
        for request in (0., d.small, -d.small):
            phase = np.array([-1., .5, .5])*request
            raw = np.floor(.5+phase/d.step)
            report = float(np.array([-2., 1., 1.]) @ (raw-[zero, 0., 0.])*d.step/3.)
            yield rounded(dict(job=d.job, model=d.model, gain=d.gain, step_mA=d.step,
                zero=name, learned_A_codes=zero, true_mA=request, reading_mA=report,
                error_mA=report-request, centered_no_change=int(np.all(raw == 0)),
                trim_only_bound_mA=d.step*2./3.*(COUNT-1)/COUNT if name=='integer' else 0.))


def verify(folder=face.LOC, record=False):
    upstream = check_source(folder)
    paths = list(designs())
    trials = [r for d in paths for a, b, w, m in product(ANGLES, OFFSETS, WIDTHS, METHODS)
              for r in analyze(d, a, b, w, m)]
    examples_table = [r for d in paths for r in examples(d)]
    need(len(trials) == 1152 and len(examples_table) == 48, 'Reader coverage')
    doc = dict(source='https://github.com/mjbots/moteus', commit=face.REV, tree=face.TREE,
               authors='mjbots Robotic Systems, LLC and contributors', license='Apache-2.0',
               scope='Published arithmetic compared by independent calculation. No firmware execution.',
               measured=False, upstream=upstream, offsets=OFFSETS, count=COUNT, tables={},
               axes=[vars(d) for d in paths], inputs={})
    for n in ('zero_codes.py','buyer_interface.py','frontend.py','m4zero.py','m4/step.c',
              'evidence/buyer-interface.json'):
        doc['inputs']['revc/'+n] = digest(HERE/n)
    for name, rows in [('trials', trials), ('example', examples_table)]:
        body = tab(rows)
        save(EVIDENCE/('zero-codes-'+name+'.csv'), body, record)
        doc['tables'][name] = data_hash(body.encode())
        print(name, len(rows))
    save(EVIDENCE/'zero-codes.json', canonical(doc), record)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder', type=Path, default=face.LOC)
    parser.add_argument('--local', action='store_true', required=True)
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    verify(args.folder, args.record)
