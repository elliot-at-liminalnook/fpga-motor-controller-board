# SPDX-License-Identifier: MIT
"""Linear-in-parameters friction model for "current -> output torque".

  tau_out = K*i + b - z*(Fc + g*|i| + Fs*exp(-(v/vs)^2)) - B*v - Jr*a

i   measured motor current (A)          v, a  joint speed and acceleration
z   Dahl friction memory, -1..1         K     output N.m per ampere
Fc  Coulomb, Fs Stribeck excess (N.m)   g     load-dependent friction (N.m/A)
B   viscous (N.m.s/rad)                 Jr    rotor inertia seen at the output

Every input is available to a drive with a current sensor and one motor
encoder. The reference torque is used only to fit, and only on training rows.
Two shape constants (Dahl travel, Stribeck speed) are chosen on training rows.
"""
import itertools
import numpy as np

DELTAS = (0.002, 0.005, 0.01, 0.02, 0.04)
VS = (0.05, 0.15, 0.4, 1.0)


def design(kind, i, v, a, z, vs):
    one = np.ones_like(i)
    if kind == "proportional":                   # torque = K*i. Nothing else.
        return np.c_[i]
    if kind == "constant":                       # K*i + b: the fair baseline
        return np.c_[i, one]
    if kind == "coulomb_viscous":
        return np.c_[i, one, -np.tanh(v / 0.02), -v, -a]
    if kind == "extended":
        return np.c_[i, one, -z, -z * np.abs(i), -z * np.exp(-(v / vs) ** 2), -v, -a]
    raise ValueError(kind)


NAMES = {"proportional": ["K"],
         "constant": ["K", "b"],
         "coulomb_viscous": ["K", "b", "Fc", "B", "Jr"],
         "extended": ["K", "b", "Fc", "g", "Fs", "B", "Jr"]}


def fit(kind, d, tr):
    """d: dict of 1-D arrays i,v,a,tau and z[delta]; tr: boolean training mask."""
    best = None
    grid = [(None, None)] if kind != "extended" else list(itertools.product(d["z"], VS))
    for delta, vs in grid:
        z = d["z"][delta] if delta else 0 * d["i"]
        X = design(kind, d["i"][tr], d["v"][tr], d["a"][tr], z[tr], vs)
        # Tiny ridge: some joints never excite every term.
        s = np.sqrt(np.mean(X**2, 0)) + 1e-12
        A = (X / s).T @ (X / s) / len(X) + 1e-6 * np.eye(X.shape[1])
        w = np.linalg.solve(A, (X / s).T @ d["tau"][tr] / len(X)) / s
        c = float(np.mean((X @ w - d["tau"][tr]) ** 2))
        if best is None or c < best["cost"]:
            best = {"kind": kind, "w": w, "delta": delta, "vs": vs, "cost": c}
    return best


def predict(m, d):
    z = d["z"][m["delta"]] if m["delta"] else 0 * d["i"]
    return design(m["kind"], d["i"], d["v"], d["a"], z, m["vs"]) @ m["w"]


def params(m):
    p = dict(zip(NAMES[m["kind"]], map(float, m["w"])))
    p.update(dahl_travel_rad=m["delta"], stribeck_rad_s=m["vs"])
    return p
