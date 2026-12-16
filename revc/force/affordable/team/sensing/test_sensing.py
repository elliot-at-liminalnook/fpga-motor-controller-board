"""Hand calculations against the sensing simulations (project verification rule).

Run: python3 -B -m unittest revc.force.affordable.team.sensing.test_sensing
Tests that need a simulation output skip (and say so) if the CSV is absent.
"""
import csv, math, unittest
from pathlib import Path
import numpy as np
from . import hall
from .candidates import CANDIDATES, cost, UV_PER_GF_33

OUT = Path(__file__).resolve().parents[5] / "revc/out/affordable/team/sensing"
GF = 0.00980665


def load(name):
    p = OUT / name
    if not p.is_file():
        raise unittest.SkipTest(f"{p} missing; run the simulation first")
    with open(p) as f:
        return list(csv.DictReader(f))


class Hall(unittest.TestCase):
    def test_long_magnet_face_field_is_half_remanence(self):
        # Textbook limit: at the face of a very long cylinder B = Br/2.
        self.assertAlmostEqual(hall.field(0., R=1e-3, L=10.), hall.BR / 2, delta=1e-4)

    def test_far_field_dipole(self):
        # Far on-axis: B ~ Br R^2 L / (2 z^3) (dipole). 1 % at z = 20 R.
        R, L, z = 1.5e-3, 2e-3, 0.05
        dip = hall.BR * R**2 * L / (2 * (z + L / 2)**3)   # distance to magnet centre
        self.assertAlmostEqual(hall.field(z, R, L) / dip, 1.0, delta=0.02)

    def test_force_noise_is_k_sigma_over_slope(self):
        # Hand calc: sigma_F = k * sigma_B / (dB/dz), recomputed independently.
        d = hall.design(0.5, noise_uT=68.)
        k = 7.5 / 0.5e-3
        z = d["gap_mm"] * 1e-3
        h = 1e-6
        slope = (hall.field(z - h) - hall.field(z + h)) / (2 * h)
        self.assertAlmostEqual(d["noise_gf"], k * 68e-6 / slope / GF, delta=0.02 * d["noise_gf"])
        # Range check: the closest approach stays within the +-40 mT range.
        self.assertLessEqual(hall.field(hall.gap_for(.038)), .0381)

    def test_averaging(self):
        self.assertAlmostEqual(hall.averaged(4., 50e-6, 45e-3), 4 / math.sqrt(900), places=6)


class Converters(unittest.TestCase):
    def test_hx711_noise_in_gf(self):
        # 800 uV/V * 3.3 V / 780 gf = 3.385 uV/gf; 90 nV -> 0.0266 gf.
        self.assertAlmostEqual(UV_PER_GF_33, 3.3846, places=3)
        n = CANDIDATES["bridge_hx711_bound"]["rig"]["force_rms"] / GF
        self.assertAlmostEqual(n, 0.0266, delta=0.0005)

    def test_costs_positive_and_bridge_matches_bridge_md(self):
        # BRIDGE.md: $6 bar + $3.84 amplifier + quarter of $7.14 converter.
        self.assertAlmostEqual(cost("bridge_amp"), 6 + 3.84 + 7.14 / 4 + 1.0, delta=0.01)
        self.assertEqual(cost("sensorless_gm28"), 0.0)


class Sensorless(unittest.TestCase):
    def test_friction_band_hand_calc_vs_simulation(self):
        # Hand calc (prototype.configuration, gm28): dry = loss*k*0.28 = 0.079 N,
        # per_load = 1/0.96-1 = 0.0417. Static band at 1 N: +-0.121 N = +-12.3 gf.
        # A uniform error over that band has RMS 12.3/sqrt(3) = 7.1 gf.
        dry = .025 * (.043 / .0038) * .28
        band_gf = (dry + (1 / .96 - 1) * 1.0) / GF
        self.assertAlmostEqual(band_gf, 12.3, delta=0.1)
        rows = load("sensorless_gm28_0.csv")
        own = np.median([float(r["own_rms_gf"]) for r in rows if r["family"] in ("4", "10")])
        # Tolerance: simulation within a factor 0.5-3 of the uniform-band RMS.
        # Gap explained in SENSING.md: dynamics, cable and cogging add error.
        self.assertGreater(own, 0.5 * band_gf / math.sqrt(3))
        self.assertLess(own, 3.0 * band_gf / math.sqrt(3))
        # Conclusion under test: >= 10x the 0.5 gf Touch tolerance and > 2.5 gf
        # Track RMS limit, even fitted per device in-sample.
        self.assertGreater(own, 10 * 0.5)


