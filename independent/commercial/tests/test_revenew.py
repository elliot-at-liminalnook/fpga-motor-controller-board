"""Checks for the reading of newer Revision E commits. SPDX-License-Identifier: MIT

They show that our recount and our leg model agree with the project's committed rows and with hand sums.
They do not show that either simulation matches a real joint. Our documents may be corrected later,
so the quoted sentences are not required to stay in them."""
import csv, json, math, re, sys, unittest
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE.parents[1]))
from independent.commercial.studies.revenew import five, notes, pin, plant, review

HERE = BASE / "studies/revenew"
DOC = BASE.parents[1] / "docs/independent-commercial/topics/REVENEW.md"
saved = lambda n: json.loads((HERE / f"{n}.json").read_text())["result"]
flat = lambda s: " ".join(s.split())


def one(**kw):
    p = dict(body=8., foot=.35, reflected=1., floor=6e4, damper=0., drag=0., entry=0., speed=1., push=100.,
             nominal=100., rate=50., damping=.75, offset=0.)
    p.update(kw)
    return {k: np.array([float(v)]) for k, v in p.items()}


class Pin(unittest.TestCase):
    def test_sixty_two_commits_each_read_once(self):
        rows = list(csv.DictReader((HERE / "commits.csv").read_text().splitlines()))
        self.assertEqual([r["commit"] for r in rows], [c[0] for c in pin.commits()])
        self.assertEqual(len(rows), 62)
        self.assertTrue({r["effect_on_us"] for r in rows} <= {"answers", "changes", "contradicts", "supports", "neutral"})

    def test_every_file_cited_for_a_claim_exists_at_the_pin(self):
        for r in csv.DictReader((HERE / "claims.csv").read_text().splitlines()):
            self.assertTrue(pin.raw(r["their_file"]))
        with self.assertRaises(Exception): pin.raw("docs/rev-e/NO-SUCH-FILE.md")


class Recount(unittest.TestCase):
    def test_fingers(self):
        r = five.fingers()
        self.assertEqual((r["recovered"], r["of"], r["lost"]), (34, 60, 25))
        self.assertAlmostEqual(r["mean"], .9126, 4)           # the project prints 91.26 %
        self.assertAlmostEqual(r["hand_mean"], r["mean"], 9)
        self.assertAlmostEqual(r["interval"][0], .8988, delta=.003)
        self.assertAlmostEqual(r["interval"][1], .9261, delta=.003)
        self.assertEqual((r["split_right"], r["split_of"]), (58, 59))

    def test_fast_loop(self):
        r = five.fastloop()
        for m, v in r["modes"].items():
            with self.subTest(m): self.assertEqual((v["passes"], v["trials"]), (v["project"], 1008))
        paper = {p["cost"]: float(p["worst"]) for p in r["project_margin"]}
        for k, v in r["hand_margin_clocks"].items(): self.assertAlmostEqual(v, paper[k], delta=1)
        self.assertGreater(r["g474"]["control_only"]["table"], r["g474"]["clock_limit"])

    def test_stop_delay(self):
        r = five.stop()
        self.assertTrue(r["monotone"]); self.assertEqual(r["cases"], 160)
        self.assertEqual((r["reset_typical"]["reversed"], r["reset_typical"]["high"]), ([0, 0], [0, 0]))
        self.assertEqual((r["reset_worst"]["reversed"], r["reset_worst"]["high"]), ([1, 5], [0, 2]))
        self.assertLess(r["hand_bound_used"], 1)               # nothing climbs faster than twice the supply allows
        self.assertAlmostEqual(r["healthy_seconds"], 1320 * .0429, delta=.1)
        self.assertGreater(r["upper_false_stops_per_500h"], 1e4)  # three in 57 s is not an hours claim


