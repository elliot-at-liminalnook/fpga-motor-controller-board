"""Can the robot just land softly enough for the brake alone? OUR SIMULATION on 'again' machines, plus one pencil sum. SPDX-License-Identifier: MIT

    ... gait SPEED     one part;  ... gait join     all parts to results/gait.json"""
import json, sys
from . import model as M, study as S
SPEEDS = (.05, .2, .4, .6, .9)


def free_fold(delay, v):
    """Pencil: the fold a leg gains while nothing holds it. Body m and rotor r (seen at the foot) fall together: v t + g t^2 m / (m + r) / 2."""
    p = M.nominal(); m, r = p['MASS'], p['MROT']; return v * delay + M.G * delay**2 * m / (m + r) / 2


def pushed_fold(delay, v, foot=.40):
    """The same with the motor pulling the leg together at full torque all that time. The pull is far more than the foot's weight, so the foot leaves the floor and the leg folds as fast as motor and foot allow:
    v t + F t^2 / (mu + r) / 2 with mu = body and foot in series. A first version kept the foot on the floor and gave half of this; a test against the simulation found it."""
    p = M.nominal(); m, r = p['MASS'], p['MROT']; mu = m * foot / (m + foot); return v * delay + p['FMAX'] / (mu + r) * delay**2 / 2


def rows(speeds=SPEEDS, units=range(96)):
    out = []
    for v in speeds:
        for c in ('planned brake', 'magnet brake', 'windings'):
            for k in (1, 3): r = S.worst('again', units, v, k, c, lambda p, m: p.update(H=4e-5)); n = S.count(r); out.append(dict(concept=c, v=v, kind=k, n=r['n'], count=dict(zip(S.ORDER, n)), hit_limits=[round(100 * x, 1) for x in S.limits(n[4], r['n'])], fold=r['fold']))
    return out


if __name__ == '__main__':
    if sys.argv[1] != 'join': (M.OUT / 'parts' / f'gait-{sys.argv[1]}.json').write_text(json.dumps(rows((float(sys.argv[1]),)))); sys.exit()
    r = [x for v in SPEEDS for x in json.loads((M.OUT / 'parts' / f'gait-{v}.json').read_text())]; (M.HERE / 'results/gait.json').write_text('[\n' + ',\n'.join(json.dumps(x) for x in r) + '\n]\n')
    for x in r: print(x['concept'], x['v'], S.KIND[x['kind']], x['count'], x['hit_limits'], x['fold'])
    print('pencil, 30 ms at 0.2 m/s:', 1e3 * free_fold(.03, .2), 'mm; pushed for 17 + 30 ms:', 1e3 * pushed_fold(.047, .2), 'mm')
