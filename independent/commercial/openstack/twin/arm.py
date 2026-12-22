"""One drive on one simulated link, run alike at levels 1 and 2. SPDX-License-Identifier: MIT. OUR SIMULATION (level 1 executes the maker's control code)."""
import math
import numpy as np
from . import lib, open as open_twin, FAULTS, TRUTH, REPORT, TAU
COLS = ['t', 'q', 'qd', 'tau', 'wall', *TRUTH, *['told_' + r for r in REPORT]]


# free_t: the link is clamped until the drive is on (17-22 ms after its first command), as a brake would.
def link(j=.02, damp=.02, gravity=1., wall=None, wall_k=0., wall_c=0., q0=0., free_t=0.):
    return dict(j=j, damp=damp, gravity=gravity, wall=1e9 if wall is None else wall, wall_k=wall_k, wall_c=wall_c, q0=q0, free_t=free_t)


def stream(ref, T, hz=500., t0=.03, late=0., jitter=0., loss=0., seed=0, gravity=0., inertia=0., tmax=4., kp=1., kd=1., stop=None, timeout=.1):
    """Commands a robot computer would send. ref(t) -> position, speed, acceleration, joint side. late: fixed age on arrival, jitter: extra, uniform."""
    g = np.random.default_rng(seed); rows = []
    for k in range(int(round((min(T, stop or T) - t0) * hz))):
        t = t0 + k / hz; p, v, a = ref(t - t0); u = g.random(2)
        if u[0] < loss: continue
        rows.append([t + late + jitter * u[1], 10, p, v, gravity * math.cos(p) + inertia * a, kp, kd, tmax, timeout])
    return np.array(sorted(rows))


def run(joint, lk, cmds, T, *, level=None, events=(), h=50e-6, every=2, seed=1, fit=None):
    """events: (t, fault name or 'load', on, value). Feed-forward and torque limit in cmds are joint side; converted here."""
    j = dict(joint, level=level or joint['level'], q0_rad=lk['q0'], sign=1); N = j['gear']['ratio']; c = cmds.copy(); c[:, 4] /= N; c[:, 7] /= N
    e = np.array([[t, 100 if k == 'load' else FAULTS[k], on, v] for t, k, on, v in sorted(events)], float).reshape(-1, 4); n = int(round(T / h)); tr = np.zeros((n // every, len(COLS)))
    L = np.array([lk['j'], lk['damp'], lk['gravity'], lk['wall'], lk['wall_k'], lk['wall_c'], N, lk['q0'], j['encoder'].get('mount_rad', 0.), lk['free_t']], float)
    with open_twin([j], seed, fit) as t:
        r = lib().tw_run(t.h[0], L.ctypes.data, c.ctypes.data, len(c), e.ctypes.data, len(e), T, h, tr.ctypes.data, every)
        if r < 0: raise RuntimeError(lib().tw_error().decode())
        hit = next(iter(t.limits_hit().values()), None)      # None at level 'switch', which keeps no count
    return dict(zip(COLS, tr.T)) | {'limited': hit}


def swing(amp, hz):
    w = TAU * hz
    return lambda t: (amp * (1 - math.cos(w * t)), amp * w * math.sin(w * t), amp * w * w * math.cos(w * t))
def hold(q=0.): return lambda t: (q, 0., 0.)
def minjerk(moves):
    """moves: [(start, duration, from, to)]"""
    def f(t):
        p, v, a = moves[0][2], 0., 0.
        for s, d, x, y in moves:
            if t < s: break
            u = min(1., (t - s) / d); p = x + (y - x) * u**3 * (10 - 15 * u + 6 * u * u); v = (y - x) * 30 * u * u * (1 - u)**2 / d if u < 1 else 0.; a = (y - x) * 60 * u * (1 - u) * (1 - 2 * u) / d**2 if u < 1 else 0.
        return p, v, a
    return f
