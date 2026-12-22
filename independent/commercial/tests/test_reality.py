# SPDX-License-Identifier: MIT
"""Blind test on real robots: hand calculations, planted mistakes, leaks, and the numbers the report quotes. About 15 s."""
import ctypes, json, re, struct, tempfile, unittest
from pathlib import Path
import numpy as np
from independent.commercial.studies.reality import jumps, model as M, raw, rivals, study as S
C = Path(__file__).resolve().parents[1]; HERE = C / "studies/reality"; DOC = C.parents[1] / "docs/independent-commercial/topics/REALITY.md"
X = np.array([3., .5, 1.5, .1, 1., .15, 2., 0.])                                     # k, zero, f0, f1, drag, inertia, damping, lead


def ramp(v, n=2400, dt=.0025): return v * dt * np.arange(n)


def walk(n=8000, seed=1):
    """A made-up joint: link angle and current of a trotting leg, with the torque our own model gives. Known answer by construction."""
    t = np.arange(n) * .0025; r = np.random.default_rng(seed); q = .3 * np.sin(2 * np.pi * 1.3 * t) + .1 * np.sin(2 * np.pi * 3.1 * t + 1); i = 5 * np.sin(2 * np.pi * 1.3 * t + .7) + 3 * np.sin(2 * np.pi * 2.6 * t) + 2 + 0 * r.random(); return i, q


class Hand(unittest.TestCase):
    def test_steady_turn(self):
        """Steady speed v, current i: k (i - zero) = T + f0 + f1 T + B v, so T = (3*7.5 - 1.5 - 1*0.4)/1.1 = 18.727 N.m. Tolerance 0.5 %."""
        T, w = M.forward(X, np.full(2400, 8.), ramp(.4)); self.assertAlmostEqual(T[-1], 18.727, delta=.09); self.assertAlmostEqual(w[-1], 18.727 / 1300, delta=1e-4)

    def test_turning_back_flips_friction(self):
        """Lowering: T = (22.5 + 1.5 + 0.4)/0.9 = 27.111 N.m."""
        T, _ = M.forward(X, np.full(2400, 8.), ramp(-.4)); self.assertAlmostEqual(T[-1], 27.111, delta=.14)

    def test_planted_missing_friction_is_seen(self):
        x = X.copy(); x[2] = 0; T, _ = M.forward(x, np.full(2400, 8.), ramp(.4)); self.assertGreater(abs(T[-1] - 18.727), 1.)

    def test_ratio_cannot_be_seen(self):
        i, q = walk(2000); a, _ = M.forward(X, i, q, ratio=50.); b, _ = M.forward(X, i, q, ratio=20.); self.assertLess(np.abs(a - b).max(), .05 * np.abs(a).max())

    def test_needed_current(self):
        """i = (T + f0 + f1 T + B v)/k + zero = (20 + 2 + 2 + 3*0.5)/10 + 0.1 = 2.65 A."""
        n = 500; i = M.need([10, .1, 2, .1, 3, .5], np.full(n, .5), np.zeros(n), np.full(n, 20.)); self.assertAlmostEqual(i[-1], 2.65, delta=.005)

    def test_heat(self):
        """Steady rise = (a i2 + b) tau = (0.01*4 + 0.02)*300 = 18 K, and 63.2 % of it after 300 s if the winding is quick (1 s here).
        First written with a 0.05 s winding and 0.1 s steps: simple stepping then swings for ever and gives 24 K. Keep the step well under rwc x cw; the study uses 0.5 s against 15 s."""
        T = M.heat([.01, .02, 300., 20.], np.full(40000, 4.), 20., .1, cw=2.); self.assertAlmostEqual(T[-1], 38., delta=.05); self.assertAlmostEqual(T[2999], 20 + 18 * .632, delta=.1)

    def test_position_law(self):
        """85 x 0.1 rad - 0.6 x 2 rad/s + 1 = 8.3 N.m."""
        d = {k: np.full((30, 1), v) for k, v in dict(q=.2, v=2., kp=85., kd=.6, qc=.3, vc=0., tc=1.).items()}; self.assertAlmostEqual(M.asked(d, 0)[-1], 8.3)

    @unittest.skipUnless((raw.RAW / "ur/physical_parameters.yaml").exists(), "raw files not here")
    def test_arm_weight(self):
        """UR5 stretched level, 2 kg at the flange. Shoulder: g x sum(mass x level distance), from the maker's table by hand."""
        r = M.arm(raw.RAW / "ur", 2., 0.); T = r.inverse(np.zeros(6), np.zeros(6), np.zeros(6)); reach = .425 + .39225
        by_hand = 9.81 * (8.393 * .2125 + 2.33 * (.425 + .24225 - .0) - 0 + (1.219 + 1.219 + .1879 + 2.) * reach); self.assertAlmostEqual(abs(T[1]) / by_hand, 1, delta=.02)


