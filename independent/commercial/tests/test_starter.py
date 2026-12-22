"""The first weekend guide, docs/independent-commercial/topics/STARTER.md, followed by a program. SPDX-License-Identifier: MIT. OUR SIMULATION.

Runs every exercise command that the page prints, exactly as printed apart from the output folder. Each stated effect is a claim with a size.
A claim has to hold for the run, and has to FAIL when the two cases are swapped (the opposite claim) and when the change did nothing.
It does not check that the simulation is like a real joint. Exercises 8 to 10 are followed in test_starter_robot.py, so that each file stays short."""
import copy, functools, json, math, re, shlex, subprocess as sp, sys, tempfile, unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
TOP = Path(__file__).resolve().parents[1]; ROOT = TOP.parents[1]; sys.path.insert(0, str(ROOT))
PAGE = ROOT / "docs/independent-commercial/topics/STARTER.md"; TRY = "independent/commercial/studies/starter/try"; HOME = TOP / "studies/starter"
READY = (TOP / "build/moteus/libmoteus.so").exists()
try: import matplotlib; READY_WHY = "run studies/fresh/setup.sh first"
except ImportError: READY, READY_WHY = False, "needs python-matplotlib"


def printed():
    """The exercise commands on the page, in order."""
    return [l for block in re.findall(r"^```sh\n(.*?)^```", PAGE.read_text(), re.S | re.M) for l in block.splitlines() if l.startswith(TRY + " ")]


@functools.cache
def folder(): t = tempfile.TemporaryDirectory(prefix="starter-"); return t


JOINT = ("friction", "spring", "play", "late", "supply", "press", "slip"); ROBOT = ("stand", "finger", "c1")


@functools.cache
def followed(part):
    """-> {command: (exit code, text, numbers, picture)}. Two at a time, each in its own folder."""
    top = Path(folder().name)  # made once, before the threads start
    def one(k_c):
        k, c = k_c; out = top / f"{part[0]}-{k}"; r = sp.run([*shlex.split(c), "--out", str(out)], cwd=ROOT, capture_output=True, text=True, timeout=250); js = list(out.glob("*.json")); png = list(out.glob("*.png")); return c, (r.returncode, r.stdout + r.stderr, json.loads(js[0].read_text()) if js else None, png[0].read_bytes() if png else b"")
    with ThreadPoolExecutor(2) as p: return dict(p.map(one, enumerate(c for c in printed() if c.split()[1] in part)))


def near(a, b, share): return abs(a - b) <= share * abs(b)


# ---- what the page says will happen. b: as built, c: changed
def friction(b, c): return near(b["lost_up_nm"], .50, .03) and near(c["lost_up_nm"], 1.51, .03) and near(c["lost_up_nm"] / b["lost_up_nm"], 3, .05) and b["motor_down_nm"] > 0 > c["motor_down_nm"] and near(b["shin_up_nm"], c["shin_up_nm"], .03)
def spring(b, c): return near(b["moved_mrad"], 6.3, .03) and near(c["moved_mrad"], 25.1, .03) and 3.5 < c["moved_mrad"] / b["moved_mrad"] < 4.5
def play(b, c): return near(b["joint_mrad"], 14.6, .03) and near(c["joint_mrad"], 25.9, .03) and near(b["motor_mrad"], c["motor_mrad"], .05) and near(c["unseen_mrad"] - b["unseen_mrad"], 2 * 5.76, .05)
def late(b, c): return b["last_mrad"] < 5 and near(c["last_mrad"], 770, .15) and c["last_mrad"] > c["first_mrad"]
def supply(b, c): return b["highest_v"] < 24.5 and near(c["highest_v"], 47, .03) and near(c["kept_j"], .38, .06)
def store(b, c): return near(b["highest_v"], 47, .03) and near(c["highest_v"], 28, .03)
def press(b, c): return near(b["ratio"], .31, .07) and near(c["ratio"], .50, .05) and near(b["knee1_n"], 9.3, .03) and near(b["leg3_n"], 2.9, .05) and near(c["leg3_n"], 5.3, .05)
def slip(b, c): return b["noticed"] and near(b["after_ms"], 18, .25) and not c["noticed"] and near(c["left_off_mrad"], 19, .08) and b["drive_fault"] == c["drive_fault"] == 0
def middle(b, c): return near(c["after_ms"], 158, .15) and near(c["off_mrad"], 89, .1) and c["off_mrad"] > 6 * b["off_mrad"] and c["jump_mrad"] < b["jump_mrad"] < b["guard_mrad"] and c["push_share"] < .25 and c["drive_fault"] == 0
def brake(b, c): return b["fell"] == b["robots"] == 4 and c["fell"] == 0 and all(near(x, 1.4, .06) for x in b["after_s"])
def limp(b, c): return b["fell"] == c["fell"] == 4 and all(near(x, .4, .06) for x in c["after_s"]) and max(c["after_s"]) < .5 * min(b["after_s"])
def finger(b, c): return (b["gram_passed"], b["hold_passed"], c["gram_passed"], c["hold_passed"]) == (9, 15, 0, 10) and c["force_wobble_gf"] > 5 * b["force_wobble_gf"] and near(c["force_wobble_gf"], .5, .15)
def c1(b, c): return b["verdict"] == "FINE AS IS" and c["verdict"] == "CHANGE RESISTORS" and b["read_high_ma"] < b["fine_below_ma"] and c["read_low_ma"] > c["change_above_ma"]
def between(b, c): return b["verdict"] == "FINE AS IS" and c["verdict"] == "UNCLEAR" and c["fine_below_ma"] < c["read_low_ma"] and c["read_high_ma"] < c["change_above_ma"]


