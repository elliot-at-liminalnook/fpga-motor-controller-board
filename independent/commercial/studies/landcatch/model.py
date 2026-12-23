"""Machines and concepts for the landing-leg study. OUR SIMULATION; every number has its source in SRC. SPDX-License-Identifier: MIT

machine(stream, i)       one leg with its hidden differences. Streams: 'tune' chose the sizes, 'pick' ranked the concepts, 'score' is read once.
                         RETIRED seeds belong to the first round, scored before the foot plate had an end to its stroke; never use them again.
CONCEPTS[name](m, g, p)  writes one way of catching into the parameters p; g is this machine's own random source for the part's tolerance.
"""
import ctypes as C, hashlib, math, os, re, subprocess as sp, zlib
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; OUT = TOP / 'build/landcatch'
SEED = {'tune': 71201, 'pick': 71202, 'score': 71205, 'again': 71206}; RETIRED = {'score, first round': 71203, 'again, first round': 71204}
SRC = {
    'leg': '[Rev E] 8 kg body, 12:1, 0.14 m lever, 65 mm of fold, ranges of foot, floor, lever, drag: reve/lab/landing.py bench(); sprung plate 50 g, 28 kN/m, 240 N s/m, 22 mm of stroke: docs/rev-e/TOE.md; [est] 1 MN/m at the end of that stroke',
    'motor': '[doc] ODrive M8325s: 0.083 N.m/A peak, 24 mohm and 9.9 uH per phase, 20 pole pairs (joint/outside/data.py, maker page read 2026-12-22)',
    'rotor': '[est] 0.30 m r^2 = 5.33e-4 kg m2, 0.18 to 0.43. Revision E uses 3.2e-4 for this motor. Not published', 'gear': '[est] friction, play and stiffness as joint/outside/data.py: 1614 N.m/rad +-50 %, 2 to 30 mrad',
    'winding': '[est] 20 to 110 C', 'stop': '[est] rubber-faced stop, 300 kN/m and 300 N s/m', 'notice': '[calc] health wire to brake order 0.17 to 0.29 ms (STOPBOARD.md); a drive that lies is noticed after 2 to 17 ms (Rev E RACK-STOP: 16 to 17 ms after the first freeze, later ones faster)',
    'mayr80': '[doc] mayr 8981 size 80, B.8981.EN p. 15: 4 N.m, +75 %; [calc] grip 24.3 to 31.9 ms with our coil circuit (studies/stopspec)', 'keb05': '[doc] KEB COMBIPERM P1 size 05, catalogue 0000000-5MAG 05.2019 p. 21: 4.5 N.m, 3.8 sliding, 2 ms to first torque and 7 ms to 90 %, averages; [est] our spread: 0.8 to 1.5 times that plus 0 to 4 ms for the coil circuit',
    'rx': '[est] resistor +-5 %', 'spring': '[est] rate +-10 %', 'damper': '[est] oil damper +-25 % with setting and temperature', 'crush': '[doc] Hexcel honeycomb 3/8 in, 1.0 lb/ft3: 25 psi crush, values vary +-15 %, stroke about 70 % (Attributes and Properties pp. 26, 28)', 'ts44': '[doc] ACE TUBUS TS: 35 to 64 % absorbed; [est] straight line'}
_src = (HERE / 'sim.c').read_text()
P = [x.strip() for x in re.sub(r'/\*.*?\*/', '', re.search(r'enum \{ /\* parameters.*?\*/(.*?)NP \}', _src, re.S)[1], flags=re.S).split(',') if x.strip()]
O = [x.strip() for x in re.sub(r'/\*.*?\*/', '', re.search(r'enum \{ /\* results \*/(.*?)NO \}', _src, re.S)[1], flags=re.S).split(',') if x.strip()]
IX = {k: i for i, k in enumerate(P)}; G = 9.80665; KT, R25, L, PP = .083, .024, 9.9e-6, 20; N, REACH = 12., .14; J_M = 5.33232e-4


def lib(_c=[]):
    if not _c:
        so = OUT / f'sim-{hashlib.sha256(_src.encode()).hexdigest()[:12]}.so'
        if not so.exists():
            OUT.mkdir(parents=True, exist_ok=True); t = OUT / f'{os.getpid()}.tmp'; sp.run(['gcc', '-O2', '-Wall', '-Werror', '-shared', '-fPIC', '-o', str(t), str(HERE / 'sim.c'), '-lm'], check=True); t.rename(so)
        l = C.CDLL(str(so)); l.many.argtypes = [C.c_void_p, C.c_void_p, C.c_int]; l.run.argtypes = [C.c_void_p, C.c_void_p, C.c_void_p, C.c_int, C.c_int]; _c.append(l)
    return _c[0]


