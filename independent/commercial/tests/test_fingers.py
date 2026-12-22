# SPDX-License-Identifier: MIT
"""Finger servo study: the simulator against hand calculations, the vendor's own friction code, and planted faults."""
import json, math, sys, types, unittest
import numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "studies/fingers"))
import model as M, static as S


def plain(**k):
    a = dict(kt=1, R=1, V=1e6, J=0.5 * M.LEVER ** 2, fb=0, fs=0, lm=0, le=0, lms=0, les=0, lmq=0, leq=0, vs=1, al=1, visc=0, steps=0, qpos=0,
             lever=M.LEVER, backlash=0, current_mode=1, umax=50, cog=0, cogn=0, off=0, noise=0, Ts=1e-3, delay=0); a.update(k); return M.Act(**a)

IDEAL = dict(fscale=1, gain=1, sensor=1, soff=0, sgain=1, snoise=0, stau=1e-4, ksn=2e4)
WORLD = dict(ks=2e4, mf=.015, gap=.5e-3, d1=1 / 2500, p=1.0, creep=0, tcreep=.3, cc=0, skin=0)
UNIT = M.units(5, 4)


class Physics(unittest.TestCase):
    def test_friction_port_matches_vendor_code(self):
        """The C friction law against BAM's own Python, on a grid of torques and speeds. Tolerance 1e-9 N.m."""
        c = types.ModuleType("colorama")
        class Blank:
            def __getattr__(self, _): return ""
        c.Fore = c.Back = c.Style = Blank(); sys.modules.setdefault("colorama", c)
        sys.path.insert(0, str(ROOT / "vendor/bam"))
        from bam.model import load_model
        for name, V in (("xl330", 5), ("feetech_sts3215_12V", 12)):
            m = load_model(motor_name=name, model="m6"); a = M.Act(**M.bam(name, V, 885), lever=M.LEVER)
            for tm in (-.6, -.1, 0, .03, .25, .9):
                for te in (-.5, -.02, 0, .1, .7):
                    for w in (0, .05, .3, 3):
                        self.assertAlmostEqual(M.L().friction(a, tm, te, w), float(m.compute_frictions(tm, te, w)[0]), delta=1e-9)

    def test_contact_inverts(self):
        for d1, p in M.CONTACTS:
            for skin in (0, 6e-4):
                w = M.World(**{**WORLD, "d1": d1, "p": p, "skin": skin})
                for F in (.01, .5, 4.5):
                    d = d1 * F ** (1 / p) + skin * math.sqrt(F); self.assertAlmostEqual(M.L().contact(w, d) / F, 1, delta=1e-9)

    def test_impact_peak(self):
        """A coasting mass on a spring peaks at v*sqrt(k*M): 0.02*sqrt(2222*0.515) = 0.68 N. Within 6%."""
        law = M.Law(ki=0, kp=0, kx=0, kd=0, fc=0, dith=0, va=.02, thr=1e9, est=0, react=0)
        a = plain(); w = dict(WORLD, gap=1e-3)
        law.kd = 200                                      # bring it to 20 mm/s, then drop to nothing on contact
        o, _, _ = M.sim(a, M.Cal(**IDEAL), w, law, .2, [(0, 0)], 3, (.02, .004)); held = o.peak
        k = 1 / (1 / 2500 + 1 / 2e4); hand = .02 * math.sqrt(k * .515)
        # with the speed loop still pushing, the peak must be at least the coasting value
        self.assertGreater(held, .94 * hand)
        law.kd = 60; law.thr = .003                       # retreat at once: peak cannot exceed the coasting value plus reaction time
        o, _, _ = M.sim(a, M.Cal(**IDEAL), w, law, .2, [(0, 0)], 3, (.02, .004)); self.assertLess(o.peak, 1.06 * hand); self.assertGreater(o.detect, 0)

    def test_stuck_band_in_motion(self):
        """Press with a fixed effort limit. The pad settles where the friction edge says: effort 2.09 N gives 1.0 N on the XL330. Within 5%."""
        a, c, w = M.build("xl330", dict(UNIT[2], fric=1, fscale=1, gain=1, ks=1), 0, 2e3); law = M.Law(ki=0, kp=0, kx=2000, kd=60, fc=1, dith=0, va=.004, thr=.3, est=0, react=.3)
        o, W, _ = M.sim(a, c, w, law, 4, [(0, 1.0), (4, 1.0)], win=[(3.5, 4)]); self.assertAlmostEqual(W[0][0], 1.0, delta=.05)
        up = S.edges("xl330", 1.0)[1]; self.assertAlmostEqual(up, 2.09, delta=.01)
        # by hand: motor side share .2278, load side .1065+.1420, fixed .0128 N.m, quadratic terms under 1%
        # opposite signs, so the shares add: e = 1 + .0128/.035 + .2278 e + .2485
        self.assertAlmostEqual((1 + .0128 / .035 + .2485) / (1 - .2278), up, delta=.03)

    def test_slide_by_hand(self):
        """Friction falls 1/r below what carries the weight and nobody reacts: slide = g(1-1/r)t^2/2. Within 3%.
        The pad gets 1.98 N of the 2 N effort, because the return spring takes 0.02 N."""
        o, _, _ = M.sim(plain(visc=.05), M.Cal(**dict(IDEAL, sensor=0)), dict(WORLD), M.Law(ki=0, kp=0, kx=5000, kd=40, fc=1, dith=0, va=.02, thr=.2, est=0, react=.5), .7, [(0, 2.0)], 2, (.6, 2.0, .65, .4))
        F = 2.0 - .02; cap = .4 * F; hand = .5 * 9.80665 * (1 - cap / 1.0) * .1 ** 2; self.assertAlmostEqual(o.e3 / hand, 1, delta=.03)

    def test_slip_alarm_fires(self):
        """A failure we made: the touch and slip detectors shared a counter, so no slip was ever noticed.
        By hand the shear falls 1/1.2 = 17%, past the 6% limit, through a 1 ms filter: noticed in under 5 ms."""
        law = M.Law(ki=.05, kp=.5, kx=2000, kd=40, fc=0, dith=0, va=.02, thr=.1, est=1e-3, react=.8)
        o, _, _ = M.sim(plain(visc=.05), M.Cal(**dict(IDEAL, stau=1e-3)), dict(WORLD), law, 1.0, [(0, .3), (.15, .3), (.4, 3.0)], 2, (.6, 3.0, .65, .5 / 1.2))
        self.assertGreater(o.detect, .6); self.assertLess(o.detect, .605); self.assertLess(o.e3, 2e-3)

    def test_step_size(self):
        """Halving the time step changes few verdicts: at most 2 of 32 and the badness by under 10% at the median."""
        law = M.Law(ki=.036, kp=2.7, kx=550, kd=150, fc=1, dith=0, va=.02, thr=.5, est=1e-3, react=.2); flips = 0; r = []
        for u in M.units(9, 16):
            for t in ("track", "hold"):
                b = M.build("xl330", u, 1, 2e3); x = M.score(t, *b, u, law); y = M.score(t, *b, u, law, dt=2.5e-5); flips += x[0] != y[0]; r.append(abs(y[1] / x[1] - 1))
        self.assertLessEqual(flips, 2); self.assertLess(sorted(r)[16], .1)


