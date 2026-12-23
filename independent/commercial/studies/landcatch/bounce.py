"""Why do caught legs keep bouncing? The same 48 'tune' machines with and without the brake, with either block. OUR SIMULATION, 1.8 m/s. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.landcatch.bounce"""
import json
from . import fail, model as M, study as S
TR = fail.real('TR76-46')


def late(p, m, g): M.brake(p, m, g); p['B_T0'] += .3; p['B_T1'] += .3      # the same brake, ordered 300 ms later


SETS = {'windings + 25 mm block': M.both(M.short, M.bumper), 'windings + TR76-46': M.both(M.short, TR), 'brake + windings + 25 mm block': M.both(M.brake, M.short, M.bumper), 'brake + windings + TR76-46': M.both(M.brake, M.short, TR), 'brake 300 ms later + windings + TR76-46': M.both(late, M.short, TR)}


def rows(units=range(48), names=tuple(SETS)):
    out = []
    for n in names:
        for k in (1, 3): r = S.worst('tune', units, 1.8, k, SETS[n], lambda p, m: p.update(H=4e-5, TEND=p['TEND'] + .3)); out.append(dict(concept=n, v=1.8, kind=k, n=r['n'], count=dict(zip(S.ORDER, S.count(r))), leg=max(r['leg'])))
    return out


if __name__ == '__main__':
    r = rows(); (M.HERE / 'results/bounce.json').write_text('[\n' + ',\n'.join(json.dumps(x) for x in r) + '\n]\n'); [print(x) for x in r]
