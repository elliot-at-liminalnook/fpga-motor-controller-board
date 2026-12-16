"""Hand calculations for the outer-rate result (calc, no simulation).

Position/velocity part of mode 4: F = k (point - x) + kd (v_ref - v_hat),
with v_hat an exponential moving average updated every T = outer*50 us:
    v_hat += alpha (dx/T - v_hat)  ->  time constant tau = T (1-alpha)/alpha
                                         (exact discrete: -T/ln(1-alpha))
At the natural frequency w_n = sqrt(k/m) the damping force lags by
    phi = atan(w_n tau) + w_n * 1.5 T     (filter + zero-order hold and one
                                           update of computation delay)
and only kd cos(phi) of the damping survives: zeta_eff = zeta cos(phi).
"""
import math

DT = 50e-6


def tau(alpha, outer):
    T = outer * DT
    return -T / math.log(1 - alpha) if alpha < 1 else 0.


def alpha_for(alpha0, outer0, outer):
    """alpha at a new rate that keeps the filter time constant."""
    t = tau(alpha0, outer0)
    T = outer * DT
    return min(1.0, 1 - math.exp(-T / t))


def effective_damping(k=16000., m=.2178, kd=89.72, alpha=.18, outer=5):
    wn = math.sqrt(k / m)
    zeta = kd / (2 * math.sqrt(k * m))
    T = outer * DT
    phi = math.atan(wn * tau(alpha, outer)) + wn * 1.5 * T
    return dict(wn=wn, zeta=zeta, phi_deg=math.degrees(phi), zeta_eff=zeta * math.cos(phi))


if __name__ == "__main__":
    for o in (5, 10, 20, 40, 80):
        print(o, 20000 / o, {k: round(v, 3) for k, v in effective_damping(outer=o).items()},
              "rescaled:", {k: round(v, 3) for k, v in effective_damping(outer=o, alpha=alpha_for(.18, 5, o)).items()})


def split_margin_deg(force_hz, omega=95., outer_hz=4000.):
    """Force-shaping loop as an integrator with gain ~omega (comp ~ 1/k, so
    d(force)/dt ~ omega * error): crossover omega rad/s. Holding the shaped
    velocity request for T = 1/force_hz adds ~1.5 T of delay (hold + update).
    Phase margin = 90 deg - omega * 1.5 T (degrees). Conservative: the near
    contact rate is 60 rad/s, and comp is clamped."""
    T = 1. / force_hz
    return 90. - math.degrees(omega * 1.5 * T)
