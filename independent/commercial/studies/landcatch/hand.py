"""Pencil sums for each concept, and the same case in the simulation. Tolerances are stated here and tested. SPDX-License-Identifier: MIT

Each case is stripped to what the sum contains: hard floor, light foot, no gear friction or play unless named."""
import json, math
from . import fail, model as M
G = M.G


def bare(v=1.2, **kw): return M.nominal(v, **(dict(FOOT=.02, PLATE=.02, KPL=2e7, CPL=1200., KGND=2e7, CGND=4000., KGEAR=2e5, CGEAR=4e3, PLAY=0., FFIX=0., FLOAD=0., DRAG=0., GAP=1e-5, FMAX=0., KIND=1, TFAULT=0., TDET=0., H=1e-6, TEND=.4) | kw))


def cases():
    out = []; add = lambda name, hand, sim, tol, unit: out.append(dict(name=name, hand=round(hand, 4), sim=round(float(sim), 4), off_percent=round(float(100 * abs(sim / hand - 1)), 2), allowed_percent=tol, unit=unit))
    p = bare(); m, r = p['MASS'], p['MROT']; share = m / (m + r)
    # 1 nothing: the rotor must be spun up at touch-down, then both fall: v1^2 = (v0 m/(m+r))^2 + 2 g s m/(m+r)
    o, _ = M.trace(p); add('No catch: speed at the 65 mm stop', math.sqrt((1.2 * share)**2 + 2 * G * .065 * share), o['O_VSTOP'], 4, 'm/s')
    # 2 windings: slow sinking, m g = c v with c = 1.5 (pp psi nr)^2 R / (R^2 + (w L)^2)
    R = .05 + .0271; q = bare(.05, W_R=R, W_T=0., TEND=.25, TRAVEL=.5); o, tr = M.trace(q); v = .1
    for _ in range(50): w = q['PP'] * q['NR'] * v; v = m * G / (1.5 * (q['PP'] * q['PSI'] * q['NR'])**2 * R / (R * R + (w * q['LQ'])**2))
    add('Windings tied: sinking speed under 8 kg', v, float(tr[-1][2]), 2, 'm/s')
    # 3 windings: strongest pull there is, at w L = R: 1.5 pp psi^2 nr / (2 L), whatever the resistor
    peak = 1.5 * q['PP'] * q['PSI']**2 * q['NR'] / (2 * q['LQ']); q = bare(R / q['LQ'] / q['PP'] / q['NR'], W_R=R, W_T=0., TEND=.03, MASS=400., TRAVEL=5.); o, tr = M.trace(q, 20); add('Windings tied: largest force they can ever make', peak, abs(float(tr[-1][6])), 4, 'N')
    # 4 brake at full grip from the first moment: (m + r) v^2 / 2 = (F - m g) d
    F = 4 * p['NR']; q = bare(B_T0=-1., B_T1=-.5, B_F=F); o, _ = M.trace(q); add('Brake 4 N.m, no delay: fold until it stands', (m + r) * (1.2 * share)**2 / 2 / (F - m * G) * 1e3, 1e3 * o['O_SMAX'], 4, 'mm')
    # 5 crush block under a falling leg: energy at the block / (F - m g)
    v2 = (1.2 * share)**2 + 2 * G * .065 * share; q = bare(A_S=.065, A_F=600., TRAVEL=.2); o, _ = M.trace(q); add('Crush block 600 N: length crushed', (m + r) * v2 / 2 / (600 - m * G) * 1e3, 1e3 * (o['O_SMAX'] - .065), 4, 'mm')
    # 6 one-way friction
    q = bare(U_F=190.); o, _ = M.trace(q); add('One-way friction 190 N: fold until it stands', (m + r) * (1.2 * share)**2 / 2 / (190 - m * G) * 1e3, 1e3 * o['O_SMAX'], 4, 'mm')
    # 7 spring, damped to rest: fold = (m g - f0) / k
    q = bare(S_K=2500., S_S0=-40 / 2500., D_C=300., D_CX=300., TEND=.8); o, _ = M.trace(q); add('Spring 2.5 kN/m with 40 N at rest: standing fold', (m * G - 40) / 2500 * 1e3, 1e3 * o['O_SEND'], 2, 'mm')
    # 8 rubber block, no loss: m g x + (m + r) v^2/2 = k x^2 / 2
    k = 5e4; E = (m + r) * v2 / 2; x = (m * G + math.sqrt((m * G)**2 + 2 * k * E)) / k; q = bare(A_S=.065, A_K=k, TRAVEL=.2, TEND=.12); o, _ = M.trace(q); add('Rubber block 50 kN/m: squeezed by', x * 1e3, 1e3 * (o['O_SMAX'] - .065), 4, 'mm')
    # 9 the catalogue block's force curve by points: m g x + (m + r) v^2/2 = area under the curve up to x
    pts = fail.points('TR76-46'); lo, hi = 0., .046
    for _ in range(60): x = (lo + hi) / 2; lo, hi = (x, hi) if fail.energy(pts, x) < E + m * G * x else (lo, x)
    q = bare(A_S=.065, TRAVEL=.2, TEND=.12, **{f'A_{c}{i + 1}': y for i, xy in enumerate(pts) for c, y in zip('XF', xy)}); o, _ = M.trace(q); add('Catalogue block, curve by points: squeezed by', x * 1e3, 1e3 * (o['O_SMAX'] - .065), 4, 'mm')
    # 10 the sprung foot driven past its 22 mm: leg locked stiff, the whole mass lands on the plate's spring, then on its end: m v^2/2 + m g x = K x^2/2 + Kend (x - 22 mm)^2/2
    q = bare(1.8, FOOT=.35, KPL=28e3, CPL=0., KGEAR=1e9, CGEAR=0., B_T0=-1., B_T1=-.5, B_F=1e6, TEND=.05); mm = q['MASS'] + q['FOOT']; a, b, c = (q['KPL'] + q['P_STOP']) / 2, -(q['P_STOP'] * q['P_MAX'] + mm * G), q['P_STOP'] * q['P_MAX']**2 / 2 - mm * 1.8**2 / 2
    o, _ = M.trace(q); add('Sprung foot driven past its 22 mm: pushed in by', 1e3 * (-b + math.sqrt(b * b - 4 * a * c)) / 2 / a, 1e3 * o['O_PLATE'], 2, 'mm')
    return out


if __name__ == '__main__':
    r = cases(); (M.HERE / 'results/hand.json').write_text(json.dumps(r, indent=1))
    for x in r: print(x)