class Leg(unittest.TestCase):
    def test_hand_peak_on_a_plain_spring(self):
        """No motor force, no damping: the peak is speed times the root of stiffness times tied mass."""
        for J in (.05, .5, 2.):
            p = one(reflected=J, push=0.)
            got = plant.land(p, dt=2e-6, T=.012)["peak"][0]
            hand = plant.hand_peak(8., .35, J, 6e4, 1.)
            with self.subTest(J): self.assertAlmostEqual(got / hand, 1, delta=.12)

    def test_free_fall_and_locked_leg(self):
        o = plant.land(one(entry=1., speed=0.), dt=1e-5, T=.1)
        self.assertEqual(o["peak"][0], 0)
        hard = plant.land(one(push=0.), dt=1e-5, T=.05, cut=0., brake=(1e5, 0., 1e-6))
        self.assertTrue(hard["locked"][0]); self.assertLess(hard["stroke"][0], .002)

    def test_agrees_with_the_projects_240_landings(self):
        r = pin.table("land_confirmation-runs.csv.gz")
        o = plant.land(five.setup(r), dt=2e-5)
        ground = np.array([float(x["ground"]) for x in r])
        self.assertLess(np.median(abs(o["peak"] / ground - 1)), .01)
        self.assertLess(abs(o["peak"] / ground - 1).max(), .08)
        self.assertGreaterEqual(int((o["settled"] == np.array([x["good"] == "1" for x in r])).sum()), 236)
        heavy = plant.land(five.setup(r, rotor=1.5), dt=2e-5)  # planted error: the wrong rotor must be noticed
        self.assertGreater(np.median(abs(heavy["peak"] / ground - 1)), .02)

    def test_saved_sweep_brackets_fourteen_to_one(self):
        m = saved("landing")["M83"]
        for g in ("6", "8", "12", "16"):
            self.assertAlmostEqual(m[g]["ours"]["worst_N"] / m[g]["project_worst"][0], 1, delta=.01)
            self.assertEqual(m[g]["ours"]["settled"], m[g]["project"][0])
        self.assertEqual(saved("landing")["M83_no_motor_same_peak"]["14"]["same"], 20)
        self.assertTrue(m["12"]["ours"]["worst_N"] < m["14"]["ours"]["worst_N"] < m["16"]["ours"]["worst_N"])


class Brake(unittest.TestCase):
    def test_hand_sum_says_the_small_brake_runs_out_of_travel(self):
        r = five.hand_brake(4., 8, (320e-6 + 25.609e-6) * (8 / .14) ** 2, .0175)
        self.assertGreater(r["total_mm"], 65)
        self.assertEqual(five.hand_brake(1., 8, 1., .0175)["total_mm"], math.inf)   # too weak to hold still
        high = five.hand_brake(4., 14, (320e-6 + 25.609e-6) * (14 / .14) ** 2, .0175, v=.9)
        self.assertLess(high["total_mm"], 65)

    def test_agrees_with_the_projects_clear_cases(self):
        r = saved("brakes")
        self.assertEqual((r["trials"], r["static_enough"], r["captured"]), (112, 73, 20))
        self.assertEqual(r["sharp_agree"], r["sharp_cells"])
        self.assertTrue({4, 0} <= {c["project_of_4"] for c in r["table"]})
        self.assertEqual(r["no_support"], dict(cases=216, stayed_in_travel=0))
        self.assertEqual((r["M83_of_9"]["80 at 8:1"], r["M83_of_9"]["80 at 14:1"]), (0, 9))