# words after "try" on the page -> (claim, which two of the runs)
CLAIMS = {"friction --times 3": friction, "spring --share 0.2": spring, "play --times 3": play, "late --late-ms 20": late, "supply --kind refuses": supply, "supply --kind refuses --capacitor-uf 4700": store,
          "press --times 0": press, "slip --slip-rad 0.1": slip, "slip --slip-rad 0.2": middle, "stand --then brake": brake, "stand --then limp": limp, "finger --ma 21": finger, "c1 --slow 15": c1, "c1 --slow 7": between}
# simulated number, number worked out by hand, how far apart they may be
HAND = {"friction": [("lost_up_nm", "hand_up_nm", .03), ("lost_down_nm", "hand_down_nm", .03)], "spring": [("moved_mrad", "hand_mrad", .02)], "play": [("unseen_mrad", "hand_mrad", .02)], "press": [("knee1_n", "knee1_hand_n", .06), ("leg3_n", "leg3_hand_n", .08)],
        "slip": [("push_share", "hand_share", .05)], "supply": [("highest_v", "hand_v", .05)], "stand": [("floor_n", "weight_n", .01)], "c1": [("read_low_ma", "hand_low_ma", .06), ("read_high_ma", "hand_high_ma", .06)]}


class Steps:
    """Following the page. PART: which exercises."""
    def runs(self, words): return list(followed(self.PART)[f"{TRY} {words}"][2]["runs"].values())
    def claims(self): return {w: f for w, f in CLAIMS.items() if w.split()[0] in self.PART}

    def test_every_command_on_the_page_runs(self):
        self.assertEqual(len(followed(self.PART)), len(self.PART) + len(self.claims()))
        for c, (code, text, numbers, png) in followed(self.PART).items():
            with self.subTest(c): self.assertEqual(code, 0, text[-800:]); self.assertGreater(len(png), 10000); self.assertTrue(png.startswith(b"\x89PNG")); self.assertIn("chart: ", text); self.assertLess(int(re.search(r"took (\d+) s", text)[1]), 110)

    def test_effects_are_true_and_their_opposites_false(self):
        for words, claim in self.claims().items():
            b, c = self.runs(words)[-2:]
            with self.subTest(words): self.assertTrue(claim(b, c), (b, c)); self.assertFalse(claim(c, b), "the opposite claim passes too"); self.assertFalse(claim(b, copy.deepcopy(b)), "a change that does nothing passes too"); self.assertFalse(claim(c, copy.deepcopy(c)))

    def test_by_hand(self):
        for words in self.claims():
            for a, h, tol in HAND.get(words.split()[0], []):
                for d in self.runs(words):
                    with self.subTest(words, number=a): self.assertTrue(near(d[a], d[h], tol), (d[a], d[h])); self.assertFalse(near(d[a] * 1.15, d[h], tol), "15 % off would pass too")


