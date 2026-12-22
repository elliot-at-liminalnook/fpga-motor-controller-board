"""Sampled-data model of output torque control through a flexible transmission.

Chain: rotor jm --(k,d)-- hub jh --(ks,ds)-- link jl --(ke,de)-- ground.
Input: commanded motor torque, held by a zero-order hold, delayed by td, then a
first-order current loop of bandwidth fc. All torques and angles at the output.
Everything here is OUR SIMULATION. SI units.
"""
import json, pathlib
import numpy as np
from scipy.linalg import expm
HERE = pathlib.Path(__file__).parent
TAU = 2*np.pi

def mech(name, **over):
    d = json.loads((HERE/'mech.json').read_text()); m = dict(d[name])
    if 'base' in m: m = {**d[m.pop('base')], **m}
    return {**{k: v for k, v in m.items() if k not in ('src', 'estimate')}, **over, 'name': name}

def fn(m, sensor=False):
    k = m['k'] if not sensor else 1/(1/m['k']+1/m['ks'])
    return np.sqrt(k/m['jm'])/TAU

# where the loop is closed: sample period, total delay from sample to new current command
PLACES = {'drive30k': (1/30e3, 1/30e3), 'drive15k': (1/15e3, 1/15e3), 'drive4k': (1/4e3, 1/4e3),
          'drive2k': (1/2e3, 1/2e3), 'drive1k': (1e-3, 1e-3),
          'host1ms': (1e-3, 1e-3+.2e-3), 'host2ms': (1e-3, 2.2e-3), 'host3ms': (1e-3, 3.2e-3)}
# host rows: round trip 1, 2 or 3 ms on the wire and in the computer, plus 0.2 ms inside the drive
# (stock moteus command-to-new-voltage median 153-204 us, emulator/README.md)

def env_k(m, env):
    """Contact stiffness at the joint: stiff = 20x the transmission, soft = 2% of it.
    'free' is 0.05%, because a joint with nothing attached has no resting angle and sits on the edge of stability."""
    if not isinstance(env, str): return env              # a stiffness in N m/rad
    return {'locked': None, 'stiff': 20*m['k'], 'soft': .02*m['k'], 'free': .0005*m['k']}[env]

def plant(m, fc, sensor, env='locked', fs=2000.):
    """Continuous A,B,C. Outputs: 0 torque in the output spring (true), 1 torque sensor (one pole at fs),
    2 encoder-difference torque estimate k*(rotor-hub), 3 rotor angle, 4 rotor speed, 5 hub angle, 6 hub speed."""
    ks = m['ks'] if sensor == 'torque' else 20*m['k']
    k, jm, jh = m['k'], m['jm'], m['jh']
    d = 2*m['zeta']*np.sqrt(k*jm); ds = d*ks/k*.2
    ke = env_k(m, env); lock = ke is None
    # states: qm wm qh wh ql wl tm sense
    A = np.zeros((8, 8)); B = np.zeros((8, 1))
    A[0, 1] = A[2, 3] = 1
    A[1, :4] = np.array([-k, -d, k, d])/jm; A[1, 6] = 1/jm
    A[3, :6] = np.array([k, d, -k-ks, -d-ds, ks, ds])/jh
    if not lock:
        jl = m['jl']; de = .1*np.sqrt(ke*jl) + .002*np.sqrt(k*jl)
        A[4, 5] = 1; A[5, 2:6] = np.array([ks, ds, -ks-ke, -ds-de])/jl
    A[6, 6] = -TAU*fc; B[6, 0] = TAU*fc
    ts = np.array([0, 0, ks, ds, -ks, -ds, 0, 0.])
    A[7] = TAU*fs*ts; A[7, 7] = -TAU*fs
    C = np.zeros((7, 8)); C[0] = ts; C[1, 7] = 1
    C[2, :4] = [k, 0, -k, 0]; C[3, 0] = C[4, 1] = C[5, 2] = C[6, 3] = 1
    if lock:
        keep = [0, 1, 2, 3, 6, 7]; return A[np.ix_(keep, keep)], B[keep], C[:, keep]
    return A, B, C

