"""The careful handover and the holders after the gears (studies/holdarm). OUR SIMULATION around the maker's executed drive program. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_holdarm
Hand sums, the failures we met while building it, and that the page's tables come from the stored rows. It does not repeat the scoring runs."""
import json, math, unittest
import numpy as np
from independent.commercial.joint.cases import level1, play, work
from independent.commercial.joint.image import level1 as image
from independent.commercial.joint.outside import data
from independent.commercial.joint.parts import Fault
from independent.commercial.studies.holdarm import compare, hold, parts, report, study
T0 = .2
READY = image.library('x1').exists()


def go(faults=(), t=T0, end=.47, stop=True, job='hold', way=None, unit=None, **k): return hold.run(work.JOBS[job], [data.heavy()], end, way=way, unit=unit, faults=[Fault(n, a, p, n, value=v) for n, p, a, v in faults], stop_at=t if stop else None, **k)
def mm(r, t=T0): q = r.trace['j0.q']; return 400 * float(np.abs(q[r.trace['t'] >= t] - np.interp(t, r.trace['t'], q)).max())
words = lambda r: ' | '.join(w for _, _, w in r.log)


class Sums(unittest.TestCase):
    def test_drop_by_hand(self):
        """A level arm lets go: the small model against the hand sum. The hand sum keeps gravity constant, so 12 %."""
        w = dict(parts.brake(30., 1., spread=(40., 40.), strong=1.), k=(1e5, 1e5)); a = dict(q=np.zeros(1), v=np.zeros(1), load=np.array([parts.G]), j=np.array([parts.J]), slip=np.zeros(1), low=np.zeros(1), n=1); x = compare.fall(a, w)
        seen = compare.FAST / (parts.G / parts.J) + compare.LATE; self.assertAlmostEqual(1e-3 * x['seen'][0], seen, delta=2e-4); hand = parts.drop(30., .040, seen); self.assertLess(abs(x['mm'][0] / (400 * hand) - 1), .12, (x['mm'][0], 400 * hand)); self.assertTrue(x['still'][0])

    def test_a_slow_brake_loses_to_a_fast_one(self):
        self.assertGreater(parts.drop(30., .100, .02), 2.5 * parts.drop(27.5, .025, .02)); self.assertEqual(parts.drop(15., .02, .02), math.inf)      # too weak: never stops

    def test_slide(self):
        k, play_ = 2000., .02; x, f = compare.slide(0., -.01 - 10 / k, 0., k, play_, 0., 30., 1e-4); self.assertAlmostEqual(float(f), 10.); self.assertEqual(float(x), 0.)      # under its limit: a spring
        x, f = compare.slide(0., -.1, 0., k, play_, 0., 30., 1e-4); self.assertAlmostEqual(float(f), 30.); self.assertAlmostEqual(float(x), -.1 + .01 + 30 / k)                    # over it: slips and keeps 30
        self.assertEqual(float(compare.slide(0., -.005, 0., k, play_, 0., 30., 1e-4)[1]), 0.)                                                                                     # inside its play

    def test_weights_and_energy(self):
        w = parts.counterweight(.8, .15); self.assertAlmostEqual(w['kg'] * 9.81 * .15, .8 * parts.G, 6); self.assertAlmostEqual(w['kg'], 9.39, 1); self.assertAlmostEqual(parts.stop_energy(.5, -.62), 17.28 * (math.sin(.5) + math.sin(.62)), 6); self.assertAlmostEqual(parts.knock(5., 3000.), 116.2, delta=.1)

    def test_never_exactly_no_limit(self):
        """The bench's adapter takes a torque limit of 0 as 'none given': the drive then pushed again at the end of the ramp."""
        from independent.commercial.joint.host import Host
        h = hold.HoldHost.dress(Host(work.JOBS['hold'], [data.heavy()], [data.heavy()]), []); h.zero = [0.]; h.ramp = [(0., 1.2)]; h.place = [0.]; out = []
        for k in range(120): h.k = k; out += [c['max_torque_nm'] for _, _, c in h.orders(k * 2e-3, [None], [None])]
        self.assertGreater(min(out), 0.); self.assertLess(out[-1], .01 * 1.2); self.assertEqual(sorted(out, reverse=True), out)


@unittest.skipUnless(READY, 'the joint\'s firmware library is not built: python3 -B -m independent.commercial.joint.image.build')
class Handover(unittest.TestCase):
    def test_a_good_brake_gets_the_arm(self):
        r = go(end=.45); self.assertEqual(r.states, ['let go']); self.assertLess(mm(r), 1.); self.assertEqual(r.trace['j0.gates'][-1], 0.); self.assertNotIn('ignores', words(r))      # the first version was judged too early by the old rule 'drive ignores the stop wire'

    def test_a_dead_brake_does_not(self):
        """How fast the board sees it, by hand: the limit falls by the held torque in 0.1 s, so the missing torque grows evenly and the arm sinks as t^3."""
        r = go([('no_grip', 'brake', .1, 0.)]); self.assertEqual(r.states, ['keep']); self.assertLess(mm(r), 12.); self.assertEqual(r.trace['j0.gates'][-1], 1.); seen = next(t for t, _, w in r.log if 'sinks' in w) - T0 - hold.SET['wait_s']
        load = parts.G * math.cos(.3); jt = parts.J + data.J_ROTOR * 225; t = (6 * hold.SET['motor'] * jt * hold.SET['ramp_s'] / load) ** (1 / 3); rub = data.FRIC[0] + data.FRIC[1] * load; low, high = t + .0023, t + .0023 + hold.SET['ramp_s'] * rub / load + .004
        self.assertTrue(low <= seen <= high, (low, seen, high))      # without and with the gear's friction, order and answer 2.3 ms, a few ms of reading

    def test_other_stops_are_untouched(self):
        a, b = (go([('hang', 'drive', T0, 0.)], stop=False, end=.32, handover=h) for h in (False, True)); self.assertTrue(np.array_equal(a.trace['j0.q'], b.trace['j0.q'])); self.assertEqual(a.log, b.log)

    def test_a_drive_that_breaks_while_it_keeps_the_arm(self):
        """The hold for help must not keep a faulty drive powered."""
        r = go([('no_grip', 'brake', .1, 0.), ('enc_freeze', 'drive', .37, 0.), ('wrong_volts', 'drive', .37, 1.)], end=.42); t = r.trace['t']; off = t[(t > .37) & (r.trace['j0.gates'] < .5)]; self.assertTrue(len(off)); self.assertLess(off[0] - .37, .025)


class Page(unittest.TestCase):
    def test_tables_come_from_the_stored_rows(self):
        page = report.PAGE.read_text()
        for name, text in report.tables().items(): self.assertIn(text, page, f'table {name}: python3 -B -m independent.commercial.studies.holdarm.report')

    def test_scoring_machines_are_new(self):
        rows = report.rows('hold', 'confirmation'); self.assertTrue(rows); self.assertGreaterEqual(min(r['machine'] for r in rows), 300)      # joint/ used 0 to 27
        self.assertEqual(len({(r['joint'], r['ours']) for r in rows}), 1, 'rows of different programs in one table')


if __name__ == '__main__': unittest.main()
