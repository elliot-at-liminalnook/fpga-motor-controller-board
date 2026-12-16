"""Hand calculations versus simulation for the learning study (slug: learn).

Run: python3 -B -m unittest revc.force.affordable.team.learn.test_learn
(light job, ~20 s). Tests T1-T2 run the frozen bench; T3-T4 are pure code;
T5 checks stored development results against hand-calculated bounds.
"""
import csv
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


class CopyImplementsBank(unittest.TestCase):
    """T9. The C++ copy (team/learn/sim, law bank/nn) computes the same estimate
    as the Python bank and residual network. Independent check: apply the Python
    bank (play operators and first-order lags at the 4 kHz force-sample rate) and
    the Python network to the logged readings, then compare with the
    controller's filtered estimate averaged over the last 50 ms of the 1 N hold
    (the controller's 170 Hz mean filter has unit DC gain). Tolerance 1 mN.
    Also: bank=0 reproduces the frozen bench trace bit for bit."""

    def test_bank(self):
        import json
        from . import bench as B, closed as C
        from ... import learn as L
        cals = E.cal_of(E.load("development", "none", motor="gm28s"))
        cs = c.devices("development", 1)[0]
        frozen = lab.engine(gen.profile(cs, "gm28s"), 4)
        copy = B.engine(B.wrap(gen.profile(cs, "gm28s")), 4)
        self.assertTrue(np.array_equal(np.asarray(frozen.actual), np.asarray(copy.actual)))
        for use_nn in (False, True):
            law = C.bank_law(cs.index, cals) | (C.nn_law() if use_nn else {})
            y = B.engine(B.wrap(gen.profile(cs, "gm28s")).modify(law=law), 4)
            s = np.asarray(y.sensed)[4::5]            # one fresh reading per 5 ticks
            k = 1. - np.exp(-1. / (4000 * np.array(E2.TAUS)))
            pl = np.full(3, s[0]); lg = np.full(3, s[0]); out = np.empty_like(s)
            w = [law[f"bk{i}"] for i in range(9)]
            net = L.Head.load(json.loads((E.RES / "smallres_net.json").read_text())) if use_nn else None
            for i, v in enumerate(s):
                pl = np.clip(pl, v - np.array(E2.PLAYS), v + np.array(E2.PLAYS))
                lg += k * (v - lg)
                f = w[0] * v + w[1] * v * v + w[2] + np.dot(w[3:6], pl - v) + np.dot(w[6:9], lg - v)
                if net is not None:
                    x = np.r_[v, v * v, pl - v, lg - v, f]
                    f += float(np.clip(net(x[None, :])[0, 0], -1., 1.))
                out[i] = f
            self.assertAlmostEqual(np.mean(np.asarray(y.estimated)[-1000:]), np.mean(out[-200:]),
                                   delta=.001, msg=f"nn={use_nn}")


class RelaxationLag(unittest.TestCase):
    """T10. Hand calculation behind relax.py: mode-4 lag on a relaxing object is
    v / (omega * comp) (motion.inc: correction = omega*comp*error; omega 95 /s,
    comp(4.5 N) = 1/sqrt(k^2+2*curve*F)+... taken as 6.78e-4 m/N). Check it against
    the simulated force error (request - true force) in the three One-gram
    windows for the 9 relaxing-material development devices. Tolerance: median
    |difference| <= 0.10 gf and worst <= 0.40 gf (filtering lag of the 20 ms mean
    and the omega blend near 4.5 N are not modelled). Then the stored relax.csv
    result: a first-order fit on 0.64-0.79 s predicts the W1->W2 lag change with
    median error < 0.15 gf on delayed objects, against an actual change > 0.3 gf."""

    def test_lag(self):
        from . import relax as R
        d = []
        for t in E.load("development", "none"):
            if t["job"] != 30 or t["mat"] not in ("delayed", "wu_a", "wu_b"):
                continue
            v = np.gradient(E.smooth(t["enc"], 39)) * E.HZ
            for t1 in (.84, 1.04, 1.24):
                w = R.win(t1)
                lag = np.mean(v[w]) / (R.OMEGA * R.COMP) / R.GF
                err = np.mean(t["request"][w] - t["force"][w]) / R.GF
                d.append(abs(lag - err))
        self.assertEqual(len(d), 27)
        self.assertLessEqual(np.median(d), .10)
        self.assertLessEqual(max(d), .40)
        rows = list(csv.DictReader(open(E.RES / "relax.csv")))
        dl = [r for r in rows if r["material"] == "delayed"]
        self.assertGreater(np.median([abs(float(r["change_W1W2_gf"])) for r in dl]), .3)
        self.assertLess(np.median([abs(float(r["prony_change_err_gf"])) for r in dl]), .15)


