"""Does each fix survive softer and harder objects, with one set of gains for all of them? Cable finger, noise 2.1 codes unless named.
Run from the repository root with PYTHONPATH=. : independent/commercial/bin/light python3 -B -m independent.commercial.studies.quiethw.robust CASE [drive]
SPDX-License-Identifier: MIT. Our simulation; `drive` repeats the chosen gains on vendor code. Gains chosen on the fast simulator from the full grid,
4 development units at each of four object stiffnesses together. Scored on 24 selection units (fast) or confirmation units 60 to 71 (drive)."""
import json, sys
import numpy as np
from independent.commercial.studies.quiethw import core as Q, need, options

T = Q.T; FILE = Q.build.HERE / 'robust.json'; HARD = (800., 2500., 8000., 20000.); noisy = lambda a, c=2.1: dict(white=c * a, lsb=a); A = Q.CODE[20]
# name: option whose board and place apply, sensor, current trouble
CASES = {'stock': ('law', A, 2.1), 'gain40': ('law gain40', A / 2, 2.1), 'shunt10 gain40': ('shunt10 gain40', A / 10, 2.1), 'shunt20 gain40': ('shunt20 gain40', A / 20, 2.1),
         'gain40 avg8': ('gain40 avg8', A / 2, 2.1), 'gain40 avg8, 4.5 codes': ('gain40 avg8', A / 2, 4.5), 'shunt20': ('shunt10', A / 10, 2.1), 'shunt20 gain40, 4.5 codes': ('shunt20 gain40', A / 20, 4.5), 'button': ('button', A, 2.1), 'button shunt20 gain40': ('button', A / 20, 2.1), 'Revision E sensing': ('law', 5. / 4096 / .25 / options.LEAD**.5, 2.1), 'perfect current': ('law', 0, 0)}   # Revision E: 4.9 mA codes, 75 readings a lead averaged. Only its assumed noise in the fast simulator, NOT its code: studies/quietfw/equal.py runs that


def pick(base, act):
    best = (1e9, None)
    for g in need.grid('button'):
        c = 0.
        for i in range(4):
            for k in HARD:
                x = T.unit('force', 'cable', 'development', i, hard=k); c += T.cost('force', T.trial('force', x, Q.law('force', 'cable', {**base, **g}, x), lambda x, p, free: Q.quick(x, p, **act))) / 16
            if c > best[0]: break
        else: best = (c, g)
    return best[1]


def rows(name, drive):
    opt, a, codes = CASES[name]; o = options.OPT[opt]; act = dict(white=a * codes) if 'Revision' in name else dict(white=a * codes / 8**.5, lsb=a) if 'avg8' in name else noisy(a, codes) if a else dict(ideal=1); sensor = o['b'] if o['b'] is options.BTN else options.LAW
    base = {**sensor, **Q.PLACE[o.get('place', 'local')], 'loop_hz': 30000}; out = []
    if drive: g = next(r['gains'] for r in need.load(FILE) if r['option'] == name and r['code'] == 'fast simulator')
    else: g = pick(base, act)
    codes /= 8**.5 if 'avg8' in name else 1; hw = dict(gain=40 if 'gain40' in name else 20, shunt=.02) if 'shunt20' in name else dict(gain=o.get('gain', 20), shunt=o.get('shunt'))
    for k in HARD:
        s = []
        for i in options.UNITS if drive else range(24):
            x = T.unit('force', 'cable', 'confirmation' if drive else 'selection', i, hard=k); s.append(T.trial('force', x, Q.law('force', 'cable', {**base, **g}, x), lambda x, p, free: Q.drive('moteus', x, p, codes, **hw) if drive else Q.quick(x, p, **act)))
        out.append(dict(task='force', option=name, code='vendor code' if drive else 'fast simulator', object_n_per_m=k, ok=sum(z['ok'] for z in s), n=len(s), swing50_mn=round(float(np.median([z['wobble'] for z in s])), 2), gains=g))
    return out


if __name__ == '__main__':
    r = rows(sys.argv[1], 'drive' in sys.argv[2:]); need.merge(FILE, r, lambda r: (r['option'], r['code'], r['object_n_per_m'])); print(sys.argv[1:], [(z['ok'], z['swing50_mn']) for z in r], *r[0]['gains'].values())
