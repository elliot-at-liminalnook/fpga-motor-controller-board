"""Global search for the loops of lin.py (differential evolution, whole population at once). OUR SIMULATION.

Replaces the first version's local search, which a reviewer showed stopping early: it reported a largest stable
stiffness of 1,200 N m/rad where 2,580 meets the same rules (tests.test_outputloop.Review)."""
import numpy as np
from .lin import *

def evolve(score, lo, hi, x0=(), pop=48, gens=60, seed=1):
    """score takes (S, n) and the S costs to beat, and returns S numbers to minimise; it may stop early on a row that cannot win. x0: rows to include at the start. Never returns worse than x0."""
    rng = np.random.default_rng(seed); lo, hi = np.array(lo, float), np.array(hi, float); n = len(lo)
    X = lo+(hi-lo)*rng.random((pop, n))
    for i, x in enumerate(x0): X[i] = np.clip(x, lo, hi)
    V = score(X, np.full(pop, 1e9))
    for g in range(gens):
        a, b = (X[rng.integers(0, pop, pop)] for _ in range(2)); best = X[np.argsort(V)[rng.integers(0, max(2, pop//6), pop)]]
        w = rng.uniform(.4, .9, (pop, 1)); Y = X+w*(best-X)+w*(a-b); Y = np.where(rng.random((pop, n)) < .9, Y, X)
        Y = np.where((Y < lo) | (Y > hi), lo+(hi-lo)*rng.random((pop, n)), Y); U = score(Y, V); k = U <= V; X[k], V[k] = Y[k], U[k]
    i = int(np.argmin(V)); return X[i], float(V[i])

def controllers(lp, G, z):
    """Frequency response of a population of PID gains, (S, len(z)). Same controller as Loop.pid."""
    kp, ki, kd, fd = (G[:, i:i+1] for i in range(4)); h = lp.h; a = np.exp(-TAU*fd*h); lk = np.exp(-TAU*.05*h)
    return kp+ki*h+kd*(1-a)/h+ki*h*lk/(z-lk)-kd*(1-a)**2/h/(z-a)

def poles(lp, e, row, G):
    """Largest pole of each closed loop in the population."""
    F, B, C = lp.sys[e]; n, S, h = len(F), len(G), lp.h; kp, ki, kd, fd = G.T; a = np.exp(-TAU*fd*h); lk = np.exp(-TAU*.05*h)
    T = np.zeros((S, n+2, n+2)); T[:, :n, :n] = F-(kp+ki*h+kd*(1-a)/h)[:, None, None]*(B@C[row:row+1])
    T[:, :n, n] = -(ki*h*lk)[:, None]*B[:, 0]; T[:, :n, n+1] = (kd*(1-a)**2/h)[:, None]*B[:, 0]
    T[:, n, :n] = T[:, n+1, :n] = C[row]; T[:, n, n] = lk; T[:, n+1, n+1] = a
    return np.abs(np.linalg.eigvals(T)).max(1)

ROW = {'none': 4, 'encoder': 2, 'torque': 1}
def noise_step(m, sensor, bits):
    lsb = TAU/2**bits; return {'none': lsb/m['ratio'], 'encoder': m['k']*lsb*np.hypot(1, 1/m['ratio']), 'torque': 2*m['peak']/2**bits}[sensor]/12**.5

def assess(lp, sensor, G, bits, ms_max=2., noise_frac=.02, base_noise=0., slow_max=.1, with_poles=True):
    """Every number the rules need, for each row of gains G = kp ki kd fd."""
    m, f, row = lp.m, lp.f, ROW[sensor]; c = controllers(lp, G, lp.z)
    L = lp.P['locked'][row]*c; ms = np.max([np.abs(1/(1+lp.P[e][row]*c)).max(1) for e in lp.envs], 0)
    T = lp.P['locked'][0]*(1+c)/(1+L); S = np.abs(1/(1+L)); g = np.abs(T)/np.abs(T[:, :1])
    def first(bad, v, lim):
        i = np.where(bad.any(1), bad.argmax(1), len(f)); j = np.clip(i, 1, len(f)-1); r = np.arange(len(G)); l0, l1 = np.log(v[r, j-1]), np.log(v[r, j])
        x = np.clip((np.log(lim[r, j] if np.ndim(lim) else lim)-l0)/np.where(np.abs(l1-l0) < 1e-12, 1e-12, l1-l0), 0, 1); y = f[j-1]*(f[j]/f[j-1])**x
        return np.where(i == 0, 0., np.where(i == len(f), f[-1], y))
    track = first((g < 2**-.5) | (g > 1.26), g, np.where(g > 1, 1.26, 2**-.5)); rej = first(S > 2**-.5, S, 2**-.5)
    if not hasattr(lp, 'Pl'):
        z = np.exp(1j*TAU*lp.lin*lp.h); F, B, C = lp.sys['locked']; lp.zl = z; lp.Pl = (C@np.linalg.solve(z[:, None, None]*np.eye(len(F))-F, B.astype(complex)[None]))[:, :, 0].T
    cl = controllers(lp, G, lp.zl); nz = np.hypot(noise_step(m, sensor, bits)*np.sqrt((np.abs(cl/(1+lp.Pl[row]*cl))**2).mean(1)), base_noise)/m['peak']
    at = lambda V, x: np.array([np.interp(x, f, v) for v in V]); pole = np.max([poles(lp, e, row, G) for e in lp.envs], 0) if with_poles else np.zeros(len(G))
    return dict(bw=track, reject=rej, ms=ms, noise=nz, pole=pole, left1=at(S, 1.), left10=at(S, 10.), error50=at(np.abs(T-1), 50.),
                ok=(pole < 1-1e-7) & (ms <= ms_max*1.001) & (nz <= noise_frac*1.001) & (at(S, 1.) <= slow_max*1.001))

def cost(r, ms_max, noise_frac, slow_max):
    """Maximise the lower of tracking and correction bandwidth, inside the rules."""
    bad = 10*np.maximum(0, r['ms']/ms_max-1)+5*np.maximum(0, np.log(r['noise']/noise_frac+1e-12))+5*np.maximum(0, np.log(r['left1']/slow_max+1e-12))
    v = -np.log(np.minimum(r['reject'], r['bw'])+.02)-.05*np.log((r['reject']+.02)*(r['bw']+.02))+bad+(bad > 0)*.5
    return np.where(r['pole'] < 1-1e-7, v, 20+50*np.minimum(r['pole'], 3))

RATIOS = (0., .15, .3, .6, 1., 1.5); FILTERS = (300., 1000., 3000.)
def dampers(m, fc, place, sensor, enc_bits, noise_frac=.02, ratios=RATIOS, envs=('locked', 'stiff', 'soft', 'free')):
    """Every in-drive damping setting that is itself robust and quiet: (ratio, filter, Loop, command noise in N m)."""
    out = []
    for r in ratios:
        for fd in (FILTERS if r else (1000.,)):
            lp = Loop(m, fc, place, sensor, envs, damp=(2*r*np.sqrt(m['k']*m['jm']), fd))
            if r and not lp.inner_ok(): continue
            n = lp.inner_noise(TAU/2**enc_bits/m['ratio']/12**.5) if r else 0.
            if n <= noise_frac*m['peak']: out.append((r, fd, lp, n))
    return out

def tune_torque(m, fc, place, sensor='torque', bits=12, enc_bits=17, ratios=(0.,), ms_max=2., noise_frac=.02, slow_max=.1, seed=1, short=30, gens=110):
    """Best torque loop with the given choices of in-drive damping ratio. ratios=(0,) means no motor-speed damping."""
    T = PLACES[place][1]+PLACES[place][0]/2+1/(TAU*fc); wn = TAU*fn(m, sensor == 'torque')
    lo, hi = np.log([1e-3, 1e-1, 1e-8, 5.]), np.log([30., 3e4, 1., .45/PLACES[place][0]]); x0 = []
    for q in (.02, .05, .15, .4):
        w = min(q/T, 30*wn); x0 += [np.log([max((w/wn)**2, .02), max((w/wn)**2, .1)*w*.5, max(w/wn**2, 1e-6), min(1/(TAU*T), .4/PLACES[place][0])]), np.log([.01, 5*q/T, 1e-7, 50.])]
    L = dampers(m, fc, place, sensor, enc_bits, noise_frac, ratios); R = []
    def score(lp, n):
        def f(X, V):                                     # poles are the slow part: only look where the row would otherwise win
            r = assess(lp, sensor, np.exp(X), bits, ms_max, noise_frac, n, slow_max, False); v = cost(r, ms_max, noise_frac, slow_max); k = np.where(v <= V)[0]
            if len(k): p = np.max([poles(lp, e, ROW[sensor], np.exp(X[k])) for e in lp.envs], 0); v[k] = np.where(p < 1-1e-7, v[k], 20+50*np.minimum(p, 3))
            return v
        return f
    for r, fd, lp, n in L: R.append((*evolve(score(lp, n), lo, hi, x0, 32, short if len(L) > 1 else gens, seed), r, fd, lp, n))
    R.sort(key=lambda q: q[1])
    if len(L) > 1: R = sorted([(*evolve(score(lp, n), lo, hi, [x]+x0, 48, gens, k), r, fd, lp, n) for x, _, r, fd, lp, n in R[:4] for k in (seed, seed+1)], key=lambda q: q[1])
    else: R = sorted([(*evolve(score(lp, n), lo, hi, [R[0][0]]+x0, 48, gens, seed+k), r, fd, lp, n) for k in (1, 2, 3)], key=lambda q: q[1])
    x, v, r, fd, lp, n = R[0]; a = assess(lp, sensor, np.exp(x)[None], bits, ms_max, noise_frac, n, slow_max)
    return dict({k: (bool(q[0]) if k == 'ok' else float(q[0])) for k, q in a.items()}, gains=np.exp(x).tolist(), ratio=r, bv=lp.damp[0], bfd=fd)

def tune_stiffness(m, fc, place, bits=14, ms_max=2., noise_frac=.02, split=False, seed=1, gens=60, envs=('stiff', 'soft', 'free')):
    """Largest simulated spring kv on the motor encoder that stays robust in every contact.
    split=False: spring and damping both at the loop's place. split=True: damping stays in the drive, only the spring is remote."""
    lsb = TAU/2**bits/12**.5/m['ratio']; T = PLACES[place][1]+PLACES[place][0]/2+1/(TAU*fc); every = ('locked',)+envs
    def judge(lp, kv, fb_kv, extra, n0):
        """one candidate: cost"""
        p = 0.
        for e in envs:
            p = max(p, lp.eig(e, fb_kv))
            if p > 1.01: break
        if p > 1-1e-9: return 20+50*min(p, 3)
        s = max(lp.ms(e, fb_kv) for e in envs); n = np.hypot(noise_u(lp, fb_kv, [lsb]*len(fb_kv)) if len(fb_kv) == 1 else noise_u(lp, extra, [lsb]), n0)/m['peak']
        bad = 3*max(0, s/ms_max-1)+3*max(0, np.log(n/noise_frac+1e-12)); return -np.log(kv)+bad*10+(bad > 0)*2
    top = np.log(min(1e6, 40*m['jm']/T**2)); best = (1e9,)
    if split:
        D = dampers(m, fc, place, 'none', bits, noise_frac, (.15, .3, .5, .7, 1., 1.5, 2., 3., 4.), every)
        for r, fd, lp, n in D:
            for kv in np.geomspace(np.exp(top)*1e-5, np.exp(top), 90)[::-1]:
                fb = [(3, lp.pid(kv, 0, 0, 1000))]; c = judge(lp, kv, fb, None, n)
                if c < -np.log(kv)+1e-9: best = min(best, (c, kv, lp.damp[0], fd)); break
    else:
        lp = Loop(m, fc, place, 'none', every)
        def one(x):
            kv, bv, fd = np.exp(x); a, b, c, d = lp.pid(0, 0, bv, fd); return judge(lp, kv, [(3, lp.pid(kv, 0, 0, 1000)), (3, (a, b, c, d))], [(3, (a, b, c, d+kv))], 0.)
        lo, hi = np.log([1e-5*np.exp(top), .003*m['jm']/T, 5.]), np.array([top, np.log(3*m['jm']/T), np.log(.45/PLACES[place][0])])
        for sd in (seed, seed+1):
            x, c = evolve(lambda X, V: np.array([one(x) for x in X]), lo, hi, (), 24, gens, sd); best = min(best, (c, *np.exp(x)))
    if len(best) == 1 or best[0] > -np.log(best[1])+1e-6: return dict(kv=0., bv=0., fd=0.)
    return dict(kv=float(best[1]), bv=float(best[2]), fd=float(best[3]))