@unittest.skipUnless(READY, READY_WHY)
class Followed(Steps, unittest.TestCase):
    PART = JOINT

    def test_slip_by_hand(self):
        """0.45 / 9 = 50 mrad of the 60 allowed, 0.1 / 9 = 11."""
        b, c = self.runs("slip --slip-rad 0.1"); self.assertAlmostEqual(b["jump_mrad"], 50); self.assertAlmostEqual(c["jump_mrad"], 11.11, 2); self.assertLess(b["jump_mrad"], b["guard_mrad"])
        for x, share in ((.1, .765), (.2, .170), (.45, -1.)): self.assertAlmostEqual(math.cos(7 * x), share, 3)

    def test_a_stop_order_is_not_a_stop(self):
        """Found by the review: the page said the leg stops, and the chart showed the knee swinging on and falling."""
        b, c = self.runs("slip --slip-rad 0.1"); self.assertTrue(near(b["swung_on_mrad"], 141, .1)); self.assertLess(b["came_to_mrad"], 100); self.assertIsNone(c["swung_on_mrad"])

    def test_the_same_spring_in_the_drive_is_calm(self):
        d = followed(JOINT)[f"{TRY} late --late-ms 20"][2]["inside_the_drive"]; self.assertLess(d["last_mrad"], 1); self.assertGreater(d["first_mrad"], 50)

    def test_every_exercise_has_a_plain_command_and_a_change(self):
        from independent.commercial.studies.starter import play as starter
        words = [c[len(TRY) + 1:] for c in printed()]; self.assertEqual(tuple(starter.LIST), JOINT + ROBOT); self.assertTrue(8 <= len(starter.LIST) <= 10)
        self.assertEqual([w for w in words if " " not in w], list(starter.LIST)); self.assertEqual({w for w in words if " --" in w}, set(CLAIMS)); self.assertEqual({w.split()[0] for w in CLAIMS}, set(starter.LIST))

    def test_nonsense_is_refused_in_words(self):
        for c, say in (("friction --times 9", "between 0 and 5"), ("late --late-ms 5", "even"), ("stand --then crouch", "invalid choice"), ("frction", "invalid choice")):
            r = sp.run([TRY, *c.split()], cwd=ROOT, capture_output=True, text=True); self.assertEqual(r.returncode, 2, c); self.assertIn(say, r.stderr); self.assertNotIn("Traceback", r.stderr)


@unittest.skipUnless(READY, READY_WHY)
class Late(unittest.TestCase):
    """The delay at which a knee starts to shake, by hand: k 30 N.m/rad, d 0.4 N.m.s/rad on 0.0999 kg.m2 crosses at 17.6 rad/s with 13.1 ms to spare,
    less 3 ms that this program always has: one 2 ms cycle to answer and, on average, half of one that a command stays in force."""
    def test_hand_sum(self):
        from independent.commercial.studies.starter import play as S
        p = S.parts(); j = p["shin_j"] + p["rotor_j"]; self.assertAlmostEqual(j, .0999, 3); self.assertAlmostEqual(1e3 * S.patience(30., .4, j), 13.1, 1); self.assertAlmostEqual(math.degrees(17.56 * S.patience(30., .4, j)), 13.2, 0)

    def test_swings_grow_only_past_the_limit(self):
        from independent.commercial.studies.starter import play as S
        one = S.late().smooth; a, b = one(8)[0], one(14)[0]; self.assertLess(a["last_mrad"], .8 * a["first_mrad"]); self.assertGreater(b["last_mrad"], 1.2 * b["first_mrad"])

    def test_friction_hides_it_up_to_16_ms(self):
        from independent.commercial.studies.starter import play as S
        for x in (8, 12, 16): self.assertLess(S.late()(x)[0]["last_mrad"], 5, x)