class Drive(unittest.TestCase):
    """Things an independent review found missing from the first version."""
    def test_pwm_slope_example(self):
        """The maker's example: PWM Slope 140, 0 to 5 V, 5000 / 276.84 = 18.06 ms. Within one 0.05 ms step."""
        v, n = 0.0, 0
        while v < 5 - 1e-12: v = M.L().ramp(v, 5.0, 140 * M.SLOPE_UNIT, 5e-5); n += 1
        self.assertAlmostEqual(n * .05, 18.06, delta=.06); self.assertAlmostEqual(S.slope(140)["ms_0_to_5v"], 18.06, delta=.01)
        self.assertEqual(M.L().ramp(0, 5.0, 0, 5e-5), 5.0)

    def test_slope_acts_inside_the_run(self):
        """Dither on an XL330: the output may never climb faster than register 255 allows, 504 V/s * 0.1383 N.m/V / 0.035 m = 1.99 N/ms.
        The same run with the limit removed must break that, or this test sees nothing."""
        law = M.Law(ki=.03, kp=.5, kx=2000, kd=40, fc=1, dith=1.5, dn=1, va=.02, thr=.5, est=1e-3, react=.3); steep = []
        for slew in (None, 0.0):
            a, c, w = M.build("xl330", UNIT[1], 1, 2e3, over={} if slew is None else dict(slew=slew))
            _, _, tr = M.sim(a, c, w, law, .4, [(0, 1.0)], trace=20000); tr = tr[tr[:, 0] > 0]; steep.append(max(abs(tr[1:, 4] - tr[:-1, 4]) / (tr[1:, 0] - tr[:-1, 0])) / 1e3)
        self.assertLess(steep[0], 1.99 * 1.01); self.assertGreater(steep[0], 1.5); self.assertGreater(steep[1], 10)

    def test_fast_host_gets_no_free_averaging(self):
        """Drive current error is redrawn once a millisecond at any host speed: 100 values in 0.1 s, not 400."""
        law = M.Law(ki=0, kp=0, kx=0, kd=0, fc=0, dith=0, va=0, thr=1, est=0, react=0)
        for Ts in (1e-3, .25e-3):
            _, _, tr = M.sim(plain(noise=.01, Ts=Ts, delay=Ts), M.Cal(**IDEAL), dict(WORLD, gap=5e-3), law, .1, [(0, 0)], trace=2000); u = tr[tr[:, 0] > 0][:, 4]
            self.assertAlmostEqual(len(set(np.round(u, 12))), 100, delta=2)

    def test_controller_uses_the_nominal_skin(self):
        """Every unit is told the design skin, whatever its real one."""
        _, c, w = M.build("xl330", UNIT[0], 1, 2e3, skin_true=.5); self.assertEqual(c.skinn, M.SKIN); self.assertEqual(w["skin"], .5 * M.SKIN)
        self.assertNotIn("(w->skin+L->est)", (ROOT / "studies/fingers/finger.c").read_text())

    def test_bought_drive_rounds_current(self):
        """10 mA a code is 10e-3 * 8 * 0.032909 / 0.035 = 0.0752 N at the pad."""
        self.assertAlmostEqual(M.SERVOS["gl30_bought"]()["steps"], .0752, delta=1e-4); self.assertEqual(M.SERVOS["gl30_custom"]()["steps"], 0)


