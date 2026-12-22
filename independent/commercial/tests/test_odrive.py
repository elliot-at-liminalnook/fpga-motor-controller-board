"""ODrive v0.5.6 adapter: hand calculations, known failures, and vendor tree unchanged. SPDX-License-Identifier: MIT
run from the repository root:  independent/commercial/bin/light python3 -m unittest independent.commercial.tests.test_odrive
Covers the adapter on the simulated bench. Does NOT cover any real board, nor the closed firmware in S1, Pro or Micro."""
import math, subprocess, sys, unittest
from pathlib import Path
TOP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(TOP), str(TOP / 'adapters' / 'odrive')]
from bench import bm
import characterise as ch

A = 'odrive'
READY = bool(list((TOP / 'build').glob('*/libodrive56.so')))
DEAD = ch.DEAD_ODRIVE


@unittest.skipUnless(READY, 'build first: bin/light adapters/odrive/build.sh')
class ODrive(unittest.TestCase):
    def case(self, m='H', **k):
        more = k.pop('more', None)
        return bm.case(ch.LIB[A], m, more=ch.base(A, m, more), **k)

    def test_vendor_tree_unchanged(self):
        g = ['git', '-C', str(TOP / 'vendor/ODrive')]
        self.assertEqual(subprocess.run(g + ['rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip(), '3a2e4dd1bfbda9e4c534d5c7d8428a99c361e783')
        self.assertEqual(subprocess.run(g + ['status', '--porcelain'], capture_output=True, text=True).stdout, '')

    def test_registers_and_gains(self):
        """The vendor code itself must have set these: 24 kHz, 20 counts of dead time, Kp = w*L, Ki = w*R."""
        r, p = ch.probed(A, self.case(iq=0, duration=.02))
        self.assertTrue(r.ok, r.err)
        self.assertEqual([p[k] for k in ('arr', 'rcr', 'deadtime_counts', 'ck_div', 'ocmode', 'misconfigured')], [3500, 2, 20, 0, 7, 0])
        self.assertEqual(r['control_hz'], 168e6 / 2 / 3500 / 3)
        self.assertAlmostEqual(p['p_gain'], 1000 * 16e-6, places=6)
        self.assertAlmostEqual(p['i_gain'], 1000 * .044, places=3)
        self.assertAlmostEqual(p['max_allowed_current'], .9 * 1.35 / .0005 / 40, places=3)

    def test_current_sign_and_size(self):
        """Mean must land within one converter step: 3.3/4096/(0.5 mohm*40) = 40.3 mA."""
        for iq in (10., -10.):
            for w in (0, 96):
                r = bm.run(self.case(iq=iq, speed=w, duration=.12, more={'windows': [{'t0': .06, 't1': .12}]}))
                self.assertIsNone(r['disabled_t'])
                self.assertLess(abs(r.win()['iq'] - iq), 3.3 / 4096 / .02)
                self.assertAlmostEqual(r.win()['torque'], .08 * r.win()['iq'], places=3)

    def test_phase_margin_is_the_delay(self):
        """Current is sampled, the duty starts 125 us later and holds 125 us: 187.5 us total.
        Pole cancelled, so margin = 90 deg - 360*fc*187.5 us at crossover fc = w/2pi."""
        r = bm.bandwidth(ch.LIB[A], 'P', bias=1, more=ch.base(A, 'P', {'config': {'current_bw_hz': 660}}))
        self.assertAlmostEqual(r['crossover_hz'] / 660, 1, delta=.04)
        self.assertAlmostEqual(r['phase_margin_deg'], 90 - 360 * r['crossover_hz'] * 187.5e-6, delta=4)

    def test_stiffness_is_the_product_of_gains(self):
        r = ch.hold(A)
        for k, v in r.items():
            self.assertTrue(v['live'], k)
            self.assertAlmostEqual(v['got_nm_rad'] / v['asked_nm_rad'], 1, delta=.02, msg=k)

    def test_own_calibration(self):
        """Dead time makes the measured resistance read high by 4/3*V*td*f/I. Known answer, not a tuning error."""
        for m, v in ch.setup(A).items():
            M = bm.MOTORS[m]
            I = .4 * M['i_max_a']
            hand = v['true_r'] + 4 / 3 * M['vbus'] * DEAD * 24e3 / I
            self.assertAlmostEqual(v['probe']['R'] / hand, 1, delta=.03, msg=m)
            self.assertAlmostEqual(v['l_ratio'], 1, delta=.2, msg=m)
            self.assertEqual(v['probe']['direction'], v['true_direction'])
            self.assertLess(abs(v['angle_error_rad']), .02)

    def test_command_timeout(self):
        c = self.case(iq=2, duration=.3, more={'faults': [{'t': .1, 'type': 'host_loss'}], 'config': {'watchdog_s': .05}})
        r = bm.run(c)
        self.assertAlmostEqual(r['disabled_t'] - .1, .05, delta=.0025)      # host sends every 1 ms, watchdog ticks at 8 kHz
        r = bm.run(bm.merge(c, {'config': {'watchdog_s': 0}}))              # shipped default: no timeout at all
        self.assertIsNone(r['disabled_t'])

    def test_dead_encoder_trips(self):
        """Error-rate filter passes 5 % after -ln(0.95) of its 1 s time constant = 51.3 ms."""
        r = bm.run(self.case(iq=0, duration=.3, more={'faults': [{'t': .1, 'type': 'enc_drop'}]}))
        self.assertAlmostEqual(r['disabled_t'] - .1, -math.log(.95), delta=.002)

    def test_frozen_encoder_is_not_noticed(self):
        """Negative result kept: a sensor that repeats one valid word raises no error."""
        r = bm.run(self.case(iq=1, duration=.3, more={'faults': [{'t': .1, 'type': 'enc_freeze'}]}))
        self.assertIsNone(r['disabled_t'])
        self.assertEqual(r['tele_fault'], 0)

    def test_overvoltage(self):
        """Trip is at 1.07 * 56 V = 59.9 V; one control step of overshoot is allowed."""
        r = bm.run(self.case(iq=-18, speed=192, duration=.2, more={'bus': {'refuse_regen': 1}}))
        self.assertIsNotNone(r['disabled_t'])
        self.assertGreater(r['vbus_max'], 1.07 * 56)
        self.assertLess(r['vbus_max'], 62)

    def test_shipped_defaults_trip_on_a_turning_motor(self):
        """Found here: feed-forward is off by default, so arming at 96 rad/s with a 16 uH motor overshoots the
        current limit. The back-EMF feed-forward switch fixes it."""
        r = bm.run(self.case(iq=0, speed=96, duration=.05, more={'options': {'bEMF_FF_enable': 0}}))
        self.assertIsNotNone(r['disabled_t'])
        self.assertGreater(r['i_peak_a'], 60)
        r = bm.run(self.case(iq=0, speed=96, duration=.05))
        self.assertIsNone(r['disabled_t'])
        self.assertLess(r['i_peak_a'], 5)

    def test_shipped_regeneration_limit(self):
        """-10 mA default: any braking disarms the drive."""
        r = bm.run(self.case(iq=-1.2, speed=20, duration=.1, more={'options': {'dc_max_negative_current_a': -.01}}))
        self.assertIsNotNone(r['disabled_t'])

    def test_unsupported_commands_are_refused(self):
        for q in ({'mode': 'current', 'id_a': 1}, {'mode': 'impedance', 'kp_nm_rad': 1, 'kd_nm_s_rad': 0}):
            r = bm.run(self.case(duration=.02, more={'commands': [{'t': 0, **q}]}))
            self.assertGreater(r['commands_rejected'], 0, q)

    def test_bad_amplifier_gain_refused(self):
        r = bm.run(self.case(iq=0, duration=.01, more={'board': {'csa_gain': 50}}))
        self.assertFalse(r.ok)

    def test_small_request_waits_for_the_integrator(self):
        """Found here: 5 mA takes tens to hundreds of ms to appear, longer with more dead time. Hand formula in characterise.wait."""
        for k, v in ch.wait(A).items():
            self.assertAlmostEqual(v['half_current_after_s'], v['hand_s'], delta=.3 * v['hand_s'] + .01, msg=k)


if __name__ == '__main__':
    unittest.main()
