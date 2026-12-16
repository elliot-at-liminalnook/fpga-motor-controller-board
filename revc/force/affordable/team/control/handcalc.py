"""Hand calculations for the control investigation (kind: calculation).

1. Friction band of a lossy gear at a held load (bench friction law,
   revc/force/bench/tendon.hpp line ~227: bound = dry + per_load*|transfer|).
2. Breakaway currents for forward and backward motion when holding at the
   band middle, and the stuck-gear ("non-backdrivable") test band > load.
3. One rectangular current pulse on a lumped contact-referred model:
   mass m (rotor inertia / (radius/ratio)^2), Stribeck friction
   F(v) = Fs*(s + (1-s)*exp(-(v/vs)^2)), viscous b, series spring k.
   Returns contact displacement and force change. Single degree of freedom,
   no electrical lag, no compliant face, no relaxation: an order-of-magnitude
   check of the C++ bench, not a replacement.
"""
from __future__ import annotations
import math
from ... import motors


def band(dry, per_load, load):
    return dry + per_load * abs(load)


def micro_constants(name="micro"):
    d = motors.drives()[name]
    k = d.kt / d.mpr                       # N at contact per A, before gear loss
    k_static = .52                         # prototype.configuration, dc
    dry = d.loss * k * k_static
    rub = .79
    visc = (d.loss * k - dry * rub) / (d.free * d.radius)
    return dict(newton_A=k, dry=dry, per_load=1. / d.efficiency - 1., sliding=rub,
                stribeck=.001, viscous=visc, mass=d.inertia, max_I=d.transient)


def breakaway(c, load):
    b = band(c["dry"], c["per_load"], load)
    return dict(band_N=b, backdrivable=b < load,
                forward_A=(load + b) / c["newton_A"], backward_A=(load - b) / c["newton_A"],
                middle_A=load / c["newton_A"], half_band_A=b / c["newton_A"])


def cable_stiffness(load, spring=600., curve=8e5):
    """d(force)/d(length) of the progressive tendon used in motion.inc."""
    return math.sqrt(spring ** 2 + 2 * curve * load)


def pulse(c, load, amp_A, width_s, k=None, dt=1e-6, tmax=.03):
    """Contact displacement (m) and force change (N) after one pulse from rest.

    The motor holds at the band middle (net static force zero); the pulse adds
    amp_A*newton_A. Friction opposes motion up to Fs while stuck.
    """
    k = k or cable_stiffness(load)
    m, fs = c["mass"], band(c["dry"], c["per_load"], load)
    s, vs, b = c["sliding"], c["stribeck"], c["viscous"]
    x = v = t = 0.
    while t < tmax:
        drive = amp_A * c["newton_A"] if t < width_s else 0.
        spring = -k * x
        net = drive + spring
        if v == 0.:
            if abs(net) <= fs:
                if t >= width_s:
                    break
                t += dt
                continue
            fr = math.copysign(fs, net)
        else:
            fr = math.copysign(fs * (s + (1 - s) * math.exp(-(v / vs) ** 2)), v) + b * v
        a = (net - fr) / m
        v_new = v + a * dt
        if v != 0. and v_new * v <= 0.:     # stick at reversal
            v_new = 0.
        x += .5 * (v + v_new) * dt
        v = v_new
        t += dt
    return x, k * x


if __name__ == "__main__":
    for name in ("micro", "hpcb"):
        c = micro_constants(name)
        print(name, {k: round(v, 4) for k, v in c.items()})
        print(" at 4.5 N", {k: (round(v, 4) if isinstance(v, float) else v)
                            for k, v in breakaway(c, 4.5).items()})
        h = breakaway(c, 4.5)["half_band_A"]
        for w in (.001, .002, .003, .005, .008):
            x, df = pulse(c, 4.5, 1.05 * h, w)
            print(f"  pulse 1.05*half band, {w*1e3:.0f} ms: dx={x*1e6:.2f} um dF={df/.00980665:.2f} gf")
