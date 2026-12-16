"""Independent hand calculations for the mechanical study (no simulation bench).

Every function is closed-form or a small Monte Carlo with a fixed seed.
Inputs that are assumptions (not datasheet values) are named ASSUMED_*.

Run: python3 -B -m revc.force.affordable.team.mech.handcalc
"""
from __future__ import annotations
import json
import numpy as np
from ... import GF
from ...leaves import Pair, FACE, TRANSFER
from .. import common as c

OUT = c.OUT / "mech"

# ---------------------------------------------------------------- A. blades
# A parallel pair of guided blades of length L has transverse stiffness
# k0 = 12 E I / L^3 (both ends clamped, tip translates without rotating).
# An axial force P (tension positive) adds geometric stiffness ~1.2 P / L
# (first-order beam-column result, the same as leaves.Pair.tangent for
# small P). A normal deflection d therefore produces a spurious normal
# force (bias) of about 1.2 P d / L whenever a side load P is present.


def blade_bias_linear(P, d, L):
    """Spurious normal force (N) from side load P (N) at deflection d (m)."""
    return 1.2 * P * d / L


def single_bias_exact(blade: Pair, P, d):
    return (blade.tangent(P) - blade.k) * d


def double_bias_exact(blade: Pair, P, d):
    """Folded double parallelogram with the same NET stiffness as `blade`.

    Two stages in series, each twice as stiff as the single guide (same
    length, thickness scaled by 2**(1/3)). The side load passes through
    both stages: one carries +P (tension), the other -P (compression).
    Returns the spurious force at the same total deflection d.
    """
    stage = Pair(blade.inch * 2 ** (1 / 3), blade.length, blade.width, blade.E,
                 blade.density, blade.count)
    k1, k2 = stage.tangent(P), stage.tangent(-P)
    k = 1. / (1. / k1 + 1. / k2)
    k0 = stage.k / 2.
    return (k - k0) * d, stage


# ------------------------------------------------------ B. travel budget
# The bench rejects >8 mm of driven travel. Driven travel at force F is
# approach gap + object indentation + face compression + series-spring
# stretch. For a linear series spring the spring term is F/k.


def object_deflection(world, F):
    """Hertz-like power-law indentation used by the bench: pad * F**power."""
    return world["pad"] * F ** world["power"]


def spring_stretch(k, curve, F):
    """Stretch x of F = k x + curve x|x|/2 (bench spring law, x >= 0)."""
    if curve == 0:
        return F / k
    a = curve / 2.
    return (-k + np.sqrt(k * k + 4 * a * F)) / (2 * a)


def min_linear_k(world, F=4.5, gap=1.7e-3, face=0.5e-3, limit=8e-3):
    """Smallest linear series stiffness that keeps driven travel <= limit."""
    room = limit - gap - object_deflection(world, F) - face
    return F / room if room > 0 else float("inf"), room


# ------------------------------------------- C. stick-slip force quantum
# A motor held by static friction Fs (pad-referred) behind a series spring
# breaks free when the net drive exceeds Fs, then slides against kinetic
# friction Fk = s * Fs. For a lightly damped mass on a spring the spring
# force overshoots symmetrically about the kinetic level, so the jump in
# spring (contact) force is 2 (Fs - Fk) = 2 Fs (1 - s). It does NOT
# depend on spring stiffness k; k only sets the duration and travel.


def stick_slip_jump(dry, sliding):
    return 2. * dry * (1. - sliding)


# ---------------------------------------- D. gearing cannot hide friction
# Pad force capacity F_max = tau_max * N / r and pad-referred friction
# F_f = tau_f * N / r + (1/eta - 1) F. Their ratio tau_f / tau_max is
# independent of the ratio N / r. Gearing only scales both.


def friction_fraction(tau_f, tau_max, eta, F_over_Fmax=1.0):
    return tau_f / tau_max + (1. / eta - 1.) * F_over_Fmax


# --------------------------------------- E. gear backlash tolerance stack
# Circumferential backlash of one spur mesh: j = j0 + (ds1 + ds2) + 2 da tan(alpha)
# (design clearance + tooth thinning of both gears + centre distance error).
# Pad-referred play of the output mesh = j * lever / r_out. Earlier meshes
# are divided by the downstream ratio. Tolerances are ASSUMED process
# capabilities, not supplier data.
ASSUMED_PROCESSES = {
    # name: (design clearance j0, centre-distance half-range, tooth-thinning range), metres
    "fdm_printed": (0.10e-3, 0.10e-3, 0.10e-3),
    "resin_or_molded": (0.04e-3, 0.04e-3, 0.04e-3),
    "machined_metal": (0.02e-3, 0.015e-3, 0.02e-3),
}


