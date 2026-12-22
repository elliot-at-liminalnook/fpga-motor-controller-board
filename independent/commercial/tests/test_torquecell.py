"""Torque-measurement study: hand calculations, known-answer checks and kept failures. Fast."""
import csv, json, math, pathlib, unittest
import numpy as np
from independent.commercial.studies.torquecell import budget as B, simulate as M
D = pathlib.Path(B.__file__).resolve().parent


class Budget(unittest.TestCase):
    @classmethod
    def setUpClass(c): c.r = B.run()

    def test_joint_peaks_by_hand(self):
        J = B.joints()                                   # kt*gear*efficiency*peak amps
        self.assertAlmostEqual(J["finger"]["peak"], .02 * 10 * .7 * 5); self.assertAlmostEqual(J["arm"]["peak"], .05 * 8 * .8 * 30); self.assertAlmostEqual(J["heavy"]["peak"], .08 * 8 * .9 * 60)

    def test_friction_matches_first_round(self):
        c = json.loads((D.parents[1] / "external/mechanics/compare_result.json").read_text())["joints"]
        for n, k in (("arm", "planetary 9:1 (AK80-9)"), ("heavy", "planetary 9:1 (AK80-9)"), ("finger", "spur servo XL330, half holding band")):
            self.assertAlmostEqual(B.friction(n, c[n]["load_nm"]), c[n]["transmissions"][k]["friction_nm"], places=4)

    def test_heavy_lever_by_hand(self):
        # 34.56 N.m range. Creep .05%/(1-e^-.3) = .1929% = .06667; three 0.05% terms = .01728; zero .005*35 = .175% = .06048;
        # gain .175% of 8.64 = .01512; amplifier 3.5/3300 = .03665; stiction .5% = .1728; side .429/54.384*.3*8.64 = .02045; weight .25% = .0216
        t = [.06667, .01728, .01728, .01728, .06048, .01512, .03665, .1728, .02045, .0216]
        self.assertAlmostEqual(self.r["joints"]["heavy"]["options"]["load cell on a lever"]["rss_nm"], math.sqrt(sum(x * x for x in t)), delta=2e-4)

    def test_two_ordinary_encoders_by_hand(self):
        # 2 degrees of twist is full scale, so two 0.8 degree errors make .8*sqrt(2)/2 = 56.6% of range
        t = self.r["joints"]["heavy"]["options"]["two ordinary encoders, AS5047P"]["terms_nm"]["angle error"]
        self.assertAlmostEqual(t / 34.56, .8 * 2**.5 / 2, places=6)

    def test_swept_encoders_keep_a_tenth_of_the_error(self):   # kept review failure: raw encoders were compared with calibrated ones
        o = self.r["joints"]["heavy"]["options"]; k = "two ordinary encoders, AS5047P"
        self.assertAlmostEqual(o[k + ", after an unloaded sweep"]["terms_nm"]["angle error"], .05657 * 34.56, places=3); self.assertGreater(o[k]["terms_nm"]["angle error"], 19)

    def test_rotor_reaction_by_hand(self):              # kept review failure: named in words, never sized. J*N*a = .0003125*8*100
        r = self.r["heavy_rotor_nm"]; a, b = r["rotor_j"], r["rotor_j_likely"]
        self.assertAlmostEqual(a["false reading of a floating housing"], .25, places=4); self.assertAlmostEqual(b["false reading of a floating housing"], .424, places=4)
        self.assertAlmostEqual(b["left after subtracting"], .0848, places=4); self.assertAlmostEqual(a["same term in a torque estimate from current"], 2., places=4)      # current sees N times more

    def test_lever_travel_by_hand(self):                # springs in series must land on the goal frequency
        r = self.r["heavy_lever_travel"]; k = 490.3 * .075**2 / (r["largest_travel_mm"] / 1000); K = 21762
        self.assertAlmostEqual(175 * math.sqrt(k / (k + K)), 100, delta=.2)

    def test_limits_on_the_sheets_are_recorded(self):   # kept review failure: a side-load rating we had already downloaded was reported as not found
        self.assertEqual((B.S["flange_radial"], B.S["flange_axial"], B.S["tal220_comp_max"], B.S["tal221_op_max"]), (50, 120, 40, 40))
        self.assertGreater(25 + 25, B.S["tal220_comp_max"])       # the simulated session ends hotter than the sheets cover

    def test_earth_field_by_hand(self):
        self.assertAlmostEqual(self.r["joints"]["heavy"]["options"]["magnetoelastic disk (research)"]["terms_nm"]["Earth's field"], 133 * .05 / 6.15, places=5)

    def test_tracked_file_is_current(self): self.assertEqual(json.loads((D / "budget.json").read_text()), json.loads(json.dumps(self.r)))

    def test_every_number_has_a_label(self):
        ok = {"vendor code executed", "reimplementation", "documented by vendor", "published measurement", "our simulation", "estimate", "unknown"}
        for r in csv.DictReader((D / "sources.csv").read_text().splitlines()): self.assertIn(r["label"], ok, r["id"]); self.assertTrue(r["source"], r["id"])