def nominal(v=1.2, **kw):
    nr = N / REACH
    p = dict.fromkeys(P, 0.) | dict(MASS=8., FOOT=.35, PLATE=.05, MROT=(J_M + 1e-5) * nr**2, V0=v, GAP=.002, KGND=6e4, CGND=45., KPL=28e3, CPL=240., KGEAR=1614 / REACH**2, CGEAR=300., PLAY=.010 * REACH, FFIX=.6 / REACH, FLOAD=.12, DRAG=8., P_MAX=.022, P_STOP=1e6,
                                    TRAVEL=.065, KSTOP=3e5, CSTOP=300., WN=32., ZETA=.8, SREF=.025, FMAX=42 * KT * nr, LAG=1e-3, MNOM=8., TFAULT=9., TDET=2.5e-4, B_T0=.02, B_T1=.028, PSI=KT / 1.5 / PP, LQ=L, NR=nr, PP=PP, A_S=1., TEND=.6, H=2e-5)
    p.update(kw); return p


def machine(stream, i, v):
    """Returns (parameters without a catch, the machine's facts, its random source for parts)."""
    g = np.random.default_rng([SEED[stream], i]); u = lambda a, b: float(g.uniform(a, b)); reach = u(.137, .143); nr = N / reach; c = u(20, 110); kt = KT * (1 - .00107 * .6 * (c - 25)) * (1 + .02 * float(g.standard_normal())); f = u(.5, 1.5)
    m = dict(nr=nr, reach=reach, c=c, r=R25 * (1 + .00393 * (c - 25)), kt=kt, late=u(0, 1))
    p = nominal(v, MASS=8 * u(.9, 1.1), FOOT=u(.25, .45), MROT=(J_M * u(.18, .43) / .30 + 1e-5) * nr**2, GAP=u(.001, .004), KGND=math.exp(u(math.log(25e3), math.log(125e3))), CGND=u(20, 85), KGEAR=1614 * u(.5, 1.5) / reach**2, PLAY=u(.002, .030) * reach, FFIX=.6 * f / reach, FLOAD=.12 * f, DRAG=u(4, 14), FMAX=42 * kt * nr, SREF=u(.020, .040), PSI=kt / 1.5 / PP, LQ=L * u(.75, 1.05), NR=nr)
    m['moment'], m['slow'] = u(-.010, .150), u(2e-3, 17e-3)         # when it breaks, counted from the first touch; how long a lying drive goes unnoticed
    return p, m, g


def fault(p, m, kind, moment=None):
    """1 torque gone, 2 torque stuck, 3 full torque the wrong way, 4 gear broken. Kinds 2 and 3 are noticed late, 1 by its health wire."""
    p['KIND'] = kind; p['TFAULT'] = max(0., p['GAP'] / p['V0'] + (m['moment'] if moment is None else moment)); p['TDET'] = m['slow'] if kind in (2, 3) else 1.7e-4 + 1.2e-4 * m['late']; p['TEND'] = p['TFAULT'] + p['TDET'] + .7; return p


# ---- the concepts. Sizes in SIZE were chosen on 'tune' machines (tune.py) ----
SIZE = dict(rx=.05, spring_k=2500., spring_f=40., damper=300., crush_f=600., bump_k=50e3, oil_f=600., prop=190., light=110., extra=.025)      # extra: fold added below the normal 65 mm for the end blocks
def brake(p, m, g, kind='mayr80', n=1):
    u = lambda a, b: float(g.uniform(a, b)); warm = .9 if m['c'] > 60 else 1.
    if kind == 'mayr80': t1 = u(24.28e-3, 31.85e-3); t0 = .72 * t1; nm = 4 * u(1, 1.75) * warm; j = 25.609e-6
    elif kind == 'mayr60': t1 = u(19.3e-3, 26.9e-3); t0 = .65 * t1; nm = 1.4 * u(1, 1.75) * warm; j = 6.132e-6
    elif kind == 'keb05': a, b = u(.8, 1.5), u(0, 4e-3); t0 = 2e-3 * a + b; t1 = 7e-3 * a + b; nm = u(3.8, 3.8 * 1.4) * (4 / 4.5 if m['c'] > 60 else 1.); j = 18e-6
    p.update(B_T0=t0, B_T1=t1, B_F=n * nm * m['nr']); p['MROT'] += n * j * m['nr']**2