def sampled(A, B, h, td):
    """Exact zero-order-hold model with a delay td that need not be a whole number of samples."""
    n = len(A); m = int(np.floor(td/h+1e-9)); dl = max(td-m*h, 0)
    def pair(t):
        M = np.zeros((n+1, n+1)); M[:n, :n] = A*t; M[:n, n:] = B*t; E = expm(M); return E[:n, :n], E[:n, n:]
    Ph, _ = pair(h); P1, G0 = pair(h-dl); _, g = pair(dl); G1 = P1@g
    N = n+m+1                         # x, u[k-1] ... u[k-m-1]
    F = np.zeros((N, N)); G = np.zeros((N, 1)); F[:n, :n] = Ph
    F[:n, n+m:n+m+1] = G1
    if m == 0: G[:n] = G0
    else: F[:n, n+m-1:n+m] += G0
    G[n] = 1
    for i in range(m): F[n+1+i, n+i] = 1
    return F, G

TICK = 1/30e3
def diff(bv, fd, h):
    """Speed from an angle: difference over one tick, then a first-order filter at fd. Same rule as pid(), without its integrator."""
    a = np.exp(-TAU*fd*h); return np.array([[a]]), np.array([[1.]]), np.array([[-bv*(1-a)**2/h]]), np.array([[bv*(1-a)/h]])

def two_rate(A, B, C, h, td, bv, fd, tick=None):
    """Motor-speed damping inside the drive at every tick (one tick late), under a torque command that changes every h and arrives td late.
    Returns the exact model seen by the slow loop, plus the fast inner system for its own checks. td includes the drive's one tick."""
    N = max(1, round(h/(tick or TICK))); t = h/N; D = max(0, round(td/t)-1); F, G = sampled(A, B, t, t); n = len(F)
    Ac, Bc, Cc, Dc = diff(bv, fd, t); y = np.zeros((1, n)); y[0, :C.shape[1]] = C[3]
    Fi = np.block([[F-G@Dc@y, -G@Cc], [Bc@y, Ac]]); Gi = np.vstack([G, [[0.]]])
    q, r = divmod(D, N); S = [np.zeros_like(Gi)]; X = Gi
    for _ in range(N): S.append(S[-1]+X); X = Fi@X
    mp = np.linalg.matrix_power; Ga, Gb = mp(Fi, N-r)@S[r], S[N-r]; k = n+1; M = k+q+1
    Fo = np.zeros((M, M)); Go = np.zeros((M, 1)); Fo[:k, :k] = mp(Fi, N); Fo[:k, k+q:k+q+1] = Ga
    if q == 0: Go[:k] = Gb
    else: Fo[:k, k+q-1:k+q] += Gb
    Go[k] = 1
    for i in range(q): Fo[k+1+i, k+i] = 1
    return Fo, Go, dict(t=t, F=F, G=G, y=y, Fi=Fi, bv=bv, fd=fd)

