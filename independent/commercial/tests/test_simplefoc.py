"""SimpleFOC v2.4.0 adapter: hand calculations, known failures, and vendor tree unchanged. SPDX-License-Identifier: MIT
run from the repository root:  independent/commercial/bin/light python3 -m unittest independent.commercial.tests.test_simplefoc
Covers the library on a simulated B-G431B-ESC1. Does NOT cover the board's real timing or amplifiers."""
import math, subprocess, sys, unittest
from pathlib import Path
TOP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(TOP), str(TOP / 'adapters' / 'odrive')]
from bench import bm
import characterise as ch

A = 'simplefoc'
READY = bool(list((TOP / 'build').glob('*/libsimplefoc.so')))


@unittest.skipUnless(READY, 'build first: bin/light adapters/simplefoc/build.sh')
class SimpleFOC(unittest.TestCase):
    def case(self, m='P', **k):
        more = k.pop('more', None)
        return bm.case(ch.LIB[A], m, more=ch.base(A, m, more), **k)

    def test_vendor_tree_unchanged(self):
        g = ['git', '-C', str(TOP / 'vendor/Arduino-FOC')]
        self.assertEqual(subprocess.run(g + ['rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip(), 'b3d8f3931342ae68a980d0140e24b9048eba098b')
        self.assertEqual(subprocess.run(g + ['status', '--porcelain'], capture_output=True, text=True).stdout, '')

    def test_vendor_tuning_rule(self):
        """P = 2 pi f L, I = 2 pi f R, filter 1/(2 pi 5 f)."""
        r, p = ch.probed(A, self.case(iq=0, duration=.02, more={'config': {'current_bw_hz': 500}}))
        w = 2 * math.pi * 500
        self.assertAlmostEqual(p['p'] / (w * 900e-6), 1, places=5)
        self.assertAlmostEqual(p['i'] / (w * .365), 1, places=5)
        self.assertAlmostEqual(p['tf'] * 5 * w, 1, places=5)
        self.assertAlmostEqual(p['loop_us'], 100, delta=2)

    def test_current_sign_and_size(self):
        """Within one converter step: 3.3/4096/(3 mohm*64/7) = 29.4 mA."""
        for iq in (1., -1.):
            for w in (0, 20):
                r = bm.run(self.case(iq=iq, speed=w, duration=.12, more={'windows': [{'t0': .06, 't1': .12}]}))
                self.assertLess(abs(r.win()['iq'] - iq), 3.3 / 4096 / (.003 * 64 / 7))
                self.assertAlmostEqual(r.win()['torque'], .02 * r.win()['iq'], places=4)

    def test_phase_margin_is_the_delay(self):
        """10 kHz loop on 25 kHz PWM. Encoder read 33 us, so the newest current sample is 33 or 13 us old (mean 23);
        compute 40 us; the duty waits 7 or 27 us for the next period (mean 17); it is held 100 us (mean 50)."""
        r = bm.bandwidth(ch.LIB[A], 'P', bias=1, more=ch.base(A, 'P', {'config': {'current_bw_hz': 750}}))
        fc = r['crossover_hz']
        hand = 90 - 360 * fc * 130e-6 - math.degrees(math.atan(fc / (5 * 750)))
        self.assertAlmostEqual(r['phase_margin_deg'], hand, delta=4)

    def test_slower_loop_costs_margin(self):
        a, b = (bm.bandwidth(ch.LIB[A], 'P', bias=1, more=ch.base(A, 'P', {'config': {'current_bw_hz': 500}, 'options': {'loop_hz': h}}))['phase_margin_deg'] for h in (10000, 5000))
        self.assertGreater(a, b + 3)

    def test_stiffness(self):
        for k, v in ch.hold(A).items():
            self.assertAlmostEqual(v['got_nm_rad'] / v['asked_nm_rad'], 1, delta=.02, msg=k)

    def test_no_timeout_and_no_fault(self):
        """Negative results kept: a silent host, a dead encoder and an unloaded bus never stop this library."""
        for f in ({'type': 'host_loss'}, {'type': 'enc_drop'}):
            r = bm.run(self.case(iq=.5, duration=.5, more={'faults': [{'t': .1, **f}], 'windows': [{'t0': .4, 't1': .5}]}))
            self.assertIsNone(r['disabled_t'])
            self.assertEqual(r['tele_fault'], 0)
        r = bm.run(self.case('mj5208', iq=-9, speed=192, duration=.3, more={'motor': {'flux_half_a': 0}, 'bus': {'refuse_regen': 1}}))
        self.assertIsNone(r['disabled_t'])
        self.assertGreater(r['vbus_max'], 40)

    def test_one_inductance_breaks_the_d_axis(self):
        """Found here: BLDCMotor(pp, R, KV, Lq) leaves Ld at the NOT_SET marker (-12345) and tuneCurrentController
        multiplies it into the d gain. The fallback that copies Lq is skipped because Lq is set."""
        r = bm.run(self.case(iq=.5, duration=.1, more={'options': {'omit_ld': 1}, 'windows': [{'t0': .05, 't1': .1}]}))
        self.assertGreater(abs(r.win()['id']), 20)
        r = bm.run(self.case(iq=.5, duration=.1, more={'windows': [{'t0': .05, 't1': .1}]}))
        self.assertLess(abs(r.win()['id']), .03)

    def test_uninitialised_feedforward(self):
        """Found here: feed_forward_current is never initialised, so a motor object that is not a global runs away.
        Memory filled with 0x41 is 12.08 as a float: that many amperes are added to every q request."""
        r = bm.run(self.case(iq=.5, duration=.1, more={'options': {'dirty_memory': 1}, 'windows': [{'t0': .05, 't1': .1}]}))
        self.assertGreater(r.win()['iq'], 10)

    def test_self_measured_resistance(self):
        """With no dead time the library's 1.5 correction and factor 2 give 2/1.5 = 4/3 of the phase resistance.
        Its own current tuning then uses that number as if it were the phase value."""
        R = .365
        c = self.case(duration=20, more={'bridge': {'deadtime_s': 0}, 'config': {'watchdog_s': 0}, 'options': {'run_characterise': 1, 'align_voltage_v': 2 * R}, 'host_hz': 100})
        r, p = ch.probed(A, c)
        self.assertEqual(p['char_rc'], 0)
        self.assertAlmostEqual(p['r'] / R, 4 / 3, delta=.03)

    def test_bandwidth_check_is_skipped_during_setup(self):
        """The library refuses more than half the loop rate, but only once loopFOC() has been timed."""
        r, p = ch.probed(A, self.case(iq=0, duration=.02, more={'options': {'current_bw_hz': 6000}}))
        self.assertEqual(p['tune_rc'], 0)

    def test_small_request_waits_for_the_integrator(self):
        """Found here: 5 mA takes tens to hundreds of ms to appear, longer with more dead time. Hand formula in characterise.wait."""
        for k, v in ch.wait(A).items():
            self.assertAlmostEqual(v['half_current_after_s'], v['hand_s'], delta=.3 * v['hand_s'] + .01, msg=k)


if __name__ == '__main__':
    unittest.main()
