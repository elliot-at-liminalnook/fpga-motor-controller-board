"""Independent continuous-time checks on a 1 gram-force request.

Direct sums for magnetic potential, adjustable-accuracy integration,
and mechanical work balance. This reference has ideal applied current.
The later embedded simulation must charge any consumed time to response.
"""
import argparse
import math
import numpy as np
from scipy.integrate import solve_ivp
from ..baseline import save, tab
from ..held import need
from . import EVIDENCE, GF
from .cogging import simulation_map
from .detent import K, folds, learn, Readhead, calibration_turns
from .reference import rounded


def solve(c, theta_deg=296., drag=8., compensation=None, start=.1, change=GF,
          ratio=4., radius=.035, extra_mass=.010, duration=.25, tol=1e-9):
    """Perfectly rigid gear and massless elastic contact. Constant viscous drag."""
    n = np.arange(1, len(c))
    u, v = c[1:].real, -c[1:].imag
    conversion = ratio/radius
    mass = extra_mass+2.42e-6*conversion**2
    theta0 = math.radians(theta_deg)
    x0 = .00157*start**.40
    need(mass > 0. and drag >= 0. and start > 0., "passive elements")

    def angle(x):
        return theta0+conversion*(x-x0)

    def force(x):
        return (max(x, 0.)/.00157)**2.5

    def magnetic(x):
        t = n*angle(x)
        return conversion*(u@np.cos(t)+v@np.sin(t))

    def bias(x):
        if compensation is None:
            return 0.
        # Unquantized, instantaneous feedforward, learned from indicated
        # angle at the fixture. Add only the change from the held state.
        q = angle(x)
        a = q+math.radians(.25*math.sin(2*q+.45)+.05*math.sin(3*q-.31))
        orders = np.arange(1, len(compensation))*a
        return conversion*K*(compensation[1:].real@np.cos(orders)
                             -compensation[1:].imag@np.sin(orders))

    def stored(x):
        # Potential of the periodic conservative disturbance and pad.
        argument = n*angle(x)
        return ((v/n)@np.cos(argument)-(u/n)@np.sin(argument)+x*force(x)/3.5)

    applied = start+change-magnetic(x0)-bias(x0)

    def derivative(t, state):
        x, dx, _, _ = state
        effort = applied+bias(x)
        return dx, (effort+magnetic(x)-force(x)-drag*dx)/mass, effort*dx, drag*dx**2

    result = solve_ivp(derivative, (0., duration), (x0, 0., 0., 0.), method="DOP853",
                       rtol=tol, atol=tol*np.array([1.e-4, .01, 1.e-4, 1.e-4]),
                       max_step=.0025, t_eval=np.linspace(0., duration, round(1e4*duration)+1))
    need(result.success, "snap integration")
    x, speed, work, loss = result.y
    pad = (np.maximum(x, 0.)/.00157)**2.5
    pot = np.fromiter((stored(a) for a in x), float)
    balance = .5*mass*speed**2+pot-pot[0]+loss-work
    need(np.max(abs(balance)) < 1.e-9, "energy mismatch")
    return result.t, pad, speed, work, loss, balance


def run(record=False):
    base = simulation_map()
    rows, stats = [], []
    for sign in (1., -1.):
        for multiplier in (.9, 1., 1.1):
            c = base*(sign*multiplier)
            a, b = folds(c, "stress", 4., .1, grid=3072)
            # A second scan tests the first crossing in a nonmonotonic landscape.
            x, y = folds(c, "stress", 4., .1, grid=768)
            for slow, fast in ((a, x), (b, y)):
                for key in ("max_step_gf", "p95_step_gf", "median_step_gf", "unstable"):
                    need(abs(slow[key]-fast[key]) < 1.e-4, "refine first-root scan")
                stats.append(dict(chart_sign=sign, factor=multiplier, **slow))
            if multiplier != 1.:
                continue
            paired = learn(calibration_turns(c, Readhead(), 1337))
            for drag in (1., 4., 8., 16.):
                for label, comp in (("raw", None), ("map", paired)):
                    ang = float(b["worst_angle_deg"])
                    for tol in (1.e-8, 5.e-11):
                        t, pad, v, work, loss, balance = solve(c, ang, drag, comp, tol=tol)
                        if tol == 1.e-8:
                            coarse = pad
                            continue
                        check = max(abs(pad-coarse))/GF
                        need(check < .001, "trajectory tolerance")
                        mx = int(np.argmax(pad))
                        rows.append(rounded(dict(chart_sign=sign, angle_deg=ang, damping_Ns_m=drag,
                            calibration=label, peak_ms=t[mx]*1.e3, peak_N=pad[mx], end_N=pad[-1],
                            peak_increase_gf=(pad[mx]-.1)/GF, change_gf=(pad[-1]-.1)/GF,
                            speed_peak_m_s=max(abs(v)), input_uJ=work[-1]*1.e6,
                            dissipated_uJ=loss[-1]*1.e6, energy_check_nJ=max(abs(balance))*1e9,
                            convergence_gf=check), 7))
                        print(sign, ang, drag, label, rows[-1]["peak_increase_gf"], rows[-1]["change_gf"])
    save(EVIDENCE/"snap.csv", tab(rows), record)
    save(EVIDENCE/"jump_stress.csv", tab(stats), record)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record", action="store_true")
    run(ap.parse_args().record)