class Loop:
    """One joint, one place, one current bandwidth; plants for several contacts.
    damp = (bv, fd): extra motor-speed damping that runs inside the drive whatever the rate of the torque loop."""
    def __init__(s, m, fc, place, sensor, envs=('locked', 'stiff', 'soft', 'free'), nf=160, damp=None):
        s.m, s.fc, s.sensor, s.envs, s.damp, s.inner = m, fc, sensor, envs, damp, {}
        s.h, s.td = PLACES[place] if isinstance(place, str) else place; s.tick = PLACES['drive15k'][0] if place == 'drive15k' else TICK
        s.f = np.geomspace(.2, .4999/s.h, nf); s.z = np.exp(1j*TAU*s.f*s.h)
        s.P, s.sys = {}, {}
        for e in envs:
            A, B, C = plant(m, fc, sensor, e)
            if damp: F, G, s.inner[e] = two_rate(A, B, C, s.h, s.td, *damp, s.tick)
            else: F, G = sampled(A, B, s.h, s.td)
            Ca = np.hstack([C, np.zeros((len(C), len(F)-C.shape[1]))])
            I = np.eye(len(F))
            s.P[e] = (Ca@np.linalg.solve(s.z[:, None, None]*I-F, G.astype(complex)[None]))[:, :, 0].T
            s.sys[e] = F, G, Ca
        s.lin = np.linspace(.001, .4999, 200)/s.h
    def inner_ok(s, ms_max=2.):
        """The damping loop alone: every pole inside the circle and largest sensitivity below ms_max in every contact."""
        for q in s.inner.values():
            if np.abs(np.linalg.eigvals(q['Fi'])).max() >= 1-1e-9: return False
            z = np.exp(1j*TAU*np.geomspace(1, .4999/q['t'], 120)*q['t']); P = (q['y']@np.linalg.solve(z[:, None, None]*np.eye(len(q['F']))-q['F'], q['G'].astype(complex)[None]))[:, 0, 0]
            if np.abs(1/(1+P*Loop.fr(diff(q['bv'], q['fd'], q['t']), z))).max() > ms_max: return False
        return True
    def inner_noise(s, sig):
        """RMS torque command from white motor-angle error sig, output locked, torque loop open."""
        q = s.inner['locked']; z = np.exp(1j*TAU*np.linspace(.0005, .4999, 600)); n = len(q['F'])
        P = (q['y']@np.linalg.solve(z[:, None, None]*np.eye(n)-q['F'], q['G'].astype(complex)[None]))[:, 0, 0]; c = Loop.fr(diff(q['bv'], q['fd'], q['t']), z)
        return float(sig*np.sqrt((np.abs(c/(1+P*c))**2).mean()))
    # controllers: list of (output index, numerator/denominator in z) given as state space rows
    def pid(s, kp, ki, kd, fd):
        """u = kp*e + ki*sum + kd*filtered difference, leaky integrator (0.05 Hz)."""
        a = np.exp(-TAU*fd*s.h); lk = np.exp(-TAU*.05*s.h)
        Ac = np.diag([lk, a]); Bc = np.array([[1.], [1.]])
        # difference filter: v = (1-a)/h*(e - x), x' = a x + (1-a) e  -> scaled state
        Cc = np.array([[ki*s.h*lk, -kd*(1-a)**2/s.h]]); Dc = kp+ki*s.h+kd*(1-a)/s.h
        return Ac, Bc, Cc, np.array([[Dc]])
    @staticmethod
    def fr(c, z):
        A, B, C, D = c
        return D[0, 0]+sum(C[0, i]*B[i, 0]/(z-A[i, i]) for i in range(len(A)))
    def eig(s, e, fb):
        """Largest closed-loop pole magnitude, fb = [(output row, controller)] summed, negative feedback."""
        F, G, C = s.sys[e]; n = len(F); M = F.copy(); blocks = []
        nc = sum(len(c[0]) for _, c in fb); T = np.zeros((n+nc, n+nc)); i = n
        for o, (Ac, Bc, Cc, Dc) in fb:
            M = M-G@Dc@C[o:o+1]; q = len(Ac)
            T[:n, i:i+q] = -G@Cc; T[i:i+q, :n] = Bc@C[o:o+1]; T[i:i+q, i:i+q] = Ac; i += q
        T[:n, :n] = M
        return np.abs(np.linalg.eigvals(T)).max()
    def L(s, e, fb): return sum(s.P[e][o]*s.fr(c, s.z) for o, c in fb)
    def ms(s, e, fb): return np.abs(1/(1+s.L(e, fb))).max()

def band(f, T, lo=2**-.5, hi=2**.5):
    """First frequency where |T|/|T(0)| leaves [lo, hi]; and the plain -3 dB point."""
    g = np.abs(T)/np.abs(T[0]); a = np.where((g < lo) | (g > hi))[0]; b = np.where(g < lo)[0]
    def at(i):
        if i == 0: return f[0]
        lim = lo if g[i] < lo else hi
        x = (np.log(lim)-np.log(g[i-1]))/(np.log(g[i])-np.log(g[i-1]))
        return float(f[i-1]*(f[i]/f[i-1])**x)
    return (at(a[0]) if len(a) else f[-1]), (at(b[0]) if len(b) else f[-1])

def reject(f, S):
    """Highest frequency up to which feedback removes at least 30% of a disturbance such as friction. 0 if never."""
    g = np.abs(S); w = np.where(g > 2**-.5)[0]
    if not len(w): return float(f[-1])
    if w[0] == 0: return 0.
    i = w[0]; return float(np.exp(np.interp(-.5*np.log(2), np.log(g[i-1:i+1]), np.log(f[i-1:i+1]))))

def noise_u(lp, fb, sig):
    """RMS motor-torque command caused by white error sig[i] on feedback i, output locked."""
    z = np.exp(1j*TAU*lp.lin*lp.h); F, G, C = lp.sys['locked']; 
    if not hasattr(lp, 'Pl'):
        I = np.eye(len(F)); lp.Pl = np.stack([(C@np.linalg.solve(q*I-F, G))[:, 0] for q in z], 1)
    cs = [lp.fr(c, z) for _, c in fb]; S = 1/(1+sum(lp.Pl[o]*c for (o, _), c in zip(fb, cs)))
    return np.sqrt(sum((np.abs(c*S)**2).mean()*q*q for c, q in zip(cs, sig)))
