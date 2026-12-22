"""Pinned Revision E current controller through the bench ABI. SPDX-License-Identifier: MIT"""
import subprocess as sp
import unittest
from bench import bm

PIN = 'b4a964611aa18faf94900b588df1fafdd03a2535'


def so(motor):
    return 'reve_small' if motor == 'P' else 'reve_heavy'


class RevE(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bm.build()
        sp.run(['python3', str(bm.TOP / 'adapters/reve/build.py')], check=True, stdout=sp.DEVNULL)

    def test_headers_are_the_pinned_blobs(self):
        for f in ('vector.h', 'observe.h', 'current.h', 'angle.h', 'track.h'):
            want = sp.check_output(['git', '-C', str(bm.TOP), 'rev-parse', f'{PIN}:reve/controller/{f}'], text=True)
            got = sp.check_output(['git', 'hash-object', '--no-filters', str(bm.TOP / 'build/reve' / f)], text=True)
            self.assertEqual(want, got, f)
        self.assertEqual(bm.run(bm.case('reve_heavy', 'H', iq=1, duration=.01))['source_commit'], PIN)

    def test_ideal_means_on_every_motor(self):
        for m in ('P', 'H', 'H-low', 'M83', 'mj5208'):
            for w in bm.MOTORS[m]['speeds'][:3]:
                x = bm.current(so(m), m, bm.MOTORS[m]['fine_a'], w, more={'sense': {'noise_codes': .6}})
                self.assertTrue(x['ok'] and x['mean_pass'], (m, w, x))

    def test_loop_shape(self):
        # Gain 2 pi 1100 L gives crossover 1100 Hz. Delay: 0.84 tick of data age + half a tick of hold = 67 us.
        b = bm.bandwidth('reve_heavy', 'H')
        self.assertAlmostEqual(b['crossover_hz'] / 1100, 1, delta=.07)
        self.assertAlmostEqual(b['phase_margin_deg'], 90 - 360 * b['crossover_hz'] * 67e-6, delta=2.5)

    def test_stops_latch(self):
        c = lambda **k: bm.case('reve_heavy', 'H', iq=5, speed=20, duration=.06, more=k)
        self.assertAlmostEqual(bm.run(c(faults=[{'t': .02, 'type': 'host_loss'}], config={'watchdog_s': .01}))['disabled_t'], .03, delta=.0012)
        r = bm.run(c(faults=[{'t': .02, 'type': 'enc_drop', 'until': .021}]))  # one missing word is terminal
        self.assertLess(r['disabled_t'], .0202)
        self.assertEqual(r['enabled_end'], 0)
        r = bm.run(c(faults=[{'t': .02, 'type': 'adc_stuck', 'ch': 0, 'value': 4095}]))
        self.assertLess(r['disabled_t'], .0202)

    def test_drift_hides_a_fine_request_in_dead_time(self):
        # Development unit 4, M83, 60 C, 400 ns dead time, 50 mA asked at rest. After 50 ms the loop
        # believes 36 mA and NO current flows; after 500 ms it believes 50 mA and 14 mA flows.
        more = bm.merge(bm.device('development', 4, 100), {'bridge': {'deadtime_s': 4e-7}, 'thermal': {'ambient_c': 60}, 'sense': {'cal_temp_c': 25}})
        a = bm.current('reve_heavy', 'M83', .05, 0, more=more)
        b = bm.current('reve_heavy', 'M83', .05, 0, settle=.5, more=more)
        self.assertLess(abs(a['iq']), 1e-6)
        self.assertGreater(a['tele_iq'], .03)
        self.assertGreater(b['tele_iq'], .045)
        self.assertLess(b['iq'], .02)

    def test_unsupported_modes_refused(self):
        for cmd in ({'mode': 'position'}, {'mode': 'impedance'}, {'mode': 'velocity'}, {'mode': 'current', 'id_a': 1}):
            r = bm.run(bm.case('reve_heavy', 'H', duration=.01, more={'commands': [{'t': 0, **cmd}], 'host_hz': 0}))
            self.assertEqual(r['commands_rejected'], 1)
            self.assertEqual(r['i_peak_a'], 0)

    def test_wrong_electronics_refused(self):
        r = bm.run(bm.case('reve_heavy', 'H', iq=1, duration=.01, more={'board': {'pwm_hz': 30000}}))
        self.assertTrue(r.err or r['refused_init'])


if __name__ == '__main__':
    unittest.main()