def quiet(kind="homemade", name="heavy", FS=34.56, **kw):
    s = M.Sensor(kind, name, FS, 8.64, 1, np.random.default_rng(0)); z = np.zeros(1)
    s.gain = 1 + z; s.zero = s.side = s.bend = s.creep = s.tz = s.tg = z; s.noise = 0; s.wstep = 0; s.st.r = z
    s.loop = z + kw.get("loop", 0); s.w = s.loop[None] / (6 * M.NPLAY[:, None] * FS); return s


class Model(unittest.TestCase):
    def test_hysteresis_loop_width(self):                # full-range cycle must reproduce the stated loop width
        s = quiet(loop=1.6); rng = np.random.default_rng(0); y = {}
        for lap in range(2):
            for d, xs in (("up", np.linspace(-34.56, 34.56, 401)), ("down", np.linspace(34.56, -34.56, 401))):
                for x in xs:
                    v = s.step(np.array([x]), 0., 25., 0., rng)[0]
                    if abs(x) < 1e-9: y[d] = v
        self.assertAlmostEqual(y["down"] - y["up"], 1.6, delta=.02)

    def test_warm_up_slope_is_recovered(self):           # kept failure: a broadcast bug fitted noise instead of drift
        s = quiet(); s.tz = np.array([.004]); s.noise = .001
        self.assertAlmostEqual(M.warm_slope(s, np.random.default_rng(1))[0], .004, delta=2e-4)

    def test_mount_stiction(self):                       # a push smaller than stiction must not show
        s = quiet(); s.st.r = np.array([.2]); rng = np.random.default_rng(0)
        self.assertAlmostEqual(s.step(np.array([.19]), 0., 25., 0., rng)[0], 0); self.assertAlmostEqual(s.step(np.array([.5]), 0., 25., 0., rng)[0], .3)

    def test_creep_matches_the_cell_sheet(self):        # kept review failure: another maker's 30 min figure was used. TAL sheets: .05% of load in 3 min
        s = quiet(); s.creep = np.array([B.creep_final() / 100]); rng = np.random.default_rng(0)
        for _ in range(900): y = s.step(np.array([10.]), 0., 25., 0., rng)     # 900 x .2 s = 3 min
        self.assertAlmostEqual(y[0] - 10, .005, delta=5e-5)

    def test_hard_stop_does_not_shrink_the_bearing(self):   # kept failure: scaling stiction with the cell made a stop look 2 to 4 times better
        a, b = (M.Sensor(k, "heavy", fs, 8.64, 64, np.random.default_rng(3), bearing=34.56).stick for k, fs in (("lever", 34.56), ("lever with stop", 12.96)))
        np.testing.assert_allclose(a, b); self.assertTrue(.0518 <= b.min() and b.max() <= .1729)

    def test_drift_can_steepen_above_40_c(self):        # 60 C with a knee of 3: 35 + 2*20 = 75 degrees' worth
        s = quiet(); s.tz = np.array([.01]); s.knee = 3.; self.assertAlmostEqual(s.step(np.zeros(1), 0., 60., 0., np.random.default_rng(0))[0], .75)

    def test_agrees_with_published_experiments(self):    # kept failure: the first model was five times too good
        c = M.published_checks(); h = c["home-made gauges RMS, N.m"]; f = c["bought flange 1 h drift RMS, N.m"]
        self.assertTrue(.6 < h["model"] / h["published"] < 1.7, h); self.assertTrue(.75 * f["published"][0] < f["model"] < 1.25 * f["published"][1], f)

    def test_moving_friction_model_is_near_published(self):   # 0.39 N.m published at constant temperature; ours also warms up
        r = M.study("heavy", "current", "development", .002)["friction model, magnet heat"]
        self.assertTrue(.3 < float(np.median(r["moving"]["p95"])) < .65)

    def test_current_error_matters_after_calibration(self):   # kept failure: a fixed offset was absorbed by the fit
        a, b = (float(np.median(M.study("finger", "current", "development", x, True)["friction model, magnet heat"]["all"]["rms"])) for x in (.002, .2))
        self.assertGreater(b, 3 * a)


