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