def backlash_mc(process, stages=((0.006, 3.0), (0.015, 1.0)), lever=0.035,
                alpha=np.radians(20.), n=20000, seed=7):
    """stages: ((driven pitch radius m, downstream ratio), ...), last = output.

    Returns pad-referred backlash samples in metres.
    """
    j0, da, ds = ASSUMED_PROCESSES[process]
    rng = np.random.default_rng(seed)
    total = np.zeros(n)
    for r_driven, downstream in stages:
        a = rng.uniform(-da, da, n)
        s = rng.uniform(0, ds, n) + rng.uniform(0, ds, n)
        j = np.maximum(j0 + s + 2 * a * np.tan(alpha), 0.)  # cannot be negative (would bind)
        total += j / r_driven / downstream * lever
    return total


# ------------------------------------------ F. spring-rate tolerance stack
# Blade or printed-beam stiffness k ~ E w t^3 / L^3. Relative 1-sigma:
# sqrt((sE)^2 + (sw)^2 + (3 st)^2 + (3 sL)^2).


def spring_rate_sigma(sE, sw, st, sL):
    return float(np.sqrt(sE ** 2 + sw ** 2 + (3 * st) ** 2 + (3 * sL) ** 2))


def spring_rate_mc(sE, sw, st, sL, n=20000, seed=3):
    rng = np.random.default_rng(seed)
    k = (1 + sE * rng.standard_normal(n)) * (1 + sw * rng.standard_normal(n)) * \
        (1 + st * rng.standard_normal(n)) ** 3 / (1 + sL * rng.standard_normal(n)) ** 3
    return k


# ------------------------------------------------------ G. capstan drive
# Euler-Eytelwein: a cable wrapped theta radians on a drum holds a tension
# ratio of exp(mu theta) without slipping. A pretensioned closed loop
# with tension T0 transmits up to about 2 T0 before one side goes slack;
# slip of the drum is prevented when (T0 + F/2)/(T0 - F/2) <= exp(mu theta).


def capstan_min_pretension(F, mu, wraps):
    e = np.exp(mu * 2 * np.pi * wraps)
    # (T0 + F/2) <= e (T0 - F/2) -> T0 >= F/2 (e + 1)/(e - 1); and T0 >= F/2 (no slack)
    return max(F / 2. * (e + 1.) / (e - 1.), F / 2.)


def cable_stiffness(E, d, length):
    return E * np.pi * d * d / 4. / length


# ------------------------------------------- H. output-hinge friction
# Friction torque of the finger's own hinge, referred to the contact:
# F_f = mu * radial_load * r_pin / lever. ASSUMED coefficients: plain
# printed bushing on a steel pin mu ~ 0.2-0.3; ball bearing equivalent
# mu ~ 0.002-0.005. Radial load = contact force + cable tensions.


def hinge_friction(mu, radial, r_pin, lever=0.035):
    return mu * radial * r_pin / lever


# ------------------------------------------- I. flexure pivot for the hinge
# Rotational stiffness of a crossed-strip pivot is a few EI/L. The constant
# is not re-derived here: we bracket it between 2 EI/L and 8 EI/L
# (UNVERIFIED range; check a compliant-mechanism text before design).
# Pad-referred stiffness = K / lever^2. Strip buckling (both ends clamped)
# P_cr = 4 pi^2 EI / L^2 per strip; design so cable load puts strips in tension.


def cross_pivot(t, w=6e-3, L=10e-3, E=200e9, lever=0.035):
    EI = E * w * t ** 3 / 12.
    return dict(t_um=t * 1e6, pad_k_low_N_m=2 * EI / L / lever ** 2, pad_k_high_N_m=8 * EI / L / lever ** 2,
                buckle_per_strip_N=4 * np.pi ** 2 * EI / L ** 2)


# ------------------------------------- J. dither ripple reaching the hinge
# A sinusoidal motor force of amplitude Fd at frequency f, far above the
# motor-on-spring resonance, moves the motor x = Fd / (m w^2) and so
# modulates the spring (hence the finger-link) force by k x. Hinge Coulomb
# friction larger than this blocks the ripple from reaching the contact.


def dither_ripple(Fd, m, k, hz):
    w = 2 * np.pi * hz
    return k * Fd / (m * w * w - k)


# ---------------------------- K. material hysteresis of a flexure hinge
# A rate-independent material loss factor eta_m gives a hysteresis loop
# whose half-width in force is about eta_m * k * x (k pad stiffness, x hinge
# travel at the pad). It acts like a contact-side Coulomb dead band.
# ASSUMED loss factors: spring steel ~1e-4, printed PLA/PETG ~0.03-0.05.


def hinge_hysteresis(eta_m, k, x):
    return eta_m * k * x


