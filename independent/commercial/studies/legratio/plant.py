"""Copy of studies/revenew/plant.py (2026-12-22 02:11 local) with `foot` and `gear` added. SPDX-License-Identifier: MIT

Our own falling-leg model, written from the prose in docs/rev-e/LAND-TEST.md and HOLD-TEST.md.

Two masses fall together. The motor's rotor resists changes in the speed between them.
A foot spring and a damper that works only while the floor is being compressed make contact.
Semi-implicit steps of 5 us. An ideal drive gives the requested current `delay` after the request.
Positive is down. This shares no code with the project. It leaves out winding, sampling and voltage limits.
"""
import numpy as np

G = 9.80665
KEYS = "body foot reflected floor damper drag entry speed push nominal rate damping offset".split()


def land(p, dt=5e-6, T=0.4, cut=None, brake=None, stroke=0.065, limit=60.0, delay=1e-4, foot=None):
    """p maps each KEY to an array. push is true newtons per ampere, nominal is what the controller believes.
    brake = (newtons at the leg, seconds after the cut when torque starts, seconds to 90 %)."""
    n = len(p["body"])
    p = {k: np.broadcast_to(np.asarray(p[k], float), (n,)).copy() for k in KEYS}
    M, m, J = p["body"], p["foot"], p["reflected"]
    x, y = -p["entry"].copy(), -p["entry"].copy()
    v, w = p["speed"].copy(), p["speed"].copy()
    if foot: p["floor"] = p["floor"] * foot / (p["floor"] + foot)      # soft foot in series with the floor. Its own mass and damping are left out
    top_gear = np.zeros(n)
    det = M * m + (M + m) * J
    joint = M * m + J * (M + m)            # effective mass of leg-length motion is joint/(M+m)
    every, lag, pipe = round(5e-4 / dt), round(5e-4 / dt), round(delay / dt)
    past = np.zeros((lag + 1, n))
    line = np.zeros((pipe + 1, n))
    est, last, amps = np.zeros(n), np.zeros(n), np.zeros(n)
    felt, since = np.zeros(n, bool), np.zeros(n)
    peak, deep, alive = np.zeros(n), np.zeros(n), np.ones(n, bool)
    calm, still = np.ones(n, bool), np.zeros(n, bool)
    heat = np.zeros(n)
    steps = round(T / dt)
    for i in range(steps):
        t = i * dt
        past[i % (lag + 1)] = x - y
        if i % every == 0:
            seen = past[(i - lag) % (lag + 1)] if i >= lag else np.zeros(n)
            seen = seen + p["offset"]
            if i:
                est += .4 * ((seen - last) / 5e-4 - est)
            last = seen.copy()
            felt |= seen >= 2e-4
            want = 8 * (G + p["rate"] * (p["rate"] * (seen - .025) + 2 * p["damping"] * est)) / p["nominal"]
            top = np.where(since < 400, limit, min(limit, 30.))
            amps = np.where(felt, np.clip(want, 0, top), 0.)
            since += felt
        line[i % (pipe + 1)] = amps
        a = line[(i - pipe) % (pipe + 1)] if i >= pipe else np.zeros(n)
        off = cut is not None and t >= cut
        if off:
            a = np.zeros(n)
        F = p["push"] * a - p["drag"] * (w - v)          # pushes body up, foot down
        N = np.where(y > 0, np.maximum(0, p["floor"] * y + p["damper"] * np.maximum(w, 0)), 0.)
        A, B = M * G - F, m * G + F - N
        dv = ((m + J) * A + J * B) / det * dt
        dw = (J * A + (M + J) * B) / det * dt
        v, w = v + dv, w + dw
        top_gear = np.where(alive, np.maximum(top_gear, abs(M * (G - dv / dt))), top_gear)      # what the gear passes to the body
        if off and brake is not None:
            force, start, ninety = brake
            ramp = np.clip((t - cut - start) / ((ninety - start) / .9), 0, 1)
            need = (v - w) * joint / (M + m)             # impulse that stops the leg shortening
            give = np.clip(need, -force * ramp * dt, force * ramp * dt)
            v = v - give * m / joint                      # equal and opposite impulse on the two masses
            w = w + give * M / joint
            still = abs(v - w) < 1e-9
        x = np.where(alive, x + v * dt, x)
        y = np.where(alive, y + w * dt, y)
        peak = np.where(alive, np.maximum(peak, N), peak)
        deep = np.maximum(deep, x - y)
        heat += np.where(alive, a * a, 0) * dt
        alive &= (x - y <= stroke) & (x - y >= -.005)
        if t >= T - .04:
            calm &= (y > 0) & (abs(v) < .03) & (x - y > .020) & (x - y < .030)
    return dict(peak=peak, stroke=deep, survived=alive, settled=calm & alive, locked=still & alive, square=heat, gear=top_gear)


def hand_peak(M, m, J, k, v):
    """Hand calculation: the foot plus the part of the body that the rotor ties to it hits an undamped spring."""
    tied = m + J * M / (J + M)
    return v * np.sqrt(k * tied)