class Result(unittest.TestCase):
    def test_conclusions_hold_in_the_tracked_result(self):
        J = json.loads((D / "simulation.json").read_text())["joints"]; p = lambda n, k: J[n][k]["confirmation"]
        for n in ("finger", "arm", "heavy"):
            for w in ("moving", "still"): self.assertLess(2 * p(n, "lever")[w]["p95"]["median_unit"], p(n, "current, 2 mA")[w]["p95"]["median_unit"])
            self.assertGreater(p(n, "spring two ordinary")["all"]["p95"]["median_unit"], p(n, "current, 20 mA")["all"]["p95"]["median_unit"])
        self.assertGreater(p("heavy", "current, 2 mA")["moving"]["p95"]["median_unit"], .8 * p("heavy", "current, 200 mA")["moving"]["p95"]["median_unit"])
        r = M.study("arm", "lever", "confirmation"); k = J["arm"]["lever"]
        self.assertAlmostEqual(float(np.median(r[k["chosen_recipe"]]["all"]["rms"])), k["confirmation"]["all"]["rms"]["median_unit"], places=4)

    def test_what_the_advantage_depends_on(self):       # kept review failures: conditions that were missing from the headline
        d = json.loads((D / "simulation.json").read_text()); X = d["stress"]; h = X["heavy"]; self.assertEqual(d["seeds"], M.SEED)
        self.assertTrue(1 < h["stiction at which the lever loses its advantage, % of range"]["moving"] < 2)
        self.assertLess(h["current 20 mA, friction at rest keeps its last direction"]["all"], .7 * h["current 20 mA"]["all"])      # the rest assumption carries much of the overall gain
        self.assertGreater(h["flange beside a support bearing with stiction up to 0.5% of peak"]["all"], 2 * d["joints"]["heavy"]["flange"]["confirmation"]["all"]["p95"]["median_unit"])
        f = d["joints"]["finger"]; g = lambda k: f[k]["confirmation"]["all"]["p95"]["median_unit"]
        self.assertGreater(g("tendon current, 20 mA, 3x friction"), 3 * g("lever")); self.assertLess(g("tendon current, 20 mA"), 2 * g("lever"))
        a = d["joints"]["arm"]; self.assertLess(a["spring two ordinary, swept, 10% of angle error left"]["confirmation"]["all"]["p95"]["median_unit"], a["current, 20 mA"]["confirmation"]["all"]["p95"]["median_unit"])
        self.assertEqual(M.crossing((1, 2, 4), (1., 3., 5.), 4.), 3); self.assertIsNone(M.crossing((1, 2), (1., 2.), 9.))


if __name__ == "__main__": unittest.main()
