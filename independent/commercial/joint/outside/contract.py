"""What outside/ must keep true whatever is put in it. Run by tests/test_joint_core.py. SPDX-License-Identifier: MIT"""
import math, unittest
from . import boards, brake, build, data, supply
from ..parts import BoardIn, BranchLines, Report
H = 50e-6


def seen(t, edge=None, q=0., order=None, **k): return BoardIn(t, [t if edge is None else edge], [(t, q)], [(t, 0.)], [(t, dict(joint=0, joint_rad=order or 0., joint_rad_s=0.))], [Report(t, 10, 0, q, 0., 0., 0., 37.8, 1 + round(t / H))] if edge is None or edge >= t else [], 37.8, 0., **k)


class Outside(unittest.TestCase):
    def test_build_gives_every_part(self):
        p = build([data.heavy(), data.heavy(('development', 0))]); self.assertEqual(set(p), {'supply', 'board', 'brakes', 'angles', 'forces'}); self.assertEqual([len(p[k]) for k in ('brakes', 'angles', 'forces')], [2, 2, 2])

    def test_same_number_same_machine_and_streams_differ(self):
        a, b, c = data.heavy(('development', 3)), data.heavy(('development', 3)), data.heavy(('selection', 3)); self.assertEqual(a, b); self.assertNotEqual(a['seed'], c['seed'])

    def test_brake_follows_the_hand_line(self):
        """From 0.84 A the coil's current reaches the level that goes with 90 % torque, against 68 V, after L/R ln((8 + 68) / (level 8 + 68)); then the maker's 20 ms, both times one slowness factor: 28 ms for this one.
        So 0 at 22 ms, 90 % of 4 N.m at 28 ms, straight between. Tolerance 2 %."""
        b = brake.PowerOffBrake(4., .028); b.torque(0., H, True); f = [b.torque(.1 + k * H, H, False) for k in range(1000)]; at = lambda ms: f[round(ms * 1e-3 / H)]
        c = brake.circuits.coil(80, .5); fall = lambda x: 1e3 * c['l'] / c['r'] * math.log((8 + 68) / (x * 8 + 68)); slow = 28 / (20 + fall(c['level'])); start = slow * (15 + fall(.5)); self.assertTrue(20 < start < 23, start)
        self.assertEqual(at(start - .2), 0.); self.assertAlmostEqual(at((start + 28) / 2), 1.8, delta=.04); self.assertAlmostEqual(at(28), 3.6, delta=.04); self.assertEqual(at(40), 4.)

    def pump(self, s, amps, seconds, h=H, lines=None):
        """A drive that pushes a fixed current back, through its own 1.2 mF and 10 mohm. -> branch volts of every step, its capacitor's volts at the end."""
        v, out, c = 37.8, [], 1.2e-3; x = math.exp(-h / .01 / c)
        for k in range(round(seconds / h)): n = s.solve(k * h, h, [(v, h / (c * (1 - x)), True)], lines or BranchLines()); end = n + .01 * amps; w = end + (v - end) * x; s.settle(h, [c * (w - v) / h - amps]); v = w; out.append(n)
        return out, v

    def test_charging_the_capacitors_by_hand(self):
        """Battery refuses, no clamp: 10 A into 2 x 1.2 mF for 0.5 ms lifts their mean by 10 x 0.0005 / 0.0024 = 2.083 V. 3 %: the last step's current is still owed."""
        s = supply.Branch(clamp=False); s.inject('battery_refuses'); _, v = self.pump(s, 10., 5e-4, 10e-6); self.assertAlmostEqual((v + s.vn) / 2 - 37.8, 2.083, delta=.0625)

    def test_clamp_holds_the_branch_at_every_step_size(self):
        """20 A into a 1 ohm clamp: it chops between its two levels. Above 40.8 V come at most two steps of 20 A into 2.4 mF (0.83 V at 50 us) and 20 A in the leads (0.2 V)."""
        for h in (100e-6, 50e-6, 25e-6):
            s = supply.Branch(); s.inject('battery_refuses'); v, _ = self.pump(s, 20., .02, h); self.assertLess(max(v), 40.8 + 2 * 20 * h / 2.4e-3 + .2); self.assertGreater(min(v[len(v) // 2:]), 39.8 - 2 * 21 * h / 2.4e-3 - .4)
            self.assertAlmostEqual(s.heat / .02, 20 * 40.3, delta=.12 * 20 * 40.3)      # the resistor burns what comes back, less what the capacitors took first

    def test_open_switch_carries_braking_current_backwards_only(self):
        """The branch transistor is open: charge still flows to the battery through its body, 0.8 V higher, and none comes out."""
        s = supply.Branch(); v, _ = self.pump(s, 10., .03, lines=BranchLines(switch=False)); self.assertAlmostEqual(v[-1], 37.8 + .8 + .2, delta=.1); self.assertLessEqual(s.batt_a, 0.)

    def run_board(self, until, make):
        b = boards.StopBoard(); b.start(0); b.release(0); k = 0
        while k * H < until: k += 1; l, br = b.step(H, make(k * H))
        return b, l[0], br

    def test_board_leaves_healthy_work_alone(self): b, l, br = self.run_board(.3, seen); self.assertIsNone(b.first); self.assertTrue(l.coil and br.switch and not l.reset and not l.stop_open)

    def test_board_acts_when_the_pulses_stop(self):
        """Last pulse at 100 ms: brake 0.23 ms later (limits.json health_lapse_ms), reset 3 ms after that, each within a board tick or two."""
        b, l, _ = self.run_board(.12, lambda t: seen(t, edge=min(t, .1))); self.assertFalse(l.coil); self.assertTrue(l.reset); w = [t for t, _, what in b.log if what != 'started']; self.assertAlmostEqual(w[0], .10023, delta=1.01 * H); self.assertAlmostEqual(w[1], .10323, delta=1.1e-3)

    def test_board_sees_a_joint_that_does_not_obey(self):
        """From 0.2 s the joint runs off at 3 rad/s. Over the watcher's five readings the speed passes 1.5 rad/s after 2.5 ms, twice in a row by 4 ms; the reading itself is fresh here."""
        b, l, _ = self.run_board(.23, lambda t: seen(t, q=max(0., t - .2) * 3)); self.assertTrue(l.reset and not l.coil); self.assertAlmostEqual(b.first, .204, delta=1.6e-3)
