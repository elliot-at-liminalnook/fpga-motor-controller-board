"""Hidden per-device manufacturing variation for a cheap gm28 finger.

ONLY the scoring code (experiments that build the true plant) imports this
module. Identification procedures in `identify.py` never see these values;
they receive instrument readings through `station.py`.

The spreads are ASSUMPTIONS (engineering allowances, not measurements). Each
is documented in docs/rev-c/force/affordable/team/CALIB.md with its reason.
Truth is drawn from a salted generator keyed on (population seed, index), so
the identifier cannot reproduce it from the public device seed alone.
"""
from __future__ import annotations
import hashlib
import numpy as np
from .. import common as c
from ... import prototype as p

SALT = b"calib-hidden-2026-12-16"

# name: (kind, spread). kind 'mul' -> nominal*(lognormal or normal); 'add' -> nominal+N(0,s)
SPREAD = {
    # motor and transmission (world fields)
    "kt": ("mul_n", .08),          # magnet/winding spread, 1 sigma
    "r": ("mul_n", .06),           # winding resistance at 20 C
    "dry": ("mul_ln", .40),        # Coulomb friction (bearing, cable sheath)
    "per_load": ("mul_ln", .40),   # load-proportional friction
    "viscous": ("mul_ln", .30),
    "gap": ("abs_u", (0., 40e-6)), # backlash/take-up at the tip, m
    "commutation": ("add", .35),   # encoder-to-rotor electrical offset, rad
    "series": ("mul_n", .12),      # cable/flexure stiffness
    "curve": ("mul_n", .15),
    "adc_gain": ("mul_n", .02),    # current-sense gain
    "offset": ("add", .006),       # current-sense zero, A
    # force sensor (rig fields): cheap untrimmed bridge
    "beta": ("mul_n", .10),        # sensitivity spread
    "bias": ("add", .30),          # zero offset, N
    "nonlin": ("add", .02),        # quadratic term at full scale, N
}
WORLD_KEYS = ("kt", "r", "dry", "per_load", "viscous", "gap", "commutation",
              "series", "curve", "adc_gain", "offset")
RIG_KEYS = ("beta", "bias", "nonlin")


def _rng(case):
    h = hashlib.sha256(SALT + f"{case.seed}:{case.index}".encode()).digest()
    return np.random.default_rng(int.from_bytes(h[:8], "little"))


def nominal(case, motor="gm28"):
    """Profile with nameplate plant and nameplate controller constants."""
    return c.cheap(case, motor)


def draw(case, motor="gm28", scale=1.0, only=None):
    """Return {field: true value} for this device. scale multiplies spreads."""
    q = nominal(case, motor)
    base = q.device.world | q.world
    g = _rng(case)
    out = {}
    for k, (kind, s) in SPREAD.items():
        z = g.standard_normal()
        u = g.random()
        if only is not None and k not in only:
            continue
        if k in RIG_KEYS:
            v0 = {"beta": 1., "bias": 0., "nonlin": 0.}[k]
        else:
            v0 = float(base.get(k, 0.))
        if kind == "mul_n":
            v = v0 * (1. + scale * s * z)
        elif kind == "mul_ln":
            v = v0 * float(np.exp(scale * s * z))
        elif kind == "add":
            v = v0 + scale * s * z
        elif kind == "abs_u":
            lo, hi = s
            v = v0 + scale * (lo + (hi - lo) * u)
        out[k] = float(v)
    return out


def plant(case, truth, motor="gm28"):
    """True device: nameplate controller, perturbed world and sensor."""
    q = nominal(case, motor)
    w = {k: v for k, v in truth.items() if k in WORLD_KEYS}
    r = {k: v for k, v in truth.items() if k in RIG_KEYS}
    return q.modify(world=w, rig=r)


def oracle_constants(q, truth):
    """Controller constants a perfect identifier would store (for scoring)."""
    w = q.device.world | q.world
    out = {}
    if "kt" in truth: out["newton_A"] = truth["kt"] / q.law["mpr"]; out["kt"] = truth["kt"]
    if "commutation" in truth: out["offset"] = truth["commutation"]
    if "dry" in truth: out["coulomb"] = truth["dry"]
    if "per_load" in truth: out["traction"] = truth["per_load"]
    if "viscous" in truth: out["drag"] = truth["viscous"]
    if "r" in truth: out["phase_R"] = truth["r"] + w["feed"]
    if "beta" in truth: out["load_scale"] = 1. / truth["beta"]
    if "bias" in truth: out["tare"] = truth["bias"]
    if "series" in truth: out["spring"] = truth["series"]
    if "curve" in truth: out["spring_curve"] = truth["curve"]
    if "gap" in truth: out["takeup"] = truth["gap"]
    return out