class Scoring(unittest.TestCase):
    def test_free_finger_passes_and_dead_finger_fails(self):
        """An actuator with no friction and a perfect sensor can hold 1 N. One that never moves fails every task."""
        u = dict(UNIT[1], soff=0, sgain=1); law = M.Law(ki=.05, kp=.5, kx=2000, kd=40, fc=0, dith=0, va=.02, thr=.1, est=1e-3, react=.8)
        w = dict(WORLD, d1=1.25e-3, p=2.0, skin=M.SKIN, cc=.5); c = M.Cal(**dict(IDEAL, stau=1e-3))
        for t in ("hold", "track"): self.assertTrue(M.score(t, plain(), c, w, u, law)[0], t)
        dead = plain(fb=100)
        for t in M.TASKS + ("slip_firm",): self.assertFalse(M.score(t, dead, c, w, u, law)[0], t)

    def test_lying_sensor_is_caught_by_the_score(self):
        """A pad sensor reading 5% high must fail the 2% mean-force limit, though the controller is content."""
        u = UNIT[1]; law = M.Law(ki=.05, kp=.5, kx=2000, kd=40, fc=0, dith=0, va=.02, thr=.1, est=1e-3, react=.8); w = dict(WORLD, d1=1.25e-3, p=2.0, skin=M.SKIN, cc=.5)
        self.assertFalse(M.score("hold", plain(), M.Cal(**dict(IDEAL, stau=1e-3, sgain=1.05)), w, u, law)[0])

    def test_controller_uses_the_nominal_spring(self):
        """A leak we made: the feedforward read the unit's true spring rate. Every unit must be told the same one."""
        for u in UNIT: self.assertEqual(M.build("xl330", u, 1, 2e3)[1].ksn, 2e3)
        src = (ROOT / "studies/fingers/finger.c").read_text(); self.assertNotIn("give=1/w->ks", src)

    def test_no_sensor_never_sees_truth(self):
        """Without a pad sensor the controller's force reading is identically zero."""
        a, c, w = M.build("xl330", UNIT[0], 0, 2e3); law = M.Law(ki=0, kp=0, kx=2000, kd=60, fc=1, dith=0, va=.01, thr=.3, est=0, react=.3)
        _, _, tr = M.sim(a, c, w, law, .5, [(0, 1.0)], trace=500); self.assertEqual(abs(tr[:, 2]).max(), 0); self.assertGreater(tr[:, 1].max(), .1)