class Unpack(unittest.TestCase):
    def frame(self, a, shuffle=1):
        lz = ctypes.CDLL("liblz4.so.1"); b = a.tobytes(); n = len(b); s = a.dtype.itemsize; raw_ = np.frombuffer(b, np.uint8).reshape(-1, s).T.tobytes() if shuffle else b; out = b""
        for k in range(s): p = raw_[k * n // s:(k + 1) * n // s]; d = ctypes.create_string_buffer(2 * len(p) + 64); c = lz.LZ4_compress_default(p, d, len(p), len(d)); c, p = (c, d.raw[:c]) if c < len(p) else (len(p), p); out += struct.pack("<i", c) + p
        return struct.pack("<BBBBiii", 2, 1, 32 | shuffle, s, n, n, 20 + len(out)) + struct.pack("<i", 20) + out

    def test_known_numbers(self):
        a = np.sin(np.arange(4096) / 50)
        for s in (0, 1): np.testing.assert_array_equal(np.frombuffer(raw.blosc(self.frame(a, s)), float), a)

    def test_damage_is_refused(self):
        b = bytearray(self.frame(np.arange(4096.))); b[24:60] = bytes(36)
        with self.assertRaises(ValueError): raw.blosc(bytes(b))


class Blind(unittest.TestCase):
    def test_finds_the_known_joint(self):
        i, q = walk(); T, _ = M.forward(X, i, q); T = T + np.random.default_rng(0).normal(0, .3, len(T)); x = M.fit_joint(i[:4000], q[:4000], T[:4000]); self.assertAlmostEqual(x[0] / 3, 1, delta=.03); self.assertAlmostEqual(x[5] / .15, 1, delta=.05); self.assertAlmostEqual(x[2] + 10 * x[3], 2.5, delta=.3)
        law = np.abs(M.forward(x, i, q)[0] - T)[4000:].mean(); none = np.abs(M.forward(M.fit_joint(i[:4000], q[:4000], T[:4000], "none"), i, q)[0] - T)[4000:].mean(); self.assertLess(law, .3); self.assertGreater(none, 2 * law)

    def test_hidden_rows_cannot_be_used(self):
        n = 400; d = {k: np.random.default_rng(3).normal(size=(n, 12)) for k in raw.KEYS} | {"t": np.arange(n) * .0025}; h = S.hide(d, 200)
        for k in ("T", "G", "V"): self.assertTrue(np.isnan(h[k][200:]).all() and np.isfinite(h[k][:200]).all() and np.isfinite(d[k]).all())
        with self.assertRaises(ValueError): M.fit_joint(h["i"][:, 0], h["q"][:, 0], h["T"][:, 0])
        with self.assertRaises(ValueError): S.freeze("never", {"a": h["T"]}, {})

    def test_changed_prediction_is_refused(self):
        with tempfile.TemporaryDirectory() as t:
            old = S.FROZEN, S.OUT; S.FROZEN = S.OUT = Path(t)
            try:
                S.freeze("x", {"a": np.arange(5.)}, {}); S.opened("x"); S.freeze("x", {"a": np.arange(5.)}, {})
                with self.assertRaises(SystemExit): S.freeze("x", {"a": np.arange(5.) + 1e-3}, {})
                np.savez(Path(t) / "pred-x.npz", a=np.arange(5.) + 1e-3)
                with self.assertRaises(SystemExit): S.opened("x")
            finally: S.FROZEN, S.OUT = old


class Jump(unittest.TestCase):
    """The real case: on 2024-11-18 one hip's torque reading moved 10 N.m against its motor current at 81 s and stayed there."""
    def test_planted_jump(self):
        t = np.arange(48000) * .0025; g = np.random.default_rng(1).normal(0, 3, len(t)) + 2 * np.sin(2 * np.pi * 1.3 * t); self.assertEqual(jumps.find(g), [])
        (at, size), = jumps.find(g + 10. * (t > 81)); self.assertAlmostEqual(at, 81, delta=1); self.assertAlmostEqual(size, 10, delta=.5)

    def test_real_case_is_kept(self):
        e, = [x for x in json.loads((HERE / "jumps.json").read_text())["events"] if x["joint"] == "LF_HFE"]; self.assertAlmostEqual(e["jump_nm"], 10.4, delta=.2); self.assertLess(abs(e["drive_error_jump_nm"]), 1.)


class Rivals(unittest.TestCase):
    """After the review. A straight line is a weak rival: most of its loss came from having no memory."""
    def test_memory_alone_explains_a_joint_without_friction(self):
        """No friction: torque is a linear mix of recent current and speed, so a lagged regression must nearly match it, and a straight line must not."""
        i, q = walk(); i = i + np.random.default_rng(2).normal(0, .5, len(i)); v = np.gradient(q, .0025); x = X.copy(); x[2:4] = 0; T, _ = M.forward(x, i, q); a = np.arange(100, 4000); m = rivals.lagged(i, v, 21, 1, 0); h = T.copy(); h[4000:] = np.nan
        e = np.abs(rivals.fit_lagged(m, h, a, 1e-4)(m) - T)[4000:].mean(); k = M.line(i[:4000], T[:4000]); s = np.abs(k[0] * i + k[1] - T)[4000:].mean(); self.assertLess(e, .15 * s)

    def test_hidden_rows_are_refused(self):
        T = np.arange(500.); T[400:] = np.nan
        with self.assertRaises(ValueError): rivals.fit_lagged(np.ones((500, 2)), T, np.arange(100, 450), 1e-4)

    def test_only_the_past_is_used(self):
        i = np.arange(50.); np.testing.assert_array_equal(rivals.lagged(i, 0 * i, 3, 2, 0)[20, :3], [20, 18, 16])

    def test_form_was_chosen_on_building_walks_only(self):
        r = json.loads((HERE / "rivals.json").read_text()); f = r["forms_on_building_walks"]; self.assertEqual(min(f, key=f.get), r["chosen_form"]); self.assertEqual(set(r["walks"]), set(S.CONFIRM))

    def test_stored_model_and_line_errors_agree_with_the_blind_scores(self):
        a, b = json.loads((HERE / "rivals.json").read_text())["walks"], json.loads((HERE / "results.json").read_text())["walks"]
        for m in S.CONFIRM:
            for J, x in a[m].items():
                o = b[f"own-{m}"]["joints"][J]; self.assertAlmostEqual(x["model"], o["law"]["mae"], places=3); self.assertAlmostEqual(x["line"], o["line"]["mae"], places=3); self.assertAlmostEqual(x["drive_law_walking"], o["drive"]["mae"], places=3)

    def test_report_says_what_the_rivals_show(self):
        r = json.loads((HERE / "rivals.json").read_text()); c = rivals.counts(r); t = DOC.read_text(); h = r["heat"]; self.assertEqual((c["of"], c["halves_regression"], c["drive_law_better"]), (36, 0, 36))
        for line in rivals.table(r): self.assertIn(line, t)
        for s in (f"{c['beats_regression']} of 36", f"{c['beats_regression_other_day']} of 36", f"wins on {c['beats_plain']} of 36", f"{h['recorded_s']} s", f"{h['longest_gap_s'] / 60:.0f} minutes"): self.assertIn(s, t)
        self.assertNotIn("Measurement's own repeatability", t); self.assertEqual(r["arm"]["at_limit"], [5])


class Stored(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.r = json.loads((HERE / "results.json").read_text())

    def test_every_confirmation_walk_was_frozen_first(self):
        for m in S.CONFIRM:
            for kind in ("own", "moved"):
                f = json.loads((HERE / f"frozen/{kind}-{m}.json").read_text()); self.assertLess(f["frozen_utc"], self.r["scored_utc"]); self.assertEqual(self.r["walks"][f"{kind}-{m}"]["frozen_utc"], f["frozen_utc"])

    def test_models_are_the_frozen_ones(self):
        import hashlib
        for p in M.CODE + [HERE / "model.py"]:
            for f in (HERE / "frozen").glob("*.json"): self.assertEqual(json.loads(f.read_text())["model_sha256"][p.name], hashlib.sha256(p.read_bytes()).hexdigest(), f"{p.name} changed since {f.stem}: the scores no longer describe it")

    def test_report_numbers(self):
        """The tables in the report are printed by report.py from results.json."""
        from independent.commercial.studies.reality import report
        text = DOC.read_text()
        for line in report.lines(self.r): self.assertIn(line, text, "the report's table is stale: run report.py")


if __name__ == "__main__": unittest.main()
