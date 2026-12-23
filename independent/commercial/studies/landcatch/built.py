"""The set one would really fit: planned brake + tied windings + the catalogue block ACE TUBUS TR76-46. OUR SIMULATION. SPDX-License-Identifier: MIT

Written down before its only run in the second round: sizes as in frozen.json, block from fail.py, 200 machines nobody has used ('again' 1000 to 1199 of the new seed), 8 moments, a hit counted as in model.verdict().

    python3 -B -m independent.commercial.studies.landcatch.built SPEED ...      one part per speed;  ... built join"""
import json, sys
from . import fail, model as M, study as S
NAME = 'brake + windings + TR76-46'; UNITS = range(1000, 1200); FIT = M.both(M.brake, M.short, fail.real('TR76-46'))


def part(v, units=UNITS, kinds=(1, 2, 3, 4)):
    rows = [S.worst('again', units, v, k, FIT, lambda p, m: p.update(H=4e-5)) for k in kinds]
    for r in rows: r['concept'] = NAME
    return rows


if __name__ == '__main__':
    if sys.argv[1] == 'join': [print(r['v'], S.KIND[r['kind']], r['count'], r['hit_limits'], r['leg'], r['gear'], r['fold'], r['amps']) for r in S.merge('built.json', 'built-*.json')]
    else:
        for v in sys.argv[1:]: (M.OUT / 'parts' / f'built-{v}.json').write_text(json.dumps(part(float(v))))
