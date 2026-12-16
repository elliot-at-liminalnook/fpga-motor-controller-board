"""Hand calculations versus simulation for the learning study (slug: learn).

Run: python3 -B -m unittest revc.force.affordable.team.learn.test_learn
(light job, ~20 s). Tests T1-T2 run the frozen bench; T3-T4 are pure code;
T5 checks stored development results against hand-calculated bounds.
"""
import json
import unittest
import numpy as np
from .. import common as c
from ... import lab
from . import gen, est as E, est2 as E2


class StictionFloor(unittest.TestCase):
    """T1. Hand calculation: a stationary drive holds its load with motor force
    plus cogging anywhere inside +-(dry + per_load * load). GM2804 nominal:
    0.0792 + 0.0417 * 1.17 = 0.128 N at a 1 N hold (joint load 1.17 N includes
    the internal guide spring); cogging adds up to +-0.189 N (rig harmonic =
    0.00072/mpr) as a deterministic function of absolute rotor angle.
    Check: in the last 0.4 s of the 1 N hold, |NA*q + cog(angle) - joint| is
    inside each device's band (+5 % for ripple), and the band exceeds the
    0.02 N hold-bias tolerance by >3x, so the floor matters for task 4.
    First version omitted cogging and failed on device 2 (0.144 > 0.112 N)."""

    def test_band(self):
        for case in c.devices("development", 6):
            q = gen.profile(case)
            y = lab.engine(q, 4)
            sl = slice(len(y) - 8000, len(y))
            w = q.world
            pole = case.world["theta"] + w["ratio"] / w["radius"] * np.asarray(y.x)[sl]
            cog = q.rig["harmonic"] * np.sin(q.rig["detent"] * pole + q.rig["cog_phase"])
            fm = q.law["newton_A"] * np.asarray(y.q)[sl]
            joint = np.asarray(y.joint)[sl]
            band = w["dry"] + w["per_load"] * joint.mean()
            self.assertLessEqual(abs(np.mean(fm + cog - joint)), 1.05 * band, case.index)
            self.assertGreater(band, 3 * .02)


class CheapSensorModel(unittest.TestCase):
    """T2. Independent re-implementation of the declared cheap-sensor equation
    raw = beta f + bias + nonlin (f/7.649)^2 + 10 memory (f - play(f, 0.1))
          + relax (lp(f, 0.35 s) - f)
    applied to the plant's bridge force at 20 kHz. Compare its mean over the
    last 50 ms of the 1 N hold with the delivered reading. Tolerance 0.004 N
    (noise 0.001 N RMS averaged over 200 samples, CIC delay, quantization).
    A first closed-form version assumed creep had decayed and missed by up to
    0.033 N: the closed loop keeps chasing the creeping reading."""

    def test_hold(self):
        for case in c.devices("development", 4):
            q = gen.profile(case, "gm28s")
            r = gen.sensor(case)
            y = lab.engine(q, 4)
            f = np.asarray(y.bridge)
            k = 1. - np.exp(-1. / (20000 * .35))
            ret, lp = f[0], f[0]
            raw = np.empty_like(f)
            for i, v in enumerate(f):
                ret = min(max(ret, v - .1), v + .1)
                lp += (v - lp) / (.35 * 20000)
                raw[i] = (r["beta"] * v + r["bias"] + r["nonlin"] * (v / 7.649) ** 2 +
                          10 * r["memory"] * (v - ret) + r["relax"] * (lp - v))
            sl = slice(len(y) - 1000, len(y))
            self.assertAlmostEqual(np.mean(np.asarray(y.sensed)[sl]), np.mean(raw[sl]),
                                   delta=.004, msg=str(case.index))


class Causality(unittest.TestCase):
    """T3. Deployed features at time t must not change when the future changes."""

    def test_features(self):
        rng = np.random.default_rng(1)
        n = 3000
        t = {k: rng.normal(size=n) for k in ("iq", "icmd", "volt", "enc", "vel", "sensed", "request", "ang")}
        t2 = {k: v.copy() for k, v in t.items()}
        for v in t2.values():
            v[2000:] += 5.
        for fn in (E.physics, E.lagged, E2.full):
            E2._cache.clear()
            a = fn(t)[:2000]
            E2._cache.clear()
            b = fn(t2)[:2000]
            self.assertTrue(np.allclose(a, b), fn.__name__)


class BankInverse(unittest.TestCase):
    """T4. The generic memory bank can invert the declared sensor structure:
    synthetic hysteresis (memory 0.03) + creep (relax 0.06, tau 0.35 s) + gain
    and offset on a random force; per-device bank fit error < 0.008 N RMS,
    while a static fit leaves about memory = 0.03 N (hand calculation)."""

    def test_inverse(self):
        rng = np.random.default_rng(3)
        n = 12000
        f = np.clip(np.cumsum(rng.normal(0, .02, n)), 0, 4)
        ret = E2.play(f, .1)
        lpf = E2.lp(f, .35)
        s = 1.1 * f + .02 + .3 * (f - ret) + .06 * (lpf - f)
        t = dict(sensed=s, force=f)
        X = E2.bank(t)
        E2._cache.clear()
        fit = E.ridge_fit(X[:6000], f[:6000], 1e-9)
        err = np.sqrt(np.mean((fit(X[6000:]) - f[6000:]) ** 2))
        st = E.ridge_fit(E2.static(t)[:6000], f[:6000], 1e-9)
        err_s = np.sqrt(np.mean((st(E2.static(t)[6000:]) - f[6000:]) ** 2))
        self.assertLess(err, .008)
        self.assertGreater(err_s, .015)