class Review(unittest.TestCase):
    """Each number here corrects something our first version left out."""
    @classmethod
    def setUpClass(cls): cls.r = json.loads((HERE / "review.json").read_text())

    def test_newest_healthy_set_is_counted(self):
        h = review.healthy(); self.assertEqual((h["newest"], h["pooled"], h["pairs"]), ([8, 704], [8, 2024], [2, 64])); self.assertEqual(h["newest_start_up"], 8)
        self.assertEqual(h["pooled"][1], 704 + five.stop()["healthy_runs"])        # our old total missed exactly that set
        self.assertEqual((h["alarm"]["repeat_0"], h["alarm"]["repeat_all"]), ([9, 528], [266, 528])); self.assertEqual(h["all_unwanted"], 75)   # REPEATS.md prints 75
        self.assertIn("75 unwanted or premature stops", flat(pin.text("docs/rev-e/REPEATS.md")))

    def test_notice_and_scale(self):
        n = review.notice(); self.assertEqual((n["cases"], n["over_1ms"]), (160, 6)); self.assertAlmostEqual(n["longest_ms"], 18.18, 2); self.assertAlmostEqual(n["median_us"], 63.3, 1)
        self.assertEqual([v["hidden"] for v in review.scale().values()], [658, 0, 77, 0])

    def test_ratio_by_hand(self):
        """Peak goes with the root of the tied mass. Hand: foot .35 kg plus body and rotor (0.00032 kg.m2 x (ratio/.14)^2) in series."""
        tied = lambda n: .35 + (J := 320e-6 * (n / .14) ** 2) * 8 / (J + 8); x = self.r["ratios"]
        for n in (8, 10, 12): self.assertAlmostEqual(x[f"14:1 against {n}:1"]["worst"] / math.sqrt(tied(14) / tied(n)), 1, delta=.08)
        self.assertLess(x["14:1 against 10:1"]["worst"], 1.3); self.assertGreater(x["14:1 against 8:1"]["worst"], 1.45)

    def test_brake_cliff_is_real(self):
        self.assertEqual(review.catch(), 9); self.assertLessEqual(review.catch(speed=1.4), 2); self.assertEqual(review.catch(torque=.6), 0); self.assertAlmostEqual(self.r["fastest_all_caught_m_s"]["4 N·m at 14:1"], 1.28, delta=.02)

    def test_small_delay_does_not_matter_at_our_ratios(self):
        d = self.r["delay"]
        for g in ("12:1", "14:1"): self.assertEqual(d[g]["2 ms"], 20); self.assertLess(d[g]["5 ms"], 5)
        lost = {k: v["0.1 ms"] - v["1 ms"] for k, v in self.r["delay_by_motor"].items() if v["0.1 ms"] != v["1 ms"]}; self.assertEqual(sum(lost.values()), 159 - 128); self.assertNotIn("M83 12:1", lost)

    def test_report_carries_the_corrections(self):
        t = flat(DOC.read_text())
        for s in ("8 of 2,024", "2 of 64", "0, 77 and 658 of 912", "1.28 m/s", "89.88", "18.2 ms", "63 µs", "17 of 288"): self.assertIn(s, t)
        for s in ("stopped 0 of 1,320", "90.0 to 92.6"): self.assertNotIn(s, t)
        for h, _, _ in self.r["later_commits"]: self.assertIn(h, t)


class Report(unittest.TestCase):
    """Numbers copied from the project's notes must be in those notes, and ours in our saved results."""
    THEIRS = {"SCALE.md": ["| 0 | 1.83 ms | 9.80 ms | 166 |", "768 of the 912"], "COMMAND-BOUND.md": ["113.52%"],
              "DELIVERY.md": ["A fast processor alone still has no demonstrated timing margin", "32 clocks"],
              "ARREST.md": ["missed all 280 cases", "69.62 V"], "DELIVERED.md": ["from 47% to 17%"], "CHOP.md": ["0.711 A"], "BRUSH.md": ["0.915 A"]}

    def test_their_words(self):
        for f, words in self.THEIRS.items():
            for w in words:
                with self.subTest(f): self.assertIn(w, flat(pin.text("docs/rev-e/" + f)).replace("**", ""))

    def test_our_numbers(self):
        t = flat(DOC.read_text()); m = saved("landing")["M83"]
        for g in ("8", "10", "12", "14", "16"):
            o = m[g]["ours"]
            self.assertIn(f"| {g}:1 | {o['worst_N']:.0f} N | {o['both']} of 20 |", t)
        self.assertIn(f"{m['14']['heavier_rotor']['worst_N']:.0f} N", t)
        h = saved("brakes")["hand"]
        for k in ("start_mm", "wait_mm", "slide_mm"): self.assertIn(f"{h[k]:.1f} mm", t)
        d = saved("landing")["slower_drive"]
        self.assertIn(f"{d['0.1 ms']} of 240", t); self.assertIn(f"{d['1 ms']}", t); self.assertIn(f"{d['5 ms']}", t)
        self.assertIn(pin.NEW, t); self.assertTrue(DOC.read_text().rstrip().split("\n## ")[-1].startswith("What this does not show"))

    def test_suggestions(self):
        part = DOC.read_text().split("## Suggestions for the Revision E team")[1].split("\n## ")[0]
        items = re.findall(r"^\d+\. .*$", part, re.M)
        self.assertTrue(1 <= len(items) <= 10)
        for i in items:
            files = re.findall(r"`(docs/rev-e/[A-Z0-9-]+\.md)`", i)
            self.assertTrue(files, i)
            for f in files: self.assertTrue(pin.raw(f))


if __name__ == "__main__":
    unittest.main()