class NoiseThreshold(unittest.TestCase):
    def test_touch_noise_threshold(self):
        # Hand calc: loop passes noise with equivalent bandwidth ~ pi/2 * 15 Hz
        # = 23.6 Hz of a 2 kHz Nyquist band -> 0.109 x sigma at the contact.
        # Touch needs 3 x 0.109 sigma < 0.5 gf -> sigma* ~ 1.5 gf = 0.015 N.
        sigma_star = 0.5 * GF / (3 * math.sqrt(2 * (math.pi / 2 * 15.) / 4000.))
        self.assertAlmostEqual(sigma_star, 0.015, delta=0.001)
        rows = load("sweep_force_rms.csv")
        base = load("sweep_baseline.csv")
        ok = lambda rs, tag: sum(int(r["success"]) for r in rs if r["tag"] == tag and r["family"] == "1")
        b = ok(base, "baseline=None")
        # At sigma*/1.5 (0.01 N) keep >= 90 % of baseline; at 2 sigma* (0.03 N) <= 50 %.
        self.assertGreaterEqual(ok(rows, "force_rms=0.01"), 0.9 * b)
        self.assertLessEqual(ok(rows, "force_rms=0.03"), 0.5 * b)


if __name__ == "__main__":
    unittest.main()


class EquivalentNoise(unittest.TestCase):
    """Hand calc: noise matters through its density. Express each candidate's
    noise as the per-sample noise at 4 kHz with the same density:
    sigma_eq = sigma * sqrt(4000 / f_out), f_out = 20000 / force_period.
    Prediction: among candidates that differ mainly in noise (Hall, optical,
    bridge with the same 0.002 N hysteresis class), retention falls
    monotonically with sigma_eq."""

    def test_ranking_follows_sigma_eq(self):
        from . import analyze
        from .candidates import rig
        p = OUT / "candidates_development_0_24.csv"
        if not p.is_file():
            raise unittest.SkipTest("run candidates first")
        names = ["bridge_amp", "hall_mlx_x2_stop", "hall_tmag_x4", "hall_mlx_soft",
                 "optical_flexure", "hall_tmag_avg", "hall_tmag_fast"]
        lines = {x[0]: x[2] for x in analyze.report([str(p)])}
        eq = []
        for n in names:
            r = rig(n)
            eq.append(r["force_rms"] * math.sqrt(4000 / (20000 / r["force_period"])))
        ret = [lines[n] for n in names]
        # Spearman rank correlation must be strongly negative (<= -0.9).
        rx = np.argsort(np.argsort(eq)); ry = np.argsort(np.argsort(ret))
        rho = np.corrcoef(rx, ry)[0, 1]
        self.assertLessEqual(rho, -0.9)


class ShearCoupling(unittest.TestCase):
    def test_small_offset_matches_three_r2_over_z2(self):
        # Hand calc: Bz(r)/Bz(0) = 1 - 3 (r/z)^2 + O(r^4) for an axial dipole.
        gf, rel = hall.shear_coupling(0.1, 4.0)
        self.assertAlmostEqual(rel, 3 * (0.1 / 4.0) ** 2, delta=0.05 * 3 * (0.1 / 4.0) ** 2)
        # 30 mT x 0.1875 % x 590 N/T = 0.0332 N = 3.38 gf
        self.assertAlmostEqual(gf, 30e-3 * rel * 590 / GF, places=6)
        self.assertAlmostEqual(gf, 3.38, delta=0.05)


