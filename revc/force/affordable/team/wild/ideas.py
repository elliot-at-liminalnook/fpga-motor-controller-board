"""Fast kill calculations for unconventional ideas (calculation only, no sim).

Every input is either a protocol number, a bench device parameter, or a
published figure cited in docs/rev-c/force/affordable/team/WILD.md.
Run: team/run python3 -B -m revc.force.affordable.team.wild.ideas
"""
from __future__ import annotations
import math
from ..common import OUT, save_csv

G = 9.80665
GF = 0.00980665


def wrist_sensor(hand_kg=0.374, tol_gf=0.5):
    """A wrist force sensor shared by all fingers.

    Two fingers squeezing one object apply equal and opposite forces to the
    hand: the wrist sees zero grip force (Newton's third law), whatever the
    squeeze. For a single finger on a fixture it sees finger force plus
    hand_mass * acceleration. Acceleration that alone causes tol_gf error:"""
    return dict(grip_signal_N=0.0, accel_for_tol_m_s2=tol_gf * GF / hand_kg)


def camera(fps=60., process_s=0.010, detect_limit_s=0.015, k_face=20., tol_N=GF):
    """Vision-based force (GelSight/DIGIT class). Earliest detection is one frame
    period after contact on average half a frame plus exposure; the worst case
    is a full frame plus processing. Allowed approach speed for touch: the force
    added during the loop delay must stay below tol at face stiffness k_face."""
    frame = 1. / fps
    worst = frame + process_s
    delay = 1.5 * frame + process_s          # mean exposure-to-action delay
    return dict(frame_ms=1e3 * frame, worst_detect_ms=1e3 * worst,
                meets_15ms=int(worst <= detect_limit_s),
                touch_speed_limit_mm_s=1e3 * tol_N / (k_face * delay),
                # 5 Hz tracking with pure delay and no feedforward: error amplitude
                track_err_amp_N=2 * math.sin(math.pi * 5. * delay) * 0.10)


def track_delay_error(delay_s, amp=0.10, f=5.):
    """RMS error of a perfect loop that only suffers a pure delay (no feedforward)."""
    return 2 * math.sin(math.pi * f * delay_s) * amp / math.sqrt(2)


def sma(cycle_s=0.4):
    """Thinnest common SMA wire (37 um) cycles in about 0.4 s (published).
    Highest full cycle rate versus the 5 Hz tracking family."""
    return dict(max_cycle_hz=1. / cycle_s, needs_hz=5., ok=int(1. / cycle_s >= 5.))


def lra_static_force():
    """A linear resonant actuator moves an internal mass on a spring; the
    housing receives only the inertial reaction m*a. Mean (static) force over
    any interval with bounded mass motion is zero."""
    return dict(static_force_N=0.0)


def sensorless_spring(series=600., pad=0.0020139, power=0.4832, F=1.0):
    """Force from motor travel into a known series spring, with no force sensor.
    The unknown object indentation adds travel the controller cannot see.
    Error if the controller assumes a rigid object (development device 0)."""
    spring_travel = F / series
    object_travel = pad * F ** power
    believed = series * (spring_travel + object_travel)
    return dict(spring_mm=1e3 * spring_travel, object_mm=1e3 * object_travel,
                force_error_pct=100. * (believed - F) / F)


def lift_friction(mass_kg=0.36, mu=0.5, squeeze_limit=6.0, margin=1.0):
    """Two-finger squeeze needed to hold a load by friction alone."""
    need = mass_kg * G / (2 * mu) * margin
    return dict(need_N=need, limit_N=squeeze_limit, ok=int(need <= squeeze_limit))


def differential(T=4.5, mu_b=0.0015, r_bearing=0.00225, r_pulley=0.005):
    """One motor and one tension sensor drive two opposed fingers through a
    floating idler. Idler bearing friction (ball bearing friction coefficient
    mu_b, SKF general value) unbalances the two cable tensions by at most
    the friction force referred to the pulley rim."""
    dT = mu_b * (2 * T) * r_bearing / r_pulley
    return dict(tension_N=T, imbalance_N=dT, imbalance_gf=dT / GF, ratio=dT / T)