class Sums(unittest.TestCase):
    def test_bus_example(self):
        """ROBOTIS example: three servos, 4 bytes each, 17 bytes out and 32 back. Write part is 14 + 3n."""
        self.assertAlmostEqual(S.bus(3, 1e6), (17 + 32 + 23) * 10 / 1e6, delta=1e-12); self.assertAlmostEqual(1e3 * S.bus(16, 4e6), .57, delta=.001)

    def test_xl330_stall_torque(self):
        """BAM's fit predicts the maker's stall torque at 5 V: 2.0 A * 0.346 * (1 - 0.228) - 0.012 = 0.522 against 0.52 N.m."""
        x = M.bam("xl330", 5.0, 885); self.assertAlmostEqual(5 / x["R"] * x["kt"] * (1 - x["lm"]) - x["fb"], .52, delta=.01)

    def test_current_step(self):
        """First milliampere on an XL330: 0.346*sqrt(5*0.001/2.50)/0.035 = 0.442 N."""
        x = M.bam("xl330", 5.0, 885); self.assertAlmostEqual(S.current_step(x["kt"], x["R"], 5) / M.LEVER, .442, delta=.002)

    def test_every_part_is_priced(self):
        """XL330 joint with tip: 27.49 + 8 + tip 193.92 + helper 25.81 = 255.22. The first version forgot the helper."""
        self.assertAlmostEqual(S.cost("xl330", 1)[1], 255.22, delta=.01); self.assertAlmostEqual(S.PRICE["tip"][1], 2 * (82.07 + 100.50) / 2 + 3.35 + 8, delta=.01)
        self.assertAlmostEqual(S.cost("gl30_bought", 1, 1)[1] - S.cost("gl30_bought", 1)[1], 25.81, delta=.01)


class Saved(unittest.TestCase):
    R = json.loads((ROOT / "studies/fingers/results.json").read_text()); W = json.loads((ROOT / "studies/fingers/sweep.json").read_text())

    def test_counts_and_means(self):
        for v, runs in self.R["results"].items():
            for x in runs:
                for t in x["tasks"].values(): self.assertEqual(sum(t["wins"]), t["passed"]); self.assertEqual(len(t["wins"]), 128)
            m = 100 * sum(x["tasks"][t]["passed"] for x in runs for t in M.TASKS) / 8 / 128 / len(runs); self.assertAlmostEqual(self.W["mean"][v]["points"], m, delta=1e-6)

    def test_one_spring_per_option(self):
        """The spring is a part. It is chosen once, on selection units, for all eight tasks."""
        for v, runs in self.R["results"].items():
            for x in runs: self.assertEqual(x["selection"][str(x["spring"])], max(x["selection"].values()), v)

    def test_hand_price_by_hand(self):
        """16 joints, four sensed tips, one helper board a finger. The custom drive reads the tip itself, so it needs none."""
        P = {k: v[1] for k, v in S.PRICE.items()}; h = self.W["hand_16_joints_4_tips_usd"]
        self.assertAlmostEqual(h["xl330"], 16 * (P["xl330"] + P["servo_share"]) + 4 * (P["tip"] + P["helper"]), delta=1)
        self.assertAlmostEqual(h["gl30_custom"], 16 * (P["gl30"] + P["gl30_mech"] + P["custom"] + P["custom_enc"]) + 4 * P["tip"], delta=1)

    def test_saved_run_repeats(self):
        """Rescoring the first 16 saved units gives the same verdicts."""
        import tune
        us = M.units(tune.CONF, 128)[:16]
        for v in ("xl330/pad+dither", "gl30_bought/pad+dither@0.25ms"):
            x = self.R["results"][v][0]
            for t in ("one_gram", "fragile", "track"): self.assertEqual(tune.confirm(v, t, x["tasks"][t]["law"], x["spring"], us)["wins"], x["tasks"][t]["wins"][:16], (v, t))


if __name__ == "__main__":
    unittest.main()
