"""The virtual joint: energy, time step, hand calculations, no foresight, and the contracts of its three parts. SPDX-License-Identifier: MIT
OUR SIMULATION. Everything here is about arithmetic and wiring, nothing about hardware."""
import math, unittest
from dataclasses import replace
import numpy as np
from independent.commercial.joint import core
from independent.commercial.joint.cases import FAULTS, JOBS, level1, play, score
from independent.commercial.joint.cases.contract import Cases                      # noqa: F401  run here
from independent.commercial.joint.image.contract import Frames, Level0             # noqa: F401
from independent.commercial.joint.outside import data, supply
from independent.commercial.joint.outside.contract import Outside                  # noqa: F401
from independent.commercial.joint.parts import Fault
FROZEN = FAULTS['drive program frozen']; G, N, KT, J, JR = data.G, data.RATIO, data.KT25, data.J_LINK, data.J_ROTOR; F0, F1 = data.FRIC      # the nominal machine's own numbers, one source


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
        """At rest at q the motor carries (load -+ friction) / ratio: with q = 0.5, 15.2 -+ 2.4 N.m, 10.2 to 14.2 A at the magnets' cold strength. Same limits that the gear friction allows."""
        T = self.ok.trace; k = (T['t'] > .45) & (T['t'] < .54); load = G * math.cos(T['j0.q'][k].mean()); f = F0 + F1 * load; i = T['j0.iq_a'][k].mean(); self.assertTrue((load - f) / N / KT - .1 < i < (load + f) / N / KT + .1, i)

    def test_fall_before_the_brake_by_hand(self):
        """From torque off to 21 ms later nothing but gravity and gear friction acts: the momentum J qd + Jr N w changes by the time integral of -G cos q + friction. 5 %."""
        T = self.bad.trace; t = T['t']; k = (t > FROZEN.t + 1e-3) & (t < FROZEN.t + 20e-3); p = J * T['j0.qd'] + JR * N * T['j0.rotor_rad_s']; f = -G * np.cos(T['j0.q'][k]) + F0 + F1 * abs(T['j0.gear'][k])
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
        """The leg to come: three joints, one supply and one board. Copies do what one does. Only joint 1 freezes and only joint 1 is braked at once. Then the board cuts the branch, because a loaded joint still moves after the reset, and brakes the two healthy joints at that moment."""
        s = JOBS['short']; j = replace(s, q0=s.q0 * 3, moves=s.moves * 3); one = core.run(s).trace; three = core.run(j).trace
        for i in range(3): self.assertLess(400 * np.abs(three[f'j{i}.q'] - one['j0.q']).max(), .3)
        r = core.run(j, faults=[replace(FROZEN, t=.19, joint=1)]); log = [q for q in r.log if q[2] != 'started']; self.assertEqual((log[0][1], log[0][2]), (1, 'health wire quiet: brake')); cut = next(q[0] for q in log if q[2] == 'supply cut'); self.assertLess(cut, .19 + .025)
        T = r.trace; early = (T['t'] > .15) & (T['t'] < cut); self.assertEqual(T['j0.brake'][early].max(), 0.); self.assertEqual(T['j1.brake'][-1], 4.); others = [q[0] for q in log if q[1] in (0, 2)]; self.assertAlmostEqual(min(others), cut, delta=1e-4)


class Joined(unittest.TestCase):
    """What went wrong when the three parts were joined. One small case each."""
    def test_the_solver_no_longer_gives_up_on_a_dead_branch(self):
        """Frozen drive and a brake that does not grip: the joint falls and spins the motor on a sagging branch. By hand from 5 ms after the fault: the fall never gains more than G / (J + Jr N^2) x t."""
        r = core.run(JOBS['lower'], faults=[replace(FROZEN, t=.75), Fault('b', .75, 'brake', 'no_grip')], end=.85); T = r.trace; k = T['t'] >= .75; self.assertAlmostEqual(T['t'][-1], .85, places=6); self.assertLess(abs(T['j0.qd'][k][-1] - T['j0.qd'][k][0]), G / (J + JR * N * N) * .1); self.assertFalse(score(r)['held'])

    def test_a_drive_that_dies_before_it_is_trusted(self):
        """The board trusts the health wire after 20 ms of pulses. A drive that crashed inside those 20 ms was braked, but nobody was told and a late pulse would have opened the brake again."""
        for t, text in ((.035, 'health wire quiet: brake'), (.01, 'health wire never started: brake stays closed')):
            r = play.run(JOBS['hold'], [data.heavy(conf=level1.CHECK)], faults=[Fault('x', t, 'drive', 'crash')], end=.2); self.assertEqual(r.log[0][2], text); self.assertEqual(r.trace['j0.brake'][-1], 4.); self.assertLess(400 * np.ptp(r.trace['j0.q']), 30.)


    def test_braking_neighbours_do_not_drop_the_main_contactor(self):
        """Three joints lower together, one freezes, the branch is cut. The two others are slowing down and send current back through the open switch's own diode. The board's first version took that for a switch that had not opened and dropped the main contactor:
        the whole robot lost its supply, and with a dead clamp the braking energy had nowhere to go. By hand: the diode path holds the branch near battery + 0.8 V + 20 mohm x current, under 40 V; without it only the suppressor diodes are left, above 44 V."""
        L = JOBS['lower']; j = replace(L, q0=L.q0 * 3, moves=L.moves * 3); fs = [replace(FROZEN, joint=1), Fault('c', FROZEN.t, 'supply', 'clamp_dead')]; peak = {}
        for how in ('both ways', 'amps'):
            m = [data.heavy() for _ in range(3)]; m[0]['board'] = dict(cut_check=how, brake_with_cut=how == 'amps'); r = core.run(j, machines=m, faults=fs, end=.95); peak[how] = r.peak_v; self.assertEqual(any('contactor' in q[2] for q in r.log), how == 'both ways')
        self.assertLess(peak['amps'], 40.); self.assertGreater(peak['both ways'], 44.)


if __name__ == '__main__': unittest.main()
