"""One set of simulated fingers, two drives and a perfect source, both studies' force jobs.
SPDX-License-Identifier: MIT. moteus rows: vendor code executed on OUR simulated motor and finger. Revision E rows:
project code executed the same way. Perfect rows: our simulation. Nothing was measured on hardware."""
import ctypes as C, math, shutil, subprocess, sys
from pathlib import Path
import numpy as np
from independent.commercial.bench import bm

HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; OUT = TOP / 'build/showdown'; G = 9.80665; GF = G / 1e3; ARM = .035
# Frozen copies of the drive libraries, so that a rebuild elsewhere cannot change a half-finished study.
LIBS = {'moteus': 'moteus/libmoteus.so', 'reve': 'reve/reve_small.so', 'perfect': None}


def build():
    OUT.mkdir(parents=True, exist_ok=True); so = OUT / 'loop.so'; src = HERE / 'loop.cpp'
    if not so.exists() or so.stat().st_mtime < src.stat().st_mtime:
        tmp = OUT / f'loop.{__import__("os").getpid()}'; subprocess.run(['g++', '-std=c++17', '-O2', '-fno-math-errno', '-ffp-contract=off', '-w', '-shared', '-fPIC', str(src), '-o', str(tmp), '-ldl'], check=True); tmp.replace(so)
    for k, v in LIBS.items():
        if v and not (OUT / f'{k}.so').exists(): shutil.copy2(TOP / 'build' / v, OUT / f'{k}.so')
    return so


_L, _N, _open = None, None, None
def L(drive):
    """One drive library per process: vendor firmware keeps its state in globals."""
    global _L, _N, _open
    if _L is None:
        _L = C.CDLL(str(build())); D = C.POINTER(C.c_double); _L.names.restype = C.c_char_p; _L.run.argtypes = [D, D, C.c_int, D, C.c_int, C.c_int, D]; _L.set_lags.argtypes = [D, C.c_int]; _L.set_opt.argtypes = [C.c_char_p, C.c_double]; _L.open_drive.argtypes = [C.c_char_p]
        _N = _L.names().decode().split()
    if _open != drive:
        rc = _L.open_drive(b'' if drive == 'perfect' else str(OUT / f'{drive}.so').encode()); assert rc == 0, rc
        if drive == 'moteus':
            for k, v in {'csa_gain': 40, 'servo.fet_junction_hot_start': 0}.items(): assert _L.set_opt(k.encode(), v) == 0
        _open = drive
    return _L


# ---------------------------------------------------------------- fingers
# kt, R, L, pole pairs, bus, rotor inertia, ratio, pad mass as inertia, stiffness N.m/rad, fixed friction, load share, cogging (order, N.m)
FINGERS = {
    'gl30': dict(kt=.032909, R=.765, L=165e-6, pp=7, vbus=12, Jm=2.42e-6, N=8, Jl=.015 * ARM**2, K=2e4 * ARM**2, f0=.08238 * ARM, f1=.0128, cog1=.07e-3 * 2**.5, cogk1=84, cog2=0, cogk2=42),     # studies/fingers/model.py gl30(), stiff spring
    'cable': dict(kt=.02, R=.35, L=900e-6, pp=7, vbus=24, Jm=5e-7, N=10, Jl=5e-5, K=1614, f0=0, f1=.004, cog1=1e-4, cogk1=7, cog2=5e-5, cogk2=42),                                       # studies/tasks/tasks.py FINGER
    'tendon': dict(kt=.02, R=.35, L=900e-6, pp=7, vbus=24, Jm=5e-7, N=10, Jl=5e-5, K=2, f0=.00288, f1=.0128, cog1=1e-4, cogk1=7, cog2=5e-5, cogk2=42)}
# Five objects, taken in turn. The first four are FINGERS' (soft skin of 0.6 mm at 1 N in series), the last is TASKS' bare 2,500 N/m wall.
OBJECTS = [('soft', 3e-3, 2, .6e-3), ('ordinary', 1.25e-3, 2, .6e-3), ('stiff', 1 / 2500, 1, .6e-3), ('hard', 1 / 20000, 1, .6e-3), ('bare 2500', 1 / 2500, 1, 0.)]
APC = {'moteus': 3.3 / 4096 / (.002 * 40), 'reve': 5 / 4096 / (.005 * 50)}      # amperes per code: 10.07 mA and 4.88 mA
SPAN = {'moteus': 41.25, 'reve': 20., 'perfect': 0.}
SEED = dict(development=5101, selection=5202, final=5303, retune=5505, check=5404)                        # never used by either earlier study


