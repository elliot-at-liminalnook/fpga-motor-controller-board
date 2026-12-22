"""What if the catching part itself is missing, weak or a real catalogue size? OUR SIMULATION on 'again' machines: not the ones that chose sizes, not the scored ones. SPDX-License-Identifier: MIT

    ... fail LO HI SPEED     one part;  ... fail join     all parts to results/fail.json"""
import json, sys
from . import model as M, study as S
# Catalogue blocks: ACE TUBUS TS and TR data sheets, issue 08.2016, p. 99 and 101 tables: energy per hit, stroke; absorbed share 35-64 % (TS), 25-45 % (TR).
# Straight-line stiffness through that one energy point, 2 E / x^2: an ESTIMATE, the makers' real curves are not straight.
BLOCKS = {'TS35-19': (30.0, 36.0, .019, .35, .64), 'TR76-46': (34.5, 43.0, .046, .25, .45)}


def stiffness(name): e, _, x, _, _ = BLOCKS[name]; return 2 * e / x**2


def real(name):
    def f(p, m, g): _, _, x, a, b = BLOCKS[name]; p.update(A_S=.065, TRAVEL=.065 + x, A_K=stiffness(name) * float(g.uniform(.8, 1.2)), A_ETA=float(g.uniform(a, b)))
    return f


B, W = M.both, M.w
CASES = {
    'windings + block': B(M.short, M.bumper), 'damper + block': B(M.damper, M.bumper), 'brake + block': B(M.brake, M.bumper),
    'only the block works': M.bumper, 'windings, block missing': B(M.short, M.longer), 'damper, block missing': B(M.damper, M.longer),
    'windings with one wire open + block': B(W(M.short, way=2.), M.bumper), 'windings tied 10 ms late + block': B(W(M.short, wait=(.008, .015)), M.bumper), 'windings through diodes + block': B(W(M.short, diode=1.02), M.bumper),
    'damper at half strength + block': B(W(M.damper, c=150.), M.bumper),
    'windings + TS35-19': B(M.short, real('TS35-19')), 'windings + TR76-46': B(M.short, real('TR76-46')), 'damper + TR76-46': B(M.damper, real('TR76-46')), 'only TR76-46': real('TR76-46')}

if __name__ == '__main__':
    if sys.argv[1] == 'join':
        rows = S.merge('fail.json', 'fail-*.json')
        for r in rows: print(f"{r['concept']:38s} {r['v']} {S.KIND[r['kind']]:12s} n{r['n']}", list(r['count'].values()), r['hit_limits'], 'leg', r['leg'], 'fold', r['fold'], 'block J', r['block_J'])
    else:
        lo, hi, v = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); rows = []
        for name, f in CASES.items():
            for k in (1, 3, 4): r = S.worst('again', range(lo, hi), v, k, f, lambda p, m: p.update(H=4e-5)); r['concept'] = name; rows.append(r); print(S.line(r), flush=True)
        (M.OUT / 'parts' / f'fail-{v}-{lo}.json').write_text(json.dumps(rows))
