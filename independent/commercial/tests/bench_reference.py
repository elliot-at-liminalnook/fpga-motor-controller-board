"""Second solver for the bench. SPDX-License-Identifier: MIT

Shares no code or formulation with bench/plant.hpp: stationary-frame FLUX
states, inductance matrix inverted at each angle, scipy DOP853/Radau, and
diodes as steep resistors instead of a conduction-state search."""
import math
import numpy as np
from scipy.integrate import solve_ivp

A = np.array([[1, -.5, -.5], [0, math.sqrt(3) / 2, -math.sqrt(3) / 2]])


def edges(duty, k0, T, dead):
    """Gate intervals from per-period centred duties: list of (time, leg, state) with state 0 low, 1 high, None off."""
    ev = []
    for k, d in enumerate(duty):
        for x in range(3):
            up, dn = (k0 + k + .5 - d[x] / 2) * T, (k0 + k + .5 + d[x] / 2) * T
            ev += [(up, x, None), (up + dead, x, 1), (dn, x, None), (dn + dead, x, 0)]
    return sorted(ev, key=lambda e: e[0])


def simulate(duty, k0, T, *, V, R, Ld, Lq, flux, pp, w, th0, ron, vf=.8, rd=.004, dead=0., harm=(0, 0, 0, 0), roff=2e4, steep=False):
    """Mean d,q current per period, starting at rest (zero current) at period k0."""
    we = w * pp
    state = [None if dead else 0] * 3  # enabling turns the low side on after one dead time
    def lam_m(a):
        # Phase EMF is defined as -flux*we*(sin a + sum h_n sin n a). Its integral is
        # +h/n cos n a in every phase: 5 and 11 rotate backwards, 7 and 13 forwards.
        z = np.exp(1j * a)
        for h, n in zip(harm, (-5, 7, -11, 13)):
            z += h / abs(n) * np.exp(1j * n * a)
        return flux * np.array([z.real, z.imag])
    def cur(t, lam):
        a = we * t + th0
        P = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        return P @ (np.diag([1 / Ld, 1 / Lq]) @ (P.T @ (lam - lam_m(a)))), a
    def leg(s, i):
        if s is not None:
            return s * V - ron * i
        # Monotone voltage of a floating leg: diode up, diode down, or a large resistance between.
        mid = V / 2 - roff * i
        return max(-vf - rd * i if i > 0 else -1e9, mid) if i > 0 else min(V + vf - rd * i, mid)
    def f(t, y):
        i, a = cur(t, y[:2])
        ph = A.T @ i
        v = np.array([leg(state[x], ph[x]) for x in range(3)])
        dq = np.array([i[0] * math.cos(a) + i[1] * math.sin(a), i[1] * math.cos(a) - i[0] * math.sin(a)])
        return np.concatenate([2 / 3 * (A @ v) - R * i, dq])
    t = k0 * T
    y = np.concatenate([lam_m(we * t + th0), [0, 0]])
    ev = [(k0 * T + dead, x, 0) for x in range(3) if dead] + edges(duty, k0, T, dead) + [((k0 + k + 1) * T, -1, k) for k in range(len(duty))]
    out, last = [], np.zeros(2)
    for te, x, s in sorted(ev, key=lambda e: e[0]):
        if te > t + 1e-14:
            opt = dict(method='Radau', rtol=1e-7, atol=1e-10) if steep else dict(method='DOP853', rtol=1e-11, atol=1e-14)
            y = solve_ivp(f, (t, te), y, **opt).y[:, -1]
            t = te
        if x >= 0:
            state[x] = s
        else:
            out.append((y[2:] - last) / T)
            last = y[2:].copy()
    return np.array(out)
