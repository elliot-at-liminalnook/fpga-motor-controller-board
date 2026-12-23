"""What if the catching part itself is missing, weak or a real catalogue size? OUR SIMULATION on 'again' machines: not the ones that chose sizes, not the scored ones. SPDX-License-Identifier: MIT

    ... fail LO HI SPEED     one part;  ... fail join     all parts to results/fail.json"""
import json, sys
from . import model as M, study as S
# Catalogue blocks: ACE TUBUS TS and TR data sheets, issue 08.2016, p. 99 and 101 tables: energy per hit, emergency energy, stroke; absorbed share 35-64 % (TS), 25-45 % (TR).
BLOCKS = {'TS35-19': (30.0, 36.0, .019, .35, .64), 'TR76-46': (34.5, 43.0, .046, .25, .45)}
# The sheets print a force curve for one size of each family only (dynamic, over 0.5 m/s). Points in mm and N, read off the pictures by pixel. The TR picture's stroke axis is labelled 0, 8, 16, 32, 44 at even
# spacing; read as an even 0 to 44 it gives 50 J at 31 mm, as the text beside it says, so 8 and 16 are taken as misprints.
CURVE = {'TR': (92.0, 57., ((15.4, 1633.), (30.8, 3167.), (38.5, 4300.), (42.4, 5000.))), 'TS': (63.0, 23., ((3.13, 2354.), (6.30, 3823.), (11.0, 5304.), (17.3, 5967.)))}
SPREAD = (.5, 1.25)      # [est] our size against the scaled curve: the low end is the straight line through rated energy and full stroke (half as stiff), the high end 25 % for cold, age and scaling


def points(name):
    """The family's printed curve scaled to this size: stroke by the ratio of full strokes, force so that the energy scales as the rated energies do. An ESTIMATE until ACE sends the real curve. Metres and newtons."""
    e, _, x, _, _ = BLOCKS[name]; e0, x0, pts = CURVE[name[:2]]; a = 1e3 * x / x0; return [(a * s * 1e-3, e / e0 / a * f) for s, f in pts]


def energy(pts, x):
    """Joules under a curve given by points, up to the squeeze x."""
    s, xa, fa = 0., 0., 0.
    for i, (xb, fb) in enumerate(pts):
        g = (fb - fa) / (xb - xa)
        if x <= xb or i == len(pts) - 1: return s + (fa + fa + g * (x - xa)) / 2 * (x - xa)
        s += (fa + fb) / 2 * (xb - xa); xa, fa = xb, fb


def real(name, spread=SPREAD):
    def f(p, m, g):
        _, _, x, a, b = BLOCKS[name]; q = float(g.uniform(*spread)); p.update(A_S=.065, TRAVEL=.065 + x, A_ETA=float(g.uniform(a, b)))
        for i, (s, n) in enumerate(points(name)): p[f'A_X{i + 1}'], p[f'A_F{i + 1}'] = s, q * n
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
