"""Draws the machine that plays the hardware, and seals it. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.benchday.hidden STREAM LIST        LIST: a file, "number kind" a line. Writes build/benchday/STREAM/NUMBER/sealed.json and prints the checksums

A program of its own, run once BEFORE the kit: the kit's process gets a stream and a number, never the kind. For the confirmation machines the checksums are stored in results/frozen.json before the first of them is played.
"KIND, slight" draws from just outside what a healthy joint may have, where a judge finds it hard.
The nominal joint and its spread are joint/outside/data.py heavy(); the kinds below are OUR CHOICE of what can go wrong on a first bench day."""
import copy, hashlib, json, sys, zlib
from pathlib import Path
import numpy as np
from ...bench import bm
from ...joint.outside import data
KINDS = {'healthy': 'nothing wrong', 'wrong gear': 'another ratio than the label says', 'swapped lead': 'two motor leads exchanged after the drive was set up', 'slipping coupling': 'the coupling after the gears gives way at VALUE N.m', 'weak brake': 'the brake holds VALUE N.m', 'slow brake': 'the brake needs VALUE s to grip',
         'loose magnet': 'the motor magnet slips on its shaft by VALUE rad when the motor turns round quickly', 'noisy supply': 'the bench supply jumps by VALUE W, and has a thin lead', 'other form': 'gear that stiffens under load, drag that grows with speed, friction that changes round the turn: not the form the kit fits',
         'bent flange': 'the torque flange reads VALUE times the truth', 'weak magnets': 'the motor makes VALUE times its rated torque per ampere', 'wide play': 'VALUE rad of play', 'drive misreads': 'the drive reads VALUE times its true current', 'drive deaf': 'the drive goes on when the robot computer falls silent: our permission rule is missing'}


SLIGHT = {'slipping coupling': (40., 70.), 'weak brake': (2.9, 3.6), 'slow brake': (.032, .045), 'loose magnet': (.002, .010), 'noisy supply': (50., 250.), 'bent flange': (.03, .12), 'weak magnets': (.88, .97), 'wide play': (.030, .045), 'drive misreads': (.03, .12)}      # the last pair as shares off


def draw(stream, i, kind):
    kind, _, slight = kind.partition(', '); near = SLIGHT[kind] if slight else None
    g = np.random.default_rng([bm.SEEDS[stream], i, zlib.crc32(b'bench day')]); u = lambda a, b: float(g.uniform(a, b)); m = copy.deepcopy(data.heavy((stream, i))); j, more, v = m['joint'], {}, None; off = lambda r: 1 + u(*r) * (1 if g.random() < .5 else -1)
    m['supply'].update(neighbour_w=('rest',)); m['brake']['squeezed'] = False; j['drive'] = 'moteus_x1'; more['bench_v'] = u(23.7, 24.3)
    if kind == 'wrong gear': v = [9., 12., 16., 20., 25.][int(g.integers(5))]; j['gear']['ratio'] = v
    elif kind == 'swapped lead': more['swap'] = 1
    elif kind == 'slipping coupling': v = more['slip'] = u(*near or (6., 40.))
    elif kind == 'weak brake': v = m['brake']['nm'] = u(*near or (1., 3.3))
    elif kind == 'slow brake': v = m['brake']['grip_s'] = u(*near or (.045, .110))
    elif kind == 'loose magnet': v = more['magnet'] = u(*near or (.01, .25)) * (1 if g.random() < .5 else -1)
    elif kind == 'noisy supply': v = more['jump_w'] = u(*near or (250., 900.)); more['jump_hz'] = u(30., 300.); m['supply']['batt_ohm'] = u(.08, .25)
    elif kind == 'other form': more.update(soft_rad=u(.002, .008), soft_nm=u(1.5, 6.), ripple_nm=u(.5, 2.5), ripple_n=int(g.integers(3, 30))); m['load']['drag'] = u(.3, 1.5)
    elif kind == 'bent flange': v = more['flange'] = off(near) if near else u(.70, .88) if g.random() < .5 else u(1.12, 1.35)
    elif kind == 'weak magnets': v = u(*near or (.70, .88)); j['motor']['kt_nm_a'] *= v; j['config']['kt_err'] = (1 + j['config']['kt_err']) / v - 1
    elif kind == 'wide play': v = j['gear']['backlash_rad'] = u(*near or (.045, .120))
    elif kind == 'drive misreads': v = more['reads'] = off(near) if near else u(.75, .88) if g.random() < .5 else u(1.12, 1.25)
    elif kind == 'drive deaf': more['deaf'] = 1
    elif kind != 'healthy': raise KeyError(kind)
    return dict(kind=kind, slight=bool(slight), value=v, stream=stream, unit=i, machine=m, more=more)


def seal(folder, name, d):
    f = Path(folder); f.mkdir(parents=True, exist_ok=True); p = f / f'{name}.json'; t = json.dumps(d, sort_keys=True)
    with open(p, 'x') as o: o.write(t)      # never drawn twice
    return p, hashlib.sha256(t.encode()).hexdigest()


def draw_all(out, stream, text):
    """-> {number: checksum of the sealed file}."""
    return {n: seal(Path(out) / stream / n, 'sealed', draw(stream, int(n), k))[1] for n, k in (x.split(' ', 1) for x in text.splitlines() if x and x[0] != '#')}


if __name__ == '__main__':
    from . import build
    for i, h in draw_all(build.OUT, sys.argv[1], Path(sys.argv[2]).read_text()).items(): print(i, h)
