"""What the outside review of RECOVER.md found, as small cases. In its own file so that each stays short. SPDX-License-Identifier: MIT. OUR SIMULATION."""
import math, unittest
from independent.commercial.studies.recover import report, robot as P, runs as R
from independent.commercial.tests.test_recover import one
NEW2 = R.RULE2; TURN = 2 * R.TURN['heavy']      # one electrical turn at a heavy joint's rotor


class Review(unittest.TestCase):
    """Failures the reviewer of 2026-12-22 found, each as a small case with a known answer."""
    def test_a_slip_between_the_two_checks(self):
        """By hand: a limit of 1.2 rad is 0.19 of an electrical turn, 0.8 rad is 0.13. With 0.19 turn wrong only cos(1.2) = 36% of the push is left, with 0.13 turn 70%.
        Robot 0 of the second score, 0.152 turn in 50 ms: it fell with the first limit and nothing was reported."""
        self.assertAlmostEqual(1.2 / math.tau, .191, 3); self.assertAlmostEqual(.8 / math.tau, .127, 3); self.assertAlmostEqual(math.cos(1.2), .36, 2); self.assertAlmostEqual(math.cos(.8), .70, 2)
        a, b = (R.run('deep crouch', ('second', 0), dict(h, rules=h['rules'] | dict(zero=.5)), [(.5, 'jump', 'left_knee', -.152 * TURN)], slip_s=.05, after=1.5) for h in (R.NEW, R.NEW2)); self.assertFalse(a['up']); self.assertIsNone(a['slip']); self.assertTrue(b['finished']); self.assertAlmostEqual(b['slip'], .55, delta=.05)

    def test_the_plan_leans_under_a_one_sided_load(self):
        """By hand: 1 kg in a hand 0.27 m from the middle, on a robot of 44.5 kg, moves the weight centre 1 x 0.27 / 44.5 = 6.0 mm sideways."""
        b, _, _ = R.plan(R.ONE); q = b.legs(P.REST, .5); A, p = b.frames(q); i = b.li.index('left_hand'); y = (p[i] + A[i] @ [0, 0, -.12])[1]; self.assertAlmostEqual(b.mass, 44.5, delta=.1); self.assertAlmostEqual(y, .27, delta=.005); hand = y / b.mass; self.assertAlmostEqual(b.off_middle(q), hand, delta=1e-5); self.assertAlmostEqual(1e3 * hand, 6.0, delta=.1)
        b, _, _ = R.plan(R.ONE, True); q = b.legs(P.REST, .5); self.assertLess(abs(b.off_middle(q)), 1e-6); self.assertAlmostEqual(q[1], q[7]); self.assertAlmostEqual(q[1], -q[5]); self.assertAlmostEqual(math.degrees(q[1]), .7, delta=.1)

    def test_a_slow_one_handed_crouch(self):
        """Robot 2 of the second score fell with the first rules when it moved slowly, 3 s each way, with no fault at all."""
        a, b = (R.run(report.SLOW, ('second', 2), dict(h, rules=h['rules'] | dict(zero=.5))) for h in (R.NEW, R.NEW2)); self.assertFalse(a['up']); self.assertTrue(b['finished']); self.assertLess(b['tilt'], 3)

    def test_the_drive_sees_a_freeze_by_itself(self):
        """The first voltage check read the simulation's own fault flag. By hand: at 28 rad/s the rotor passes one of the 16,384 marks every 14 us, so a reading that stays for 200 us has frozen."""
        src = (P.HERE / 'joint.hpp').read_text(); body = src.split('void ballot()')[1].split('void zero_error')[0].split('  double jlim')[0]; self.assertNotIn('frozen', body); self.assertIn('!still', body); self.assertAlmostEqual(math.tau / 16384 / 28 * 1e6, 13.7, 1)
        r = one(NEW2, job='fast crouch', events=[(.25, 'frozen', 'left_knee')], until=.8); self.assertEqual(r.noticed()['drive'], {}); self.assertTrue([w for w in r.watcher() if w['kind'] != 'none'])

    def test_a_second_move_shows_a_small_slip(self):
        """By hand: a slip of 1/12 turn is 0.52 rad electrical. While the knee moves, the voltage must read that, less the drive's own small errors. A healthy knee reads near zero."""
        x = R.run('deep crouch', None, dict(R.NEW2, rules=NEW2), [(.5, 'jump', 'left_knee', TURN / 12)], after=.5, double=True); self.assertTrue(x['finished']); self.assertIsNone(x['slip']); self.assertAlmostEqual(abs(x['check']['left_knee']), math.tau / 12, delta=.12); self.assertLess(abs(x['check']['right_knee']), .1); self.assertGreater(abs(x['check']['left_knee']), R.CHECK)

    def test_the_first_score_still_comes_out(self):
        """The program changed after the first score. With the first rules it must still give the stored numbers."""
        d = report.load()[3]['results']
        for c in ('knee slip +0.25 at once', 'knee slip, slow'):
            for w in ('now', 'new'): _, job, ev, more = R.cases(3)[c]; x = R.run(job, ('confirmation', 3), R.WAYS[w], ev, **more); self.assertEqual([x[k] for k in ('up', 'finished', 'tilt', 'top')], [d[f'{c} | {w}'][k] for k in ('up', 'finished', 'tilt', 'top')])


if __name__ == '__main__': unittest.main()