class RelaxPredictorInLoop(unittest.TestCase):
    """T11. The C++ relaxation predictor (team/learn/sim/motion.inc, law.relax).
    (a) relax=0 reproduces the frozen bench bit for bit on One-gram (job 3).
    (b) Hand calculation: with the predictor on, the remaining mode-4 lag in the
    'still' window should be the offline first-order prediction error, which
    relax.py gives as |W1..W3 error| <= 0.26 gf on relaxing objects (calc from
    simulated commanded velocity), against 0.65-1.5 gf lag without it. So on the
    delayed device 2 the 'still' step error must fall below 0.26 gf from > 0.3 gf.
    (c) On a hard (non-relaxing) device the predictor changes every One-gram
    window error by < 0.05 gf (the fitted A is near zero)."""

    def test_relax(self):
        from . import bench as B
        from ... import jobs as j
        cs = {d.index: d for d in c.devices("development", 6)}
        q0 = gen.profile(cs[2], "gm28")
        self.assertTrue(np.array_equal(np.asarray(lab.engine(q0, 3, 0).actual),
                                       np.asarray(B.engine(B.wrap(q0), 3, 0).actual)))
        res = {}
        for dev in (2, 5):
            for on in (0., 1.):
                q = B.wrap(gen.profile(cs[dev], "gm28")).modify(law=dict(relax=on))
                res[dev, on] = j.adjustments({s: B.engine(q, 3, s) for s in (0, 1, -1)})
        self.assertGreater(abs(res[2, 0.]["still_gf"]), .3)
        self.assertLess(abs(res[2, 1.]["still_gf"]), .26)
        for k in ("still_gf", "up_gf", "down_gf"):
            self.assertLess(abs(res[5, 1.][k] - res[5, 0.][k]), .05, k)


class RelaxStoredResults(unittest.TestCase):
    """T12. Stored claims in LEARN.md (relax64.json). The bare-leader and creep rows
    must reproduce the control investigator's independent development 0-63 figures
    (BULLETIN 17:31: 0.942 and 0.982, One gram 20/29 and 27/29) within 0.002; the
    predictor's tune-48 and wear claims must hold as stated."""

    def test_stored(self):
        r = json.loads((E.RES / "relax64.json").read_text())
        self.assertAlmostEqual(r["development:cand"]["mean"], .942, delta=.002)
        self.assertAlmostEqual(r["development:candcreep"]["mean"], .982, delta=.002)
        self.assertEqual(r["development:cand"]["one_gram_kept"], "20/29")
        self.assertEqual(r["development:candcreep"]["one_gram_kept"], "27/29")
        self.assertEqual(r["tune:candrelax"]["one_gram_kept"], "24/26")
        self.assertTrue(r["tune:candrelax"]["vs_bare"].startswith("+9 -0"))
        self.assertEqual(r["development/wear1.2:candrelax"]["one_gram_kept"], "28/29")
        self.assertEqual(r["development/wear1.2:candcreep"]["one_gram_kept"], "8/29")
        self.assertEqual(r["tune/wear1.2:candrelax"]["one_gram_kept"], "24/26")
        self.assertEqual(r["tune/wear1.35:candrelax"]["one_gram_kept"], "17/26")   # the failure
        self.assertEqual(r["tune/hinge0.004:candrelax"]["one_gram_kept"], "23/26")