class Page(unittest.TestCase):
    def setUp(self): self.text = " ".join(PAGE.read_text().split()); self.d = json.loads((HOME / "results.json").read_text())["exercises"]

    def test_numbers_on_the_page_are_the_stored_ones(self):
        g = lambda k: list(self.d[k]["runs"].values()); f, s, p, l, u, r, x, z, n, c = map(g, "friction spring play late supply press slip stand finger c1".split()); m = list(self.d["supply, bigger capacitor"]["runs"].values())[-1]; w = list(self.d["stand, all limp"]["runs"].values())[-1]; y = list(self.d["slip, the middle size"]["runs"].values())[-1]
        for say in (f"motor makes {f[0]['motor_up_nm']:.2f} N·m on the way up, and the shin gets {f[0]['shin_up_nm']:.2f}", f"the shin still gets {f[0]['shin_down_nm']:.2f}, but the motor makes only {f[0]['motor_down_nm']:.2f}", f"from {f[0]['lost_up_nm']:.2f} to {f[1]['lost_up_nm']:.2f} N·m",
                    f"8 N: {s[0]['moved_mrad']:.1f} mrad, and {s[0]['hand_mrad']:.1f} by hand", f"the shin moves {s[1]['moved_mrad']:.1f} mrad", f"at {s[0]['drive_k']:.0f} N·m per radian", f"at {s[0]['gear_k']:.0f}, and", f"shin moves {p[0]['joint_mrad']:.1f} mrad from side to side. The motor's sensor sees {p[0]['motor_mrad']:.1f}", f"now moves {p[1]['joint_mrad']:.1f} mrad, and the motor's sensor still sees only {p[1]['motor_mrad']:.1f}",
                    f"about {round(l[1]['last_mrad'], -1):.0f} mrad from side to side. That is {math.degrees(l[1]['last_mrad'] / 1e3):.0f} degrees", f"when the angle is {l[1]['hand_limit_ms']:.0f} ms older", f"from 24 to {u[1]['highest_v']:.0f} V", f"gives up {u[1]['moving_j'] + u[1]['falling_j']:.2f} J", f"and {u[1]['kept_j']:.2f} J goes back", f"the peak is {m['highest_v']:.0f} V",
                    f"a pad with {r[0]['knee1_n']:.1f} N", f"gives {r[0]['leg3_n']:.1f} N as part", f"{r[1]['knee1_n']:.1f} N alone and {r[1]['leg3_n']:.1f} N in the leg", f"from {100 * r[0]['ratio']:.0f}% of the force to half", f"stop order {x[0]['after_ms']:.0f} ms later", f"by another {x[0]['swung_on_mrad']:.0f} mrad", f"only after {y['after_ms']:.0f} ms. By then the knee is {y['off_mrad']:.0f} mrad off", *(f"{100 * a['hand_share']:.0f}% | {100 * a['push_share']:.0f}%" for a in (x[1], y, x[0])), f"stays {x[1]['left_off_mrad']:.0f} mrad away", f"by {x[0]['jump_mrad']:.0f}, {x[1]['jump_mrad']:.0f} and {y['jump_mrad']:.0f} mrad",
                    f"about {sum(z[0]['after_s']) / 4:.1f} s after", f"in about {sum(w['after_s']) / 4:.1f} s, faster", f"{n[0]['gram_passed']} of {n[0]['fingers']} simulated fingers pass", f"the same number, {self.d['finger, perfect current source']['gram_passed']} of 15", f"by {n[1]['hand_uncorrected_gf']:.0f} grams-force", f"to about {n[1]['force_wobble_gf']:.1f}", f"Below {c[0]['fine_below_ma']:.1f} mA", f"Above {c[0]['change_above_ma']:.1f} mA"):
            with self.subTest(say): self.assertIn(say, self.text)
        self.assertEqual((n[1]["gram_passed"], n[1]["hold_passed"]), (0, 10)); self.assertIn("Ten of 15 still hold 1 N", self.text); self.assertIn("while standing", self.text.split("## Set up")[0])

    def test_stored_charts_are_the_ones_shown(self): self.assertEqual(set(re.findall(r"charts/([\w-]+\.png)", self.text)), {p.name for p in (HOME / "charts").glob("*.png")})
    def test_ends_with_its_limits(self): self.assertIn("## What this does not show", PAGE.read_text()); self.assertIn("What a simulation cannot teach you", self.text)


def tearDownModule(): folder().cleanup() if folder.cache_info().currsize else None


if __name__ == "__main__": unittest.main()
