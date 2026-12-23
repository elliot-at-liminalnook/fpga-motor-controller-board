"""How far do the best sets carry when our own assumptions are wrong? OUR SIMULATION on 'again' machines 3000 to 3099: not used anywhere else. SPDX-License-Identifier: MIT

A reviewer showed that the first round leaned on three kind assumptions: a sprung foot, a motor that pushes the wrong way with only 42 A, and a notice within 17 ms. Here each is broken on purpose.

    ... rough SPEED [LO HI [split]]     one part;  ... rough join     all parts to results/rough.json"""
import json, sys
from . import built, fail, model as M, study as S
SETS = {c: c for c in ('planned brake + rubber block', 'windings + rubber block', 'windings + spring + rubber block', 'damper + rubber block')} | {built.NAME: built.FIT}
SPLIT = {'only TR76-46': fail.real('TR76-46'), 'windings + TR76-46': M.both(M.short, fail.real('TR76-46'))}      # added after the first look, on the same machines: which part of the full set does the work?
AIR = .16      # s of flight before the touch, for faults planted in the air


def amps(a): return lambda p, m: p.update(F_WRONG=a * m['kt'] * m['nr'])
def notice(s): return lambda p, m: p.update(TDET=s, TEND=p['TFAULT'] + s + .7)
def stiff(p, m): p.update(KPL=3e5)
def hard(p, m): p.update(KPL=3e5, KGND=4 * p['KGND'])
CASES = {      # name: (fault kinds, change)
    'as scored': ((1, 3, 4), None), 'stiff foot': ((1, 3, 4), stiff), 'stiff foot, floor 4 x harder': ((1, 3, 4), hard),
    '60 A the wrong way': ((3,), amps(60)), '100 A the wrong way': ((3,), amps(100)), '140 A the wrong way': ((3,), amps(140)), 'noticed after 30 ms': ((3,), notice(.030)), 'noticed after 60 ms': ((3,), notice(.060)), 'fault in the last 160 ms of flight': ((1, 3, 4), 'air')}


def part(v, units, names=tuple(CASES), sets=SETS):
    rows = []
    for name in names:
        kinds, f = CASES[name]
        for c, fit in sets.items():
            for k in kinds:
                if f == 'air': r = airborne(units, v, k, fit)
                else: r = S.worst('again', units, v, k, fit, lambda p, m: (p.update(H=4e-5), f and f(p, m)))
                r['concept'] = f'{name} | {c}'; rows.append(r)
    return rows


def airborne(units, v, kind, fit):
    """The same landing, but watched from AIR seconds before the touch; the eight moments are spread over the flight."""
    def tweak(j):
        def f(p, m): v0 = v - M.G * AIR; t = AIR * (j + m['late']) / S.MOMENTS; p.update(H=4e-5, V0=v0, GAP=v0 * AIR + M.G * AIR**2 / 2, TFAULT=t, TEND=AIR + .7 + p['TDET'])
        return f
    return S.gather([M.lanes('again', units, v, kind, fit, tweak(j)) for j in range(S.MOMENTS)], units, v, kind, fit)


if __name__ == '__main__':
    if sys.argv[1] == 'join': [print(r['concept'], r['v'], S.KIND[r['kind']], r['n'], r['count'], 'leg', r['leg'], 'plate', r['plate'], 'A', r['amps']) for r in S.merge('rough.json', 'rough-*.json')]
    else:
        v = float(sys.argv[1]); lo, hi = map(int, sys.argv[2:4]) if len(sys.argv) > 2 else (3000, 3100); more = sys.argv[4:] == ['split']; (M.OUT / 'parts').mkdir(parents=True, exist_ok=True); (M.OUT / 'parts' / f"rough-{v}-{lo}{'-split' * more}.json").write_text(json.dumps(part(v, range(lo, hi), sets=SPLIT if more else SETS)))