class StoredResults(unittest.TestCase):
    """T5. Development results against hand-calculated bounds.
    Static per-device calibration cannot remove hysteresis: expected RMS at
    least sqrt(E[memory^2]) for memory ~ U(0.01,0.05) = 0.032 N; allow
    0.8x-1.9x (creep adds). Sensorless: no estimator meets the hold or touch
    estimation criteria on any device (stiction floor, T1)."""

    def test_bounds(self):
        try:
            e2 = json.loads((E.RES / "e2_dev_none.json").read_text())
            e1 = json.loads((E.RES / "dev_none.json").read_text())
        except FileNotFoundError:
            self.skipTest("run est/est2 report first")
        hand = np.sqrt((.05 ** 3 - .01 ** 3) / (3 * .04))
        self.assertGreater(e2["static_dev"]["rms_contact"], .8 * hand)
        self.assertLess(e2["static_dev"]["rms_contact"], 1.9 * hand)
        self.assertLess(e2["bank_dev"]["rms_contact"], e2["static_dev"]["rms_contact"])
        # v1 asserted median |hold bias| > 0.02 N for every sensorless model; v2
        # (cogging inputs) falsified it: network + residual reached 0.0166 N.
        # Replaced by the claim the stiction band (T1, 0.128 N >> 0.05 N) supports:
        # the hold worst-error and touch criteria fail on every device.
        for k, v in e1.items():
            self.assertTrue(v["hold_pass"].startswith("0/"), k)
            self.assertTrue(v["touch_pass"].startswith("0/"), k)


if __name__ == "__main__":
    unittest.main()


class Monitor(unittest.TestCase):
    """T6. Gain cross-check statistic r = sum(b e)/sum(e e) (monitor.py).
    Hand calculation: with e = true force and b = g * (filtered force), r = g to
    within the filter's effect on a slowly varying force (< 0.2 %). Unbiased
    linear sensorless estimators should centre on g within their per-device
    bias (~0.02-0.04 N on ~1.3 N mean contact force -> 2-3 %); the population
    network is documented to shrink toward g = 1 (median >= 0.915 at g = 0.9)."""

    def test_monitor(self):
        import csv
        try:
            rows = list(csv.DictReader(open(E.RES / "monitor.csv")))
        except FileNotFoundError:
            self.skipTest("run monitor first")
        for r in rows:
            g, med = float(r["gain"]), float(r["gain_est_median"])
            if r["model"] == "oracle":
                self.assertAlmostEqual(med, g, delta=.002)
            if r["model"] in ("lin_dev", "lin_pop", "phys_pop"):
                self.assertAlmostEqual(med, g, delta=.03)
                self.assertLess(float(r["gain_est_rms_err"]), .07)
            if r["model"] == "nn_pop" and g == .9:
                self.assertGreaterEqual(med, .915)


class StaleTemperature(unittest.TestCase):
    """T7. Hand calculation of the stale-calibration temperature penalty (E2):
    a 15 K sensor offset temp0 * 15 adds in quadrature to the nominal error:
    expected RMS = sqrt(rms_none^2 + mean_dev((temp0 * 15)^2)), using the 24
    development devices' declared temp0 draws. Tolerance +-25 % (contact-weighted
    versus device-weighted averaging). A free-air re-tare should return the error
    to within 15 % of nominal, because the declared temperature effect is a pure
    offset (temp1 = 0; a gain effect would not be removed)."""

    def test_temp(self):
        import csv
        try:
            rows = list(csv.DictReader(open(E.RES / "adapt.csv")))
        except FileNotFoundError:
            self.skipTest("run adapt first")
        get = {(r["shift"], r["retare"], r["model"]): float(r["rms_contact"]) for r in rows}
        off = np.array([gen.sensor(cs)["temp0"] * 15. for cs in c.devices("development", 24)])
        nom = get["none", "0", "bank_dev"]
        hand = np.sqrt(nom ** 2 + np.mean(off ** 2))
        self.assertLess(abs(get["temp", "0", "bank_dev"] / hand - 1.), .25)
        self.assertLess(get["temp", "1", "bank_dev"], 1.15 * nom)


class ShortCalibration(unittest.TestCase):
    """T8. Hand reasoning for the few-shot result: on a monotonic loading ramp the
    play-operator terms are constant (-h once moving up) and the creep terms are
    proportional to the ramp rate, so the bank columns become nearly collinear
    and an unregularized per-device fit is ill-conditioned. Prediction: the 0.4 s
    prefix (rising ramp only, no unloading) has a condition number >= 100x that
    of the full 3.2 s run; fewshot.csv shows the plain bank failing there
    (RMS > 0.1 N) and the population prior rescuing it (RMS < 0.06 N)."""

    def test_condition(self):
        d = E.load("development", "none", motor="gm28s")
        cal = E.cal_of(d)[0]
        X = E2.bank(cal)
        E2._cache.clear()

        def cond(n):
            Z = X[:n].copy(); sd = Z.std(0); k = sd > 1e-12
            Z[:, k] = (Z[:, k] - Z[:, k].mean(0)) / sd[k]
            return np.linalg.cond(Z)
        self.assertGreater(cond(800) / cond(6400), 100.)
        import csv
        try:
            rows = list(csv.DictReader(open(E.RES / "fewshot_gm28s.csv")))
        except FileNotFoundError:
            self.skipTest("run fewshot first")
        g = {(r["prefix_s"], r["model"]): float(r["rms_contact"]) for r in rows}
        self.assertGreater(g["0.4", "bank"], .1)
        self.assertLess(g["0.4", "bank_eb"], .06)
