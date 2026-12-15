"""Identify magnetic detents with paired turns and test passive load jumps.

The calibrator receives indicated angle and current only. It has no access
to chart harmonics. These are virtual measurements on a speed-controlled
fixture, not a calibration of a real motor. SI units except marked fields.
"""
import argparse
import math
from dataclasses import dataclass
import numpy as np
from ..baseline import save, tab
from ..held import need
from . import GF, EVIDENCE
from .cogging import torque, simulation_map, coefficients
from .reference import rms, rounded
from .scales import INDEX, HARD

R = .035
K = .030721179*math.sqrt(.75*1.53)  # GL30 torque per peak phase amp, inferred from Km
TAU = math.tau
N = 16384


def phase(n):
    return TAU*np.arange(n)/n


def sample(table, theta):
    # Wrap around the encoder zero in both directions.
    f = np.asarray(theta)*(len(table)/TAU)
    j = np.floor(f).astype(np.int64)
    return table[j % len(table)] + (f-j)*(table[(j+1) % len(table)]-table[j % len(table)])


def directly(c, theta):
    """Independent polynomial series evaluation, used instead of the interpolator."""
    return np.polynomial.polynomial.polyval(np.exp(1j*theta), c).real


@dataclass(frozen=True)
class Readhead:
    label: str = "legacy"
    bits: int = 14
    sigma_deg: float = .06
    bias_deg: float = 0.
    us: float = 100.
    shape_deg: float = .25

    def measure(self, theta, rate, noise):
        t = theta - rate*self.us*1.e-6
        error = (self.shape_deg*np.sin(2*t+.45) + .05*np.sin(3*t-.31)
                 + self.bias_deg + self.sigma_deg*noise)
        step = TAU/2**self.bits
        return np.rint((t+np.deg2rad(error))/step)*step


def calibration_turns(c, reader, seed, count=4, friction=.00035):
    """Constant 1 rad/s in either direction. Current needed to cancel disturbance."""
    generator = np.random.default_rng(seed)
    n = 2048
    result = []
    for sign in (-1, 1):
        turns = []
        for _ in range(count):
            # Distinct asynchronous measurements per pass.
            theta = sign*(phase(n)+generator.uniform(0., TAU/n))
            a = reader.measure(theta, sign, generator.standard_normal(n))
            iq = (sign*friction-directly(c, theta))/K
            # Simulated single-channel 12-bit +/- 4 A recorder.
            iq = np.rint((iq+generator.normal(0, .001, n)) * 512.)/512.
            turns.append(np.column_stack((a, iq)))
        result.append(np.vstack(turns))
    return result


def learn(turns, last=96):
    """Estimate cancellation current by fitting a Fourier series to the turn data."""
    need(len(turns) == 2, "both directions required")
    fits = []
    for raw in turns:
        angle, current = raw.T
        a = np.remainder(angle, TAU)
        need(np.max(np.diff(np.r_[np.sort(a), a.min()+TAU])) < .025
             and np.all(np.isfinite(current)), "gaps or bad current in calibration")
        # Project on uniform phase bins by periodic interpolation. Collapse
        # multiple observations at exactly the same encoder code first.
        x, ind, num = np.unique(a, return_inverse=True, return_counts=True)
        v = np.bincount(ind, weights=current)/num
        fit = np.interp(phase(4096), x, v, period=TAU)
        fits.append(coefficients(fit, last))
    return (fits[0]+fits[1])*.5


def harmonics_evidence(plant, seed=1337):
    rows, calibrated = [], {}
    queries = phase(N)+.000173
    truth = directly(plant, queries)
    for reader in (Readhead(), Readhead("fine", 16, .01, 0., 30.)):
        turns = calibration_turns(plant, reader, seed)
        for order in (0, 28, 84, 96, 144, 320):
            estimate = learn(turns, order) if order else np.zeros(1, dtype=complex)
            table = torque(estimate, N)
            cases = [
                ("fixed", 0., 0., 0., 0., 1., 1.),
                ("still", 0., 0., 1., 0., 1., 1.),
                ("stable16", 0., 0., .25, 0., 1., 1.),
                ("reset", .04, 0., 1., 0., 1., 1.),
                ("remount", .2, .05, 1., 0., 1., 1.),
                ("move", 0., 0., 1., 20., 1., 1.),
                ("shared_drop", .02, 0., 1., 0., .96, .96),
                ("split_drop", .02, 0., 1., 0., .94, .97),
            ]
            for i, (case, offset, extra, m, speed, cog, gain) in enumerate(cases):
                # Apply the specified nuisance realization to every fit.
                rng = np.random.default_rng(seed+10+i)
                run = Readhead(reader.label, reader.bits, reader.sigma_deg*m,
                               offset, reader.us, reader.shape_deg+extra)
                indicated = run.measure(queries, speed, rng.standard_normal(len(queries)))
                applied = sample(table, indicated)
                error = truth*cog+gain*K*applied
                smooth = sample(table, queries+np.deg2rad(
                    run.shape_deg*np.sin(2*queries+.45)+.05*np.sin(3*queries-.31)+offset))
                if order == 96 and case in ("fixed", "reset", "remount", "split_drop"):
                    residual = truth*cog+gain*K*smooth
                    # Fit to the smooth, periodic residual. No noisy angle
                    # samples enter the quasistatic stability calculation.
                    c = coefficients(residual, 160)
                    c *= np.exp(-1j*np.arange(len(c))*.000173)
                    calibrated[reader.label+"_"+case] = c
                eq = error*4./R/GF
                rows.append(rounded(dict(head=reader.label, order=order, condition=case,
                                   seed=seed, error_rms_mNm=rms(error)*1.e3,
                                   q_peak_mA=max(abs(applied))*1000, direct_rms_gf=rms(eq)/4.,
                                   ratio4_rms_gf=rms(eq), ratio4_p95_gf=np.percentile(abs(eq),95),
                                   ratio4_max_gf=max(abs(eq)), frac_exceed_gf=np.mean(abs(eq)>1.))))
    return rows, calibrated


