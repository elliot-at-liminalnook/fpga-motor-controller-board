"""The virtual joint: energy, time step, hand calculations, no foresight, and the contracts of its three parts. SPDX-License-Identifier: MIT
OUR SIMULATION. Everything here is about arithmetic and wiring, nothing about hardware."""
import math, unittest
from dataclasses import replace
import numpy as np
from independent.commercial.joint import core
from independent.commercial.joint.cases import FAULTS, JOBS, score
from independent.commercial.joint.cases.contract import Cases                      # noqa: F401  run here
from independent.commercial.joint.image.contract import Frames, Level0             # noqa: F401
from independent.commercial.joint.outside import data, supply
from independent.commercial.joint.outside.contract import Outside                  # noqa: F401
from independent.commercial.joint.parts import Fault
FROZEN = FAULTS['drive program frozen']; G, N, KT = 17.28, 15., .083; J, JR = .18, 5.33232e-4


class Whole(unittest.TestCase):
    @classmethod
    def setUpClass(cls): L = JOBS['lower']; cls.ok = core.run(L); cls.bad = core.run(L, faults=[FROZEN]); cls.stop = core.run(L, stop_at=FROZEN.t)

    def test_energy_is_accounted_for(self):
        """Each hand-over point has its own account. 0.01 % of what moved."""
        for r in (self.ok, self.bad, self.stop):
            for part in ('supply', 'hand_over', 'link'): self.assertLess(abs(r.audit[part]), 1e-4 * r.audit['moved'], part)
            self.assertLess(abs(r.audit['drive'][0]), 1e-4 * r.audit['moved'])

    def test_the_energy_check_can_fail(self):
        """The first version forgot the current still owed from the step before and lost 0.9 J. The same mistake planted again must show."""
        class Forgets(supply.Branch):
            def settle(self, h, amps): super().settle(h, amps); self.owed = self.expect - sum(amps)
        r = core.run(JOBS['lower'], parts=dict(supply=Forgets())); self.assertGreater(abs(r.audit['supply']), 1e-3 * r.audit['moved'])

    def test_half_the_step_gives_the_same_answer(self):
        a, b = core.run(JOBS['lower'], faults=[FROZEN], h=25e-6), core.run(JOBS['lower'], stop_at=FROZEN.t, h=25e-6)
        for x, y in ((self.bad, a), (self.stop, b)): self.assertAlmostEqual(score(x)['moved_mm'], score(y)['moved_mm'], delta=.1)

    def test_half_the_step_with_the_clamp_chopping(self):
        f = [Fault('battery refuses', .5, 'supply', 'battery_refuses')]; a, b = (core.run(JOBS['lower'], faults=f, h=h) for h in (50e-6, 25e-6)); self.assertGreater(a.peak_v, 40.8); self.assertAlmostEqual(a.peak_v, b.peak_v, delta=.3)
        self.assertLess(400 * np.abs(a.trace['j0.q'][-400:] - b.trace['j0.q'][-400:]).max(), .3); self.assertLess(abs(a.audit['supply']), 1e-3 * a.audit['moved'])

    def test_holding_current_by_hand(self):
        """At rest at q the motor carries (load -+ friction) / ratio: with q = 0.49, 15.2 -+ 1.87 N.m, 10.7 to 13.8 A. Same limits that the gear friction allows."""
        T = self.ok.trace; k = (T['t'] > .45) & (T['t'] < .54); load = G * math.cos(T['j0.q'][k].mean()); f = .4057 + .0965 * load; i = T['j0.iq_a'][k].mean(); self.assertTrue((load - f) / N / KT - .1 < i < (load + f) / N / KT + .1, i)

    def test_fall_before_the_brake_by_hand(self):
        """From torque off to 21 ms later nothing but gravity and gear friction acts: the momentum J qd + Jr N w changes by the time integral of -G cos q + friction. 5 %."""
        T = self.bad.trace; t = T['t']; k = (t > FROZEN.t + 1e-3) & (t < FROZEN.t + 20e-3); p = J * T['j0.qd'] + JR * N * T['j0.rotor_rad_s']; f = -G * np.cos(T['j0.q'][k]) + .4057 + .0965 * abs(T['j0.gear'][k])
        self.assertAlmostEqual((p[k][-1] - p[k][0]) / (f[:-1].sum() * 2.5e-4), 1., delta=.05)

    def test_brake_holds_the_load(self):
        """4 N.m x 15 = 60 N.m against 17.3: the shaft must stop and stay. By hand from full grip: momentum / (60 + 2 - 17) s."""
        T = self.bad.trace; t = T['t']; on = FROZEN.t + 28.5e-3; i = np.searchsorted(t, on); p = J * abs(T['j0.qd'][i]) + JR * N * abs(T['j0.rotor_rad_s'][i]); still = t[np.nonzero(abs(T['j0.rotor_rad_s']) > .5)[0][-1]] - on
        self.assertTrue(score(self.bad)['held']); self.assertLess(still, 2.5 * p / 45); self.assertGreater(still, 0)

    def test_level1_clock(self):
        """servo.pwm_rate_hz alone told the maker's code 20 kHz while the bench ran it at 15: reported speed was 4/3 of the real one and the hand missed its plan by 19 mm. Now both share one rate."""
        with core.Rig(JOBS['lower']) as r:
            while r.t < .75: r.step()
            self.assertAlmostEqual(r.drives[0].report().vel_rad_s / r.drives[0].truth()['rotor_rad_s'], 1., delta=.03)
        T = self.ok.trace; self.assertLess(400 * np.abs(T['j0.q'] - T['j0.plan'])[T['t'] > .1].max(), 8.)

    def test_nobody_sees_the_fault_coming(self):
        """Up to the fault a run with a fault is the same, bit for bit, as one without. So no part was told."""
        a, b = self.ok.trace, self.bad.trace; k = a['t'] < FROZEN.t - 1e-9
        for n in a: np.testing.assert_array_equal(a[n][k], b[n][:len(k)][k], n)

    def test_a_fault_between_two_steps_starts_on_time(self):
        with core.Rig(JOBS['short'], faults=[replace(FROZEN, t=.1000123)]) as r:
            seen = []
            while r.t < .1002: r.step(); seen.append(r.t)
        self.assertIn(.1000123, seen); self.assertAlmostEqual(seen[-1] / 50e-6, round(seen[-1] / 50e-6), places=6)

    def test_recording_holds_what_came_before_and_only_what_a_board_can_see(self):
        r = self.bad.recorder; x = r.rows(); self.assertLess(x[0, 0], FROZEN.t - .45); self.assertGreater(x[-1, 0], FROZEN.t + .2); self.assertLess(np.diff(x[:, 0]).max(), 1.2e-3)
        for n in r.names: self.assertNotRegex(n, 'rotor|plan|true|brake_nm|gates')

    def test_healthy_work_is_left_alone(self): self.assertIsNone(self.ok.stopped_t); self.assertIsNone(core.run(JOBS['raise']).stopped_t)

    def test_unknown_fault_is_an_error_not_a_pass(self):
        with self.assertRaises(KeyError): core.run(JOBS['short'], faults=[Fault('x', .1, 'drive', 'no such thing')])

    def test_three_copies_on_one_branch(self):
        """The leg to come: three joints, one supply and one board. Unloaded copies do what one does. Only joint 1 freezes, only joint 1 is braked."""
        s = JOBS['short']; j = replace(s, q0=s.q0 * 3, moves=s.moves * 3); one = core.run(s).trace; three = core.run(j).trace
        for i in range(3): self.assertLess(400 * np.abs(three[f'j{i}.q'] - one['j0.q']).max(), .3)
        r = core.run(j, faults=[replace(FROZEN, t=.19, joint=1)]); self.assertEqual({q[1] for q in r.log if q[2] != 'started'}, {1}); self.assertEqual(r.trace['j0.brake'][-1], 0.); self.assertEqual(r.trace['j1.brake'][-1], 4.)


if __name__ == '__main__': unittest.main()
