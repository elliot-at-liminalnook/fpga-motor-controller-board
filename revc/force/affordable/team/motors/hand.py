"""Hand calculations that the motor simulations are checked against.

All values are CALCULATIONS from stated parameters, not measurements.
Contact-referred: one output radian moves the contact `radius` metres;
one motor radian moves it mpr = radius / ratio metres.
"""
from __future__ import annotations
from math import pi, sqrt

GF = .00980665


def reflected_mass(J, radius, ratio):
    """Rotor inertia J (kg m^2) seen at the contact: J / mpr^2 (kg)."""
    return J / (radius / ratio) ** 2


def newton_per_amp(kt, radius, ratio):
    """Ideal contact force per ampere (no gear loss): kt / mpr."""
    return kt / (radius / ratio)


def friction_band(dry, per_load, force):
    """Half-width (N) of the static band at the contact: the motor force can
    sit anywhere in [F - band, F + band] without motion."""
    return dry + per_load * force


def self_locking_per_load():
    """Load-proportional friction p*F (p = 1/eta - 1). The spring can no longer
    back-drive the rotor once p*F >= F, i.e. p >= 1 (forward efficiency 0.5).
    Reducing force then needs the motor to push backwards through the band."""
    return 1.0


def capacity_margin(newton_A, trip_A, target, dry, per_load):
    """Force available at the trip current minus force needed to hold
    `target` while overcoming the friction band moving forward (N).
    Negative means an electrical trip is expected."""
    return newton_A * trip_A - (target + friction_band(dry, per_load, target))


def count_at_contact(radius, counts_per_output_turn):
    """Contact travel per encoder count (m) for an encoder on the output."""
    return radius * 2 * pi / counts_per_output_turn


def count_motor_side(radius, ratio, counts_per_motor_turn):
    """Contact travel per count for an encoder on the MOTOR shaft."""
    return radius / ratio * 2 * pi / counts_per_motor_turn


def nominal_length(f, obj=.0011, s=600., c=8e5):
    """Controller's nominal cable + face compression (m) at force f (N), a
    transcription of length() in sim/motion.inc (frozen)."""
    import numpy as np
    f = max(f, 0.)
    tendon = 2 * f / (s + np.sqrt(s * s + 2 * c * f))
    shell = np.cbrt(1e-12 + f / 9e8)
    for _ in range(3):
        shell -= (shell * (23.7 + 9e8 * shell**2) - f) / (23.7 + 2.7e9 * shell**2)
    inn = min(shell, .00026)
    if shell > inn:
        rest = max(0., f - inn * (23.7 + 9e8 * inn**2))
        a = 23.7 + 2.7e9 * inn**2
        b = 24000 / .00035 + 5.4e9 * inn
        knee = .00035
        thr = knee * (a + .5 * b * knee)
        inn += knee + (rest - thr) / (a + b * knee) if rest > thr else \
            2 * rest / (a + np.sqrt(a * a + 2 * b * rest))
    return tendon + inn + obj * np.sqrt(f)


def contact_stiffness_1N():
    """Tangent stiffness (N/m) of the nominal model at 1 N, central difference."""
    h = 1e-4
    return 2 * h / (nominal_length(1 + h) - nominal_length(1 - h))


def stored_energy(fmax, n=20000):
    """Energy (J) stored in the nominal compliance when loaded from 0 to fmax."""
    import numpy as np
    f = np.linspace(0., fmax, n + 1)
    l = np.array([nominal_length(x) for x in f])
    return float(np.sum(.5 * (f[1:] + f[:-1]) * np.diff(l)))


def passive_stop_mass(v, fmax=1.):
    """Largest contact-referred moving mass (kg) whose kinetic energy at speed v
    the compliance absorbs before the contact force reaches fmax (no braking)."""
    return 2 * stored_energy(fmax) / v**2


def braked_stop_mass(v, fmax, f_motor, delay):
    """Largest mass stopped below fmax when the motor brakes with f_motor (N)
    after a detection delay (s). During the delay the mass keeps speed v and
    compresses the compliance (stroke d1 = v*delay); afterwards the motor and
    spring absorb the rest. Energy balance, conservative (spring force taken
    at its final value only when computing the spring's share)."""
    import numpy as np
    f = np.linspace(0., fmax, 4001)
    l = np.array([nominal_length(x) for x in f])
    stroke = l[-1] - l[0]
    d_after = stroke - v * delay
    if d_after <= 0:
        return 0.
    return 2 * (stored_energy(fmax) + f_motor * d_after) / v**2


def resonance_mass(k, hz):
    """Mass above which a spring k is mass-dominated at frequency hz."""
    return k / (2 * pi * hz) ** 2


def sensorless_hold_feasible(dry, per_load, force=1., tol=.05):
    """Without a force sensor after the transmission and without dither, a
    stationary motor's contact force is only known to within the friction
    band. Family 4 needs +/-0.05 N; family 3 needs +/-0.25 gf."""
    return friction_band(dry, per_load, force) <= tol


def cogging_stiffness(force_amplitude, detent, mpr):
    """Peak position stiffness (N/m at the contact) of a cogging ripple
    F(x) = A sin(detent * x / mpr): A * detent / mpr. When it exceeds the
    controller's virtual spring (mode 4 reference_k = 16000 N/m for BLDC) the
    rotor can be held in cogging wells between force corrections."""
    return force_amplitude * detent / mpr


def voltage_headroom(max_I, r, feed, bus, r_scale=1.):
    """Bus voltage left at the current limit with a hot winding (V). Back-EMF is
    ignored because precision families run at mm/s. Positive means the current
    loop never saturates, so a hot winding only costs heat, not control."""
    return bus - max_I * (r * r_scale + feed)


def dither_ripple_ratio(f_low, f_high):
    """Mass-dominated rotor: dither displacement x = F/(m (2 pi f)^2), so the
    force ripple a dither leaves at the contact scales as 1/f^2. Returns the
    predicted ripple ratio ripple(f_low)/ripple(f_high)."""
    return (f_high / f_low) ** 2