def fields(c):
    """Calculate torque and angular derivative on the same periodic grid."""
    return torque(c, N), torque(c, N, d=1)


def start_condition(field, angles, n, force, spring=INDEX):
    shape, slope = field
    slope = sample(slope, angles)*(n/R)**2
    stabilizing = 1./spring.compliance(force)-slope
    return sample(shape, angles)*n/R, stabilizing


def find_first(shape, angles, start, goal, n, spring, resolution=2048):
    """First opposing force along the direction of motion.

    Monotone movement under overdamped dynamics. An initial stable
    equilibrium is assumed. No dynamic damping or inertia estimate.
    """
    direction = 1. if goal > start else -1.
    need(start > 0. and (goal > 0. or direction < 0.) and goal != start and
         n > 0 and resolution >= 128, "invalid force step")
    x0 = spring.x(start)
    lo = goal if direction > 0. else 0.
    # Changes in cogging torque cannot exceed the whole peak-to-peak swing.
    end = spring.x(lo+np.ptp(shape)*n/R+1.e-8) if direction > 0. else 0.
    desired = goal-sample(shape, angles)*n/R
    def margin(x, angle, target):
        load = np.maximum(0., x/spring.metres)**(1./spring.power)
        drive = target + sample(shape, angle+n*(x-x0)/R)*n/R
        return direction*(load-drive)
    answers = []
    for i in range(0, len(angles), 32):
        a = angles[i:i+32]
        u = desired[i:i+32]
        grid = np.linspace(x0, end, resolution+1)
        reached = margin(grid[None, :], a[:, None], u[:, None]) >= 0.
        cross = np.argmax(reached, axis=1)
        if direction > 0.:
            need(np.min(cross) > 0, "unbracketed increasing load")
        before = grid[np.maximum(cross-1, 0)]
        after = grid[cross]
        for _ in range(28):
            mid = .5*(before+after)
            done = margin(mid, a, u) >= 0.
            before = np.where(done, before, mid)
            after = np.where(done, mid, after)
        # Opening past the surface counts as zero load.
        answers.append(np.where(cross == 0, 0., (after/spring.metres)**(1./spring.power)))
    return np.concatenate(answers)


def folds(c, label, n, force, spring=INDEX, grid=2048, total=720):
    field = fields(c)
    angles = phase(total)
    _, k = start_condition(field, angles, n, force, spring)
    ok = k > 0.
    need(ok.any(), "no stable start")
    for sign in (-1, 1):
        load = find_first(field[0], angles[ok], force, force+sign*GF, n, spring, grid)
        gain = sign*(load-force)/GF
        worst = np.argmax(gain)
        yield rounded(dict(model=label, path=spring.name, ratio=n, preload_N=force,
                           change_gf=sign, angles=total, unstable=int((~ok).sum()),
                           stable=int(ok.sum()), k_min_N_m=min(k),
                           median_step_gf=np.median(gain), p95_step_gf=np.percentile(gain,95),
                           max_step_gf=max(gain), worst_angle_deg=np.rad2deg(angles[ok][worst]),
                           off_by_half=int(np.sum(abs(gain-1.)>.5)),
                           jump_5gf=int(np.sum(gain>5.))))


def run(record=False):
    c = simulation_map()
    rows, calibrated = harmonics_evidence(c)
    save(EVIDENCE/"magnet.csv", tab(rows), record)
    outcomes = []
    for label, model in {"raw": c, "null": c*0., **calibrated}.items():
        for n in ((1., 2., 3., 4., 6.) if label == "raw" else (4.,)):
            for f in (.02, .1, .5, 1., 2., 3.):
                outcomes.extend(folds(model, label, n, f, grid=768))
        if label == "raw":
            outcomes.extend(folds(model, label, 4., .1, HARD, grid=768))
    save(EVIDENCE/"folds.csv", tab(outcomes), record)
    for r in rows:
        if r["order"] == 96 and r["condition"] in ("still","remount","move","split_drop"):
            print(r["head"], r["condition"], r["ratio4_rms_gf"], r["ratio4_p95_gf"])
    for r in outcomes:
        if r["ratio"] == 4. and r["preload_N"] == .1 and r["change_gf"] == 1:
            print(r["model"], r["path"], r["unstable"], r["max_step_gf"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true")
    run(parser.parse_args().record)
