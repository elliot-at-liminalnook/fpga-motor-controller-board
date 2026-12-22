"""Hand calculations that the simulation must meet. SPDX-License-Identifier: MIT. Nothing here uses the simulator's motion.  bin/light python3 -B -m independent.commercial.openstack.balance.hand"""
import math
import numpy as np
from . import G, GAINS, PUSH_S, ROBOT, _files
from ..robot import urdf


def drawing():
    """Mass, weight centre and turning inertia of the robot in its starting pose, straight from the robot file."""
    m = urdf.read(ROBOT / 'robot.urdf'); q = {j['name']: j['q0_rad'] for j in _files()}; R, p, M, C, S = [], [], 0., np.zeros(3), np.zeros((3, 3))
    for l in m.links:
        if l.up < 0: A, o = np.eye(3), np.zeros(3)
        else:
            a = np.asarray(l.axis, float); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); t = q[l.joint] if l.joint else 0.; A = R[l.up] @ l.R @ (np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K); o = p[l.up] + R[l.up] @ l.p
        R.append(A); p.append(o); c = o + A @ l.c; M += l.m; C += l.m * c; S += A @ l.I @ A.T + l.m * (c @ c * np.eye(3) - np.outer(c, c))
    c = C / M; sole = p[[l.name for l in m.links].index('left_foot')][2] - .06; return dict(m=M, x=c[0], h=c[2] - sole, I=(S - M * (c @ c * np.eye(3) - np.outer(c, c))), trunk=-sole)


def rigid(edge, axis, high, lasts=PUSH_S):
    """Largest shove (N.s) a robot frozen into one stiff block survives, tipping over a foot edge `edge` metres from under its weight. high: height of the push above the floor.
    One equation:  J a'' = F high cos a - m g (edge cos a - h sin a)."""
    d = drawing(); m, h, I = d['m'], d['h'], d['I'][axis, axis] + d['m'] * (edge**2 + d['h']**2); lo, hi = 0., 30.
    def falls(js):
        a = w = t = 0.; dt = 1e-4; F = js / lasts
        while t < 5:
            f = lambda a, t: ((F * high * math.cos(a) if t < lasts else 0.) - m * G * (edge * math.cos(a) - h * math.sin(a))) / I
            w += dt * f(a + dt / 2 * w, t); a += dt * w; t += dt
            if a < 0: a = w = 0.
            if a > 1.2: return True
            if t > lasts and w <= 0: return False
        return False
    while hi - lo > .005: x = .5 * (lo + hi); lo, hi = (lo, x) if falls(x) else (x, hi)
    return lo


def instant(edge, axis, high):
    """The same for a blow of no duration, by energy: the block must not have the energy to lift its weight over the edge."""
    d = drawing(); I = d['I'][axis, axis] + d['m'] * (edge**2 + d['h']**2); return math.sqrt(2 * I * d['m'] * G * (math.hypot(edge, d['h']) - d['h'])) / high


def capture(reach, lasts=PUSH_S):
    """Largest shove at the height of the weight centre for a robot that can only move the floor's push point, at once, by `reach` metres. No swing, no step.
    x'' = w^2 (x - p) + F/m with p at its limit throughout:  F T = m w^2 reach T e^(wT) / (e^(wT) - 1)."""
    d = drawing(); w = math.sqrt(G / d['h']); e = math.exp(w * lasts); return d['m'] * w * w * reach * lasts * e / (e - 1)


if __name__ == '__main__':
    d = drawing(); print({k: np.round(v, 4).tolist() for k, v in d.items()})
    for n, edge, ax in (('toes', .12 - d['x'], 1), ('heels', .06 + d['x'], 1), ('side', .125, 0)): print(n, f"edge {edge * 1e3:.0f} mm  frozen block {rigid(edge, ax, d['trunk'] + .22):.2f} N.s, instant blow {instant(edge, ax, d['trunk'] + .22):.2f}  moving push point {capture(edge):.2f}")
    print(f"ankles limited to 6 N.m each reach {12 / d['m'] / G * 1e3:.0f} mm: {capture(12 / d['m'] / G - d['x']):.2f} N.s from rest at the drawn stance, {capture(12 / d['m'] / G - GAINS['x0']):.2f} with the weight held {GAINS['x0'] * 1e3:.0f} mm ahead as the controller aims to")