def differential_cost(motor=11.9, driver=2.03, sensor=60., per_finger_mech=40., diff=8., latch=4.):
    """Per-finger hardware cost of an independent pair versus a differential
    pair (shared motor, driver and sensor; one latch per finger for single-
    finger tasks). All dollar inputs are allowances unless cited."""
    independent = motor + driver + sensor + per_finger_mech
    shared = (motor + driver + sensor + diff) / 2 + per_finger_mech + latch
    return dict(independent=independent, differential=shared, saving=independent - shared)


def trim_transmissibility(k_series, k_contact):
    """Open-loop trim on a finger whose macro is stuck: fraction of trim force
    that reaches the contact (the rest compresses the series spring)."""
    return k_contact / (k_contact + k_series)


def dual_range(h, full_N=5.0, ok_memory_N=0.002):
    """Hysteresis of a flexure scales with the force it carries. A soft low
    stage that bottoms on a hard stop at R_low carries at most R_low, so its
    hysteresis band is about h*R_low however hard the finger squeezes.
    The bench passes Squeeze with a 2 mN hysteresis band and loses it at 5 mN
    (sensing sweep_memory: 19/24 -> 1/24). Largest low-stage range that keeps
    the band at ok_memory_N, and the single-stage material requirement."""
    return dict(h=h, max_low_range_N=ok_memory_N / h, single_stage_h_needed=ok_memory_N / full_N)


def trim_heat(force_N, BL=0.475, R=4.12, wire_m=3.2, d_mm=0.127, theta_KW=150.):
    """Coil current, copper loss, adiabatic heating rate and steady rise.
    BL, R, wire length from coil.py (calculation, wire data unverified);
    copper density 8960 kg/m3 and c = 385 J/kg/K (handbook values);
    theta_KW = 150 K/W free-air thermal resistance is an ASSUMPTION."""
    i = force_N / BL
    p = i * i * R
    mass = wire_m * math.pi * (d_mm / 2e3) ** 2 * 8960.
    return dict(current_A=i, power_W=p, copper_g=mass * 1e3, adiabatic_K_per_s=p / (mass * 385.), steady_rise_K=p * theta_KW)


def run():
    rows = []
    def add(idea, kind, **d):
        rows.append(dict(idea=idea, kind=kind, **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()}))
    add("wrist sensor shared", "calculation", **wrist_sensor())
    add("camera tactile 60 fps", "calculation+published", **camera())
    add("camera tactile 60 fps rms track err", "calculation", rms_N=track_delay_error(1.5 / 60 + .01))
    add("SMA 37um", "calculation+published", **sma())
    add("haptic LRA", "calculation", **lra_static_force())
    add("sensorless series spring", "calculation", **sensorless_spring())
    for mu in (0.3, 0.5, 0.8):
        add(f"lift by friction mu={mu}", "calculation", **lift_friction(mu=mu))
    for T in (1.0, 4.5, 6.0):
        add("differential idler imbalance", "calculation", **differential(T=T))
    for s in (10., 60., 120.):
        add(f"differential cost sensor ${s:g}", "calculation(allowances)", **differential_cost(sensor=s))
    for kc in (2000., 8000., 20000.):
        add(f"open-loop trim kc={kc:g}", "calculation", transmissibility=trim_transmissibility(2600., kc))
    for label, f in (("v6 rms max", .0717), ("v6 peak", .149), ("v7 rms max", .2835), ("v7 peak", .5)):
        add(f"trim heat {label} {f} N", "calculation", **trim_heat(f))
    for h in (0.01, 0.003, 0.001):
        add(f"dual-range flexure h={h}", "calculation", **dual_range(h))
    save_csv(OUT / "wild" / "ideas.csv", rows)
    for r in rows:
        print(r)
    return rows


if __name__ == "__main__":
    run()