def unit(finger, stream, i):
    """One finger with one object. Every drive gets the same finger, object, sensor and random numbers."""
    r = np.random.default_rng([SEED[stream], sorted(FINGERS).index(finger), i]); n, u = r.standard_normal(14), r.uniform(-1, 1, 14); q = FINGERS[finger]; name, d1, p, skin = OBJECTS[i % 5]
    x = dict(q); fr = float(np.clip(math.exp(.2 * n[0]), .6, 1.6)); x.update(f0=q['f0'] * fr, f1=q['f1'] * fr, K=q['K'] * (1 + .25 * u[0]), kt=q['kt'] * (1 + .01 * n[1]), Jl=q['Jl'] * (1 + .05 * n[2]), cogp=math.pi * u[2], d1=d1 * (1 + .15 * u[4]), p=p, skin=skin, cc=.5 if skin else 0, wc=0 if skin else .2)
    J = x['Jm'] * x['N']**2; x['Dg'] = 2 * .05 * math.sqrt(x['K'] / (1 / x['Jl'] + 1 / J))
    x.update(gap=(.21 + 1.49 * (u[5] + 1) / 2) * 1e-3, soff=2e-3 * u[6], sgain=.005 * u[7], fscale=1 + float(np.clip(.1 * n[3], -.25, .25)), f0n=x['f0'], f1n=x['f1'], ksn=q['K'] / ARM**2, skinn=.6e-3,
             the0=math.pi * u[8], th0=math.pi * u[9], mount=math.pi * u[10], ecc=.0015, eccp=math.pi * u[11], rerr=.03 * n[4], lerr=.05 * n[5], kterr=.03 * n[6], offerr=.01 * n[7], seed=int(r.integers(1, 2**31)), object=name)
    x['off'] = 3e-4 * n[8:11]; x['g'] = .003 * n[11:14]; return x


# ---------------------------------------------------------------- jobs, limits from PROTOCOL.md at b4a9646
def ramp(rows): return [(float(t), float(f)) for t, f in rows]
RAMP = [(q, (GF**.45 + (4**.45 - GF**.45) * (3 * q * q - 2 * q**3))**(1 / .45)) for q in (0, .25, .5, .75, 1)]
SQ = [(0, GF), (.44, GF)] + [(.44 + .15 * q, f) for q, f in RAMP[1:]] + [(.79, 4)] + [(.79 + .15 * (1 - q), f) for q, f in RAMP[-2::-1]] + [(1.34, GF)]
LEVELS = [(.05, .005), (.1, .01), (.3, .01), (1., .02), (.1, .01)]
STAIR = [(0, 0)] + [z for k, (f, _) in enumerate(LEVELS) for z in ((.4 * k + .06, f), (.4 * k + .4, f))]
gram = lambda d: [(0, 0), (.15, 4.5), (.45, 4.5), (.45, 4.5 + d), (.65, 4.5 + d), (.65, 4.5), (.85, 4.5)]
JOBS = {   # name: (length, schedule(s), who set it)
    'touch': (.44, [[(0, GF)]]), 'fragile': (.9, [[(0, .1), (.5, .1), (.5, -1)]]), 'gram': (.85, [gram(0), gram(GF), gram(-GF)]), 'hold': (1.7, [[(0, .1), (.1, .1), (.4, 1), (1.7, 1)]]),
    'squeeze': (1.34, [SQ]), 'wave': (1.5, [[(0, .1), (.1, .1), (.35, 1)]]), 'stair': (2.0, [STAIR])}
NEAR = ('gram', 'stair')        # these start already touching, as in TASKS; the others cross an unknown gap


def params(drive, x, law, loop, noise, job, **over):
    """loop: helper period and command delay in ms. noise: dict(fast=, slow=) in converter codes, or iwhite/islow in A for the perfect source."""
    p = {k: v for k, v in x.items() if k not in ('off', 'g', 'object')}; Ts = loop * 1e-3; a = APC.get(drive, 1.)
    p.update(imax=5, apc=a, Ts=Ts, delay=Ts, snoise=2e-3 / math.sqrt(loop), inl=.7 if drive != 'perfect' else 0, bw=1000 if drive == 'moteus' else 1100, enc_lat=1 if drive == 'moteus' else 0, native=1 if drive == 'moteus' else 0, umax=20)
    for k in range(3): p[f'o{k + 1}'] = x['off'][k] * SPAN[drive]; p[f'g{k + 1}'] = x['g'][k]
    if job in NEAR: p['gap'] = 0.
    if job == 'hold': p['creep'] = .2
    if job == 'wave': p['sine'] = .1
    p.update(noise); p.update(law); p.update(over); return p