def short(p, m, g, rx=None, diode=0., wait=(3e-4, 1e-3), way=1.): p.update(W_T=float(g.uniform(*wait)), W_R=(m['r'] + .003 + (SIZE['rx'] if rx is None else rx) * float(g.uniform(.95, 1.05))) * way, W_VD=diode)
def spring(p, m, g, k=None, f=None): k = SIZE['spring_k'] if k is None else k; f = SIZE['spring_f'] if f is None else f; p.update(S_K=k * float(g.uniform(.9, 1.1)), S_S0=-f / k)
def damper(p, m, g, c=None): p.update(D_C=(SIZE['damper'] if c is None else c) * float(g.uniform(.75, 1.25)))
def end(p, extra=None): p['A_S'] = .065; p['TRAVEL'] = .065 + (SIZE['extra'] if extra is None else extra)      # the leg gets this much longer; normal work never goes there
def longer(p, m, g): p['TRAVEL'] = .065 + SIZE['extra']
def crush(p, m, g, f=None, extra=None): end(p, extra); p['A_F'] = (SIZE['crush_f'] if f is None else f) * float(g.uniform(.85, 1.15))
def bumper(p, m, g, k=None, extra=None): end(p, extra); p.update(A_K=(SIZE['bump_k'] if k is None else k) * float(g.uniform(.8, 1.2)), A_ETA=float(g.uniform(.35, .64)))
def oil(p, m, g, f=None, extra=None): end(p, extra); p['A_C2'] = (SIZE['oil_f'] if f is None else f) * float(g.uniform(.75, 1.25))
def prop(p, m, g, f=None): p.update(U_F=(SIZE['prop'] if f is None else f) * float(g.uniform(.8, 1.2)))
def second(p, m, g): p.update(M2_F=.5 * p['FMAX']); p['MROT'] *= 2
def ideal(p, m, g, wait=.010): p.update(I_K=5500., I_C=340., I_T=wait)
def both(*fs):
    def f(p, m, g):
        for x in fs: x(p, m, g)
    return f
def w(way_, **kw): return lambda p, m, g: way_(p, m, g, **kw)
CONCEPTS = {
    'nothing': lambda p, m, g: None, 'planned brake': brake, 'two small brakes': w(brake, kind='mayr60', n=2), 'magnet brake': w(brake, kind='keb05'),
    'spring': spring, 'damper': damper, 'spring + damper': both(spring, damper), 'crush block': crush, 'rubber block': bumper, 'oil block': oil, 'one-way friction': prop, 'second drive': second,
    'windings': short, 'windings + planned brake': both(brake, short), 'windings + magnet brake': both(w(brake, kind='keb05'), short), 'windings + spring': both(spring, short), 'windings + light friction': both(w(prop, f=SIZE['light']), short),
    'planned brake + crush block': both(brake, crush), 'windings + planned brake + crush block': both(brake, short, crush), 'windings + spring + crush block': both(spring, short, crush), 'windings + spring + rubber block': both(spring, short, bumper), 'planned brake + rubber block': both(brake, bumper), 'magnet brake + crush block': both(w(brake, kind='keb05'), crush),
    'windings (one wire open) + planned brake': both(brake, w(short, way=2.)), 'windings (one wire open) + spring': both(spring, w(short, way=2.)), 'windings through diodes + spring': both(spring, w(short, diode=1.02)), 'windings, 10 ms late + spring': both(spring, w(short, wait=(.008, .015))),
    'spring + damper + rubber block': both(spring, damper, bumper), 'spring + rubber block': both(spring, bumper), 'damper + rubber block': both(damper, bumper), 'windings + rubber block': both(short, bumper), 'windings (one wire open) + spring + rubber block': both(spring, w(short, way=2.), bumper),
    'nothing, longer leg': longer, 'planned brake, longer leg': both(brake, longer), 'windings + spring, longer leg': both(spring, short, longer),      # controls: the block's extra fold without the block
    'Rev E ideal, 10 ms': ideal, 'Rev E ideal, 30 ms': w(ideal, wait=.030)}


def lanes(stream, units, v, kind, concept, tweak=None, moment=None):
    ps = []
    for i in units:
        p, m, g = machine(stream, i, v); part = np.random.default_rng([SEED[stream], i, zlib.crc32(b'part')]); (CONCEPTS[concept] if isinstance(concept, str) else concept)(p, m, part)
        if kind: fault(p, m, kind, moment(m) if moment else None)
        if tweak: tweak(p, m)
        ps.append(p)
    return ps


def go(ps):
    a = np.array([[p[k] for k in P] for p in ps], float); o = np.zeros((len(ps), len(O)))
    if lib().many(a.ctypes.data, o.ctypes.data, len(ps)) != len(P) * 1000 + len(O): raise RuntimeError('parameter list and sim.c disagree')
    if not np.isfinite(o).all(): raise RuntimeError('a run left the numbers')
    return dict(zip(O, o.T))


def trace(p, every=100):
    a = np.array([p[k] for k in P], float); o = np.zeros(len(O)); r = np.zeros((int(p['TEND'] / p['H'] / every) + 2, 8)); n = lib().run(a.ctypes.data, o.ctypes.data, r.ctypes.data, len(r), every); return dict(zip(O, o)), r[:n]


def verdict(o, travel=.065):
    """hit: reached the end stop faster than 0.3 m/s. soft: slower. sinks: not there yet, but folds more than 2.5 mm in 50 ms. hops: held, but the foot left the floor by more than 10 mm after the fault, or the fold still swings by more than 10 mm. held: the rest."""
    return np.where(o['O_STOP'] >= 0, np.where(o['O_VSTOP'] <= .3, 'soft', 'hit'), np.where(o['O_DRIFT'] > .0025, 'sinks', np.where((o['O_HOP'] > .010) | (o['O_WANDER'] > .010), 'hops', 'held')))