class CreepThreshold(unittest.TestCase):
    def test_one_gram_creep_threshold(self):
        # Hand calc: the relaxing term (tau 0.35 s, measure.hpp) still carries
        # relax x 4.5 N x exp(-0.25/0.35) when the first 200 ms window starts
        # (ramp ends ~0.59 s, window at 0.84 s); it moves by a fraction
        # 1 - exp(-0.2/0.35) = 0.435 across the window. One gram tolerates
        # 0.25 gf relative error -> relax* = 0.00245 / (4.5 x 0.490 x 0.435) = 0.0026.
        rstar = 0.25 * GF / (4.5 * math.exp(-0.25 / 0.35) * (1 - math.exp(-0.2 / 0.35)))
        self.assertAlmostEqual(rstar, 0.0026, delta=0.0002)
        rows = load("sweep_relax_fine.csv")
        base = load("sweep_baseline.csv")
        ok = lambda rs, tag: sum(int(r["success"]) for r in rs if r["tag"] == tag and r["family"] == "3")
        b = ok(base, "baseline=None")
        # Tolerance: factor ~2.5 either side of relax*: 0.001 keeps >= 80 %, 0.003
        # (just above relax*) loses at least 30 % of baseline One-gram successes.
        self.assertGreaterEqual(ok(rows, "relax_fine=0.001"), 0.8 * b)
        self.assertLessEqual(ok(rows, "relax_fine=0.003"), 0.7 * b)


class Fusion(unittest.TestCase):
    def test_current_cannot_fill_the_fast_band(self):
        # Hand calc: 0.22 gf white noise at 770 Hz through a first-order
        # low-pass at fc keeps 0.22 sqrt(pi fc / 770): 0.031 gf at 5 Hz.
        self.assertAlmostEqual(.22 * math.sqrt(math.pi * 5 / 770.), 0.0314, delta=0.0005)
        rows = load("fusion.csv")
        for r in rows:
            # Claim under test: the current error that fusion would inject is
            # at least 10x the Hall noise it would remove (sim shows ~100x).
            self.assertGreater(float(r["hp_current_rms_median_gf"]), 10 * float(r["hall_lp_noise_gf"]))


class TravelBudget(unittest.TestCase):
    def test_sensing_spring_adds_force_over_stiffness(self):
        # Hand calc: a series sensing spring k adds peak_F / k of driven travel.
        # Device 1, Squeeze, k = 5 N/mm: ~4.1 N / 5000 N/m = 0.82 mm. Tolerance 10 %.
        from .. import common as c
        from .compliance import beam
        cs = c.devices("development", 2)[1]
        a = c.family(c.cheap(cs), 5)
        b = c.family(c.cheap(cs).modify(world=beam(cs, 5000.)), 5)
        extra = b["travel_mm"] - a["travel_mm"]
        self.assertAlmostEqual(extra, b["peak_N"] / 5000. * 1e3, delta=0.1 * extra)
        self.assertGreater(b["travel_mm"], 8.0)   # the protocol cap it breaks


class StrayField(unittest.TestCase):
    def test_motor_lead_field(self):
        # Hand calc, Ampere's law: B = 2e-7 T m/A x I / r -> 1 A at 10 mm = 20 uT;
        # through the 590 N/T design ratio = 0.0118 N = 1.20 gf.
        self.assertAlmostEqual(hall.wire_field_uT(1., 10.), 20.0, places=6)
        self.assertAlmostEqual(hall.field_to_gf(20.), 1.2033, delta=0.001)
        # A tight go-and-return pair falls as 1/r^2: 10x less at 10 mm for 1 mm spacing.
        self.assertAlmostEqual(hall.pair_field_uT(1., 1., 10.), 2.0, places=6)


class StationCurve(unittest.TestCase):
    def test_hall_needs_multipoint_calibration(self):
        # Hand calc for a 2-point (gain + zero) line through a curved B(z):
        # max error ~ F_span * dz * |B''| / (8 |B'|) at mid-span (parabolic
        # approximation). dz = 0.33 mm, design hall_x2_stiff.
        R, L = .5e-3, 1e-3
        z0 = hall.gap_for(.038, R, L) + .33e-3
        zm, h = z0 - .165e-3, 1e-6
        b1 = (hall.field(zm + h, R, L) - hall.field(zm - h, R, L)) / (2 * h)
        b2 = (hall.field(zm + h, R, L) - 2 * hall.field(zm, R, L) + hall.field(zm - h, R, L)) / h**2
        est_gf = 5.0 * .33e-3 * abs(b2) / (8 * abs(b1)) / GF
        _, sim_gf = hall.calibration_error(1, 2, R=R, L=L)
        # Tolerance: parabolic estimate within a factor of 2 of the exact fit error.
        self.assertGreater(sim_gf, 0.5 * est_gf)
        self.assertLess(sim_gf, 2.0 * est_gf)
        self.assertGreater(sim_gf, 20.)                   # a gain-only station fails
        self.assertLess(hall.calibration_error(4, 9, R=R, L=L)[1], 0.1)   # 9-point quartic works
