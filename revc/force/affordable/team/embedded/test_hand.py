"""Hand calculation vs frozen-bench results for the outer-loop rate screens.

Run: python3 -B -m unittest revc.force.affordable.team.embedded.test_hand
Uses saved results (rates_gm28_law_n8.json, rescale_n8.json); regenerate with
rates.py and rescale.py. Pure calculations, no simulation in the test itself.
"""
import json, math, unittest
from .hand import tau, alpha_for, effective_damping, split_margin_deg
from .elab import OUT
from . import cycles


class Filter(unittest.TestCase):
    def test_tau_matches_discrete_step_response(self):
        """EMA step response after n updates is 1-(1-a)^n; exp(-nT/tau) must
        equal (1-a)^n exactly (tolerance 1e-12)."""
        a, o, n = .18, 5, 7
        T = o * 50e-6
        self.assertAlmostEqual(math.exp(-n * T / tau(a, o)), (1 - a) ** n, places=12)

    def test_rescaled_alpha_keeps_tau(self):
        for o in (10, 20, 40):
            self.assertAlmostEqual(tau(alpha_for(.18, 5, o), o), tau(.18, 5), places=12)


class RateVsDamping(unittest.TestCase):
    """Classification check: hand-calculated effective damping ratio must
    predict the simulated outcome band. zeta_eff >= 0.5 -> retention >= 0.8;
    zeta_eff < 0.2 -> retention <= 0.3; in between only ordering is required."""

    def cases(self):
        rates = json.loads((OUT / "rates_gm28_law_n8.json").read_text())
        resc = json.loads((OUT / "rescale_n8.json").read_text())
        out = []
        for o, d in rates.items():
            out.append((effective_damping(outer=int(o))["zeta_eff"], d["mean_retention"]))
        for o, d in resc.items():
            z = effective_damping(outer=int(o), alpha=alpha_for(.18, 5, int(o)))["zeta_eff"]
            out.append((z, d["mean_retention"]))
        return out

    def test_bands(self):
        for z, r in self.cases():
            if z >= .5:
                self.assertGreaterEqual(r, .8, (z, r))
            if z < .2:
                self.assertLessEqual(r, .3, (z, r))

    def test_ordering(self):
        c = sorted(self.cases())
        # Spearman-like: retention non-decreasing with zeta_eff except ties within 0.1
        for (z1, r1), (z2, r2) in zip(c, c[1:]):
            self.assertGreaterEqual(r2 + .1, r1, (z1, r1, z2, r2))


class Cycles(unittest.TestCase):
    def test_soft_float_parts_cannot_run_float_law(self):
        """Hand calc RP2040: inner 58 simple ops x ~65 cyc + 3 x ~67 + 2 x 582 ~ 5,100
        cycles x 20 kHz = 102 Mcyc/s, already 38% of both cores before the outer law."""
        load = cycles.finger_load(cycles.MCU["rp2040_float"])
        self.assertGreater(load, .6 * 2 * 133e6)

    def test_fpu_parts_fit_several_fingers(self):
        for m in ("stm32g431", "rp2350", "esp32s3"):
            load = cycles.finger_load(cycles.MCU[m])
            cap = cycles.MCU[m]["cores"] * cycles.MCU[m]["clock"] * cycles.UTIL
            self.assertGreaterEqual(cap / load, 4, m)


class CurrentLoopSeparation(unittest.TestCase):
    """Hand calc: the current PI gain is min(0.36/h, 2*pi*3500) rad/s, h the
    current-loop period. 20 kHz -> 7200 rad/s, 10 kHz -> 3600, 5 kHz -> 1800.
    The position/velocity loop natural frequency is 271 rad/s, so the
    separation ratio is 26.6, 13.3 and 6.6; the usual >=5x cascade rule
    predicts no loss at any of them. Check against timing_inner_n8.json:
    every configuration with ratio >= 5 must keep retention >= 0.9."""

    def test_separation_predicts_sim(self):
        sim = json.loads((OUT / "timing_inner_n8.json").read_text())
        wn = math.sqrt(16000 / .2178)
        for name, div in (("inner_20k", 1), ("inner_10k_outer_5k", 2), ("inner_5k_outer_5k", 4)):
            h = div * 50e-6
            ratio = min(.36 / h, 2 * math.pi * 3500) / wn
            if ratio >= 5:
                self.assertGreaterEqual(sim[name]["mean_retention"], .9, (name, ratio))


class GlobalFixedPoint(unittest.TestCase):
    """Hand calc: Q7.24 represents |x| < 2^7 = 128. The law multiplies by
    reference_k = 16000 N/m and uses 9e8 and 2.7e9 in length(), so at least
    one saturation per outer update is unavoidable; Q15.16 has resolution
    2^-16 = 1.5e-5, coarser than the 1.46e-6 m encoder step (0.0038 m/rad x
    3.83e-4 rad). Both must fail in closed loop (retention < 0.5)."""

    def test_sim_agrees(self):
        p = json.loads((OUT / "precision_n8.json").read_text())
        self.assertLess(p["q7.24"]["mean_retention"], .5)
        self.assertLess(p["q15.16"]["mean_retention"], .5)
        self.assertEqual(p["f32"]["successes"], p["native"]["successes"])
        fa = json.loads((OUT / "falsealarm_n8.json").read_text())
        self.assertGreaterEqual(fa["fixed_saturations_per_update"]["24"]["outer"], 1.)
        self.assertLess(.0038 * 3.83e-4, 2 ** -16)


class SplitRate(unittest.TestCase):
    """Hand calc (hand.split_margin_deg): phase margin of the force-shaping
    loop 90 - 95 rad/s x 1.5 T: 2 kHz 86, 1 kHz 82, 500 Hz 74, 250 Hz 57,
    200 Hz 49, 100 Hz 8 degrees. Every split rate with margin >= 45 deg must
    keep retention >= 0.9 in timing_split/slow_n8.json. The 100 Hz point
    (8 deg) kept 0.93 in sim: the calc is conservative there (gap explained
    by the 60 rad/s near-contact rate and the comp clamp)."""

    def test_margin_predicts_sim(self):
        sim = json.loads((OUT / "timing_split_n8.json").read_text()) | \
            json.loads((OUT / "timing_slow_n8.json").read_text())
        checked = 0
        for name, d in sim.items():
            if not name.startswith("split_force_") or "sensor" in name:
                continue
            hz = float(name.split("_")[2].rstrip("Hz"))
            if split_margin_deg(hz) >= 45:
                self.assertGreaterEqual(d["mean_retention"], .9, name)
                checked += 1
        self.assertGreaterEqual(checked, 5)


if __name__ == "__main__":
    unittest.main()