def set_lags(us):
    """Extra command delay in microseconds, one per command in turn, for every later run of this process. [] for none."""
    v = np.array(us, float) * 1e-6; assert _L is not None; _L.set_lags(v.ctypes.data_as(C.POINTER(C.c_double)), len(v))


CAP = 40000; _buf = np.empty((CAP, 3))
def sim(drive, p, T, rows, dec=4):
    l = L(drive); p = dict(p); gain = p.pop('gain', 40)
    if drive == 'moteus': assert l.set_opt(b'csa_gain', gain) == 0
    bad = set(p) - set(_N); assert not bad, bad
    base = _defaults(); v = np.array([float(p.get(k, base[k])) for k in _N]); v[_N.index('T')] = T; s = np.array(rows, float).ravel(); z = np.zeros(5); d = C.POINTER(C.c_double)
    n = l.run(v.ctypes.data_as(d), s.ctypes.data_as(d), len(rows), _buf.ctypes.data_as(d), CAP, dec, z.ctypes.data_as(d))
    if n in (-10, -11, -14): raise ValueError(f'the drive refused this set-up ({n}); that must not be scored as a failed trial')      # it once was: every trial at 20 kHz failed at once
    if n < 0: return dict(err=n)
    b = _buf[:n].copy(); t = np.arange(n) * dec / z[2] - p.get('T0', .06); return dict(err=0, t=t, F=b[:, 0], i=b[:, 1], u=b[:, 2], peak=z[0], tc=z[1], fault=z[3], rate=z[2])


_D = None
def _defaults():
    global _D
    if _D is None:
        import re; txt = (HERE / 'loop.cpp').read_text(); txt = txt[txt.index('#define PARS'):txt.index('struct Par')]; _D = {k: float(v) for k, v in re.findall(r'X\((\w+),\s*([-\d.e]+)\)', txt)}
    return _D


def score(job, r):
    """(passed, badness). badness 1 is the limit."""
    bad = next((z for z in r if z['err'] or z['fault']), None)
    if bad: return False, 9.
    z = r[0]; t, F = z['t'], z['F']; win = lambda z, a, b: z['F'][(z['t'] > a) & (z['t'] <= b)]; far = lambda w, f: float(np.abs(w - f).max())
    if job == 'touch': b = max(far(win(z, .395, .44), GF) / (.5 * GF), z['peak'] / (2 * GF))
    elif job == 'fragile': late = np.nonzero(F > 0)[0]; b = max(far(win(z, .455, .5), .1) / .01, z['peak'] / .15, 3. if not len(late) or t[late[-1]] > .85 else 0)
    elif job == 'gram':
        W = [[win(q, a - .045, a) for a in (.45, .65, .85)] for q in r]; m = [[w.mean() for w in v] for v in W]
        b = max([abs(v) / (.25 * GF) for k, s in ((1, 1), (2, -1)) for v in (m[k][1] - m[k][0] - s * GF, m[k][1] - m[k][2] - s * GF, m[k][1] - m[0][1] - s * GF)] + [abs(m[k][j] - 4.5 - (0, 1, -1)[k] * GF * (j == 1)) / .1 for k in range(3) for j in range(3)] + [float(np.ptp(w)) / (2 * GF) for v in W for w in v])
    elif job == 'hold': w = win(z, .9, 1.7); b = max(far(w, 1) / .05, abs(w.mean() - 1) / .02)
    elif job == 'squeeze': b = max(far(win(z, .395, .44), GF) / (.5 * GF), far(win(z, 1.295, 1.34), GF) / (.5 * GF), far(win(z, .745, .79), 4) / .08, z['peak'] / 4.4, 0 if win(z, .44, 1.34).min() > 0 else 3)
    elif job == 'wave': s = t > .7; e = F[s] - 1 - .1 * np.sin(2 * math.pi * 5 * (t[s] - .5)); b = max(float(np.sqrt(np.mean(e**2))) / .025, float(np.abs(e).max()) / .075)
    elif job == 'stair': b = max(max(abs(w.mean() - f) / tol, far(w, f) / (2.5 * tol)) for k, (f, tol) in enumerate(LEVELS) for w in [win(z, .4 * k + .355, .4 * k + .4)])
    b = float(b) if math.isfinite(b) else 9.; return b <= 1, min(b, 9.)


def trial(drive, finger, stream, i, job, law, loop, noise, **over):
    x = unit(finger, stream, i); T, S = JOBS[job]; p = params(drive, x, law, loop, noise, job, **over)
    return score(job, [sim(drive, dict(p, seed=p['seed'] + k), T, s) for k, s in enumerate(S)])