def report():
    r = {}
    # A
    rows = []
    for P in (0.05, 0.5, 1.0, 1.8, 2.5, -0.5, -1.0):
        for d in (0.10e-3, 0.25e-3, 0.5e-3):
            lin = blade_bias_linear(P, d, FACE.length)
            try:
                ex = single_bias_exact(FACE, P, d)
            except ValueError:
                ex = float("nan")
            try:
                dbl, stage = double_bias_exact(FACE, P, d)
            except ValueError:
                dbl, stage = float("nan"), None
            rows.append(dict(P_N=P, d_mm=d * 1e3, single_linear_gf=lin / GF,
                             single_exact_gf=ex / GF, double_exact_gf=dbl / GF))
    stage = Pair(FACE.inch * 2 ** (1 / 3), FACE.length, FACE.width)
    r["blades"] = dict(rows=rows, single_buckle_N=FACE.buckle, double_stage_buckle_N=stage.buckle,
                       note="double = folded double parallelogram, same net stiffness")
    # A2: a sensing flexure at the stiffness the travel budget needs
    # (0.006 in blades, about 2.6 kN/m), force read from its deflection.
    sens = []
    for F in (1.0, 4.5):
        d = F / TRANSFER.k
        for P in (0.5, 1.8, 2.5):
            sb = single_bias_exact(TRANSFER, P, d)
            db, st = double_bias_exact(TRANSFER, P, d)
            sens.append(dict(F_N=F, d_mm=d * 1e3, P_N=P, single_gf=sb / GF, single_pct=100 * sb / F,
                             double_gf=db / GF, double_pct=100 * db / F))
    r["sensing_flexure"] = dict(k_N_m=TRANSFER.k, single_buckle_N=TRANSFER.buckle,
                                double_stage_buckle_N=st.buckle, rows=sens)
    # B
    d = c.devices("development", 1)[0]
    kmin, room = min_linear_k(d.world)
    r["travel"] = dict(object_mm_at_4p5N=object_deflection(d.world, 4.5) * 1e3,
                       room_mm=room * 1e3, min_linear_k_N_m=kmin,
                       stretch_mm={k: spring_stretch(k, 0., 4.5) * 1e3 for k in (300, 600, 1500, 4000, 12000)},
                       stretch_prog600_mm=spring_stretch(683.7, 7.0e5, 4.5) * 1e3)
    # C
    r["stick_slip_gf"] = {m: stick_slip_jump(dry, s) / GF for m, dry, s in
                          (("gm28", 0.0792, 0.9), ("micro", 2.819, 0.79))}
    # D
    r["friction_fraction"] = dict(gm28=0.0792 / (11.316 * 0.9), micro=2.819 / (90.36 * 0.25))
    # E
    bl = {}
    for proc in ASSUMED_PROCESSES:
        s = backlash_mc(proc) * 1e6
        bl[proc] = dict(p5_um=float(np.percentile(s, 5)), median_um=float(np.median(s)),
                        p95_um=float(np.percentile(s, 95)))
    r["backlash_two_stage_um_at_pad"] = bl
    # F
    r["spring_rate_sigma"] = dict(
        fdm_beam_1mm=spring_rate_sigma(0.10, 0.02, 0.05, 0.005),
        steel_shim_0p05mm=spring_rate_sigma(0.03, 0.01, 0.08, 0.005),
        wire_spring_catalogue=0.10)
    # H
    radial = 4.5 + 2 * 13.4 + 19.7 / 2   # contact + 2 pretensioned cable runs + half the working tension
    r["hinge_friction_N_at_pad"] = dict(radial_N=radial,
        plain_bushing_mu0p25_pin1p5mm=hinge_friction(0.25, radial, 1.5e-3),
        plain_bushing_mu0p25_at_1N_unloaded_cable=hinge_friction(0.25, 1.0, 1.5e-3),
        ball_bearing_mu0p004_pin3mm=hinge_friction(0.004, radial, 3e-3),
        # Published: deep groove ball bearing friction coefficient 0.0010-0.0015
        # (Koyo bearing knowledge 8-4000), M = mu P d / 2, d = bore. MR126 bore
        # 6 mm taken from the size code (not datasheet-checked). Seal/grease drag excluded.
        koyo_mu0p001_bore6=hinge_friction(0.001, radial, 3e-3),
        koyo_mu0p0015_bore6=hinge_friction(0.0015, radial, 3e-3))
    # I
    r["cross_pivot"] = [cross_pivot(t * 25.4e-6) for t in (2, 4, 6)]
    # J: gm28 cheap: 0.112 A x 11.316 N/A, law mass 0.2178 kg, tangent k ~2600 N/m at 4.5 N
    r["dither_ripple_N"] = dither_ripple(0.112 * 11.316, 0.2178, 2600., 239.)
    # K: 60 N/m flexure, 6 mm pad travel
    r["hinge_hysteresis_N"] = dict(steel=hinge_hysteresis(1e-4, 60., 6e-3),
                                   printed_low=hinge_hysteresis(0.03, 60., 6e-3),
                                   printed_high=hinge_hysteresis(0.05, 60., 6e-3))
    # G (ASSUMED mu and modulus; see MECH.md)
    r["capstan"] = dict(T0_mu0p1_3wraps_N=capstan_min_pretension(4.5 * 35 / 8., 0.1, 3),
                        T0_mu0p1_1wrap_N=capstan_min_pretension(4.5 * 35 / 8., 0.1, 1),
                        k_steel_0p3mm_100mm_N_m=cable_stiffness(200e9, 0.3e-3, 0.1))
    return r


if __name__ == "__main__":
    r = report()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "handcalc.json").write_text(json.dumps(r, indent=1, default=float))
    print(json.dumps(r, indent=1, default=float))
