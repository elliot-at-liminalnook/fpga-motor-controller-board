"""Checks for the claims ledger. Hand values are written out as numbers.

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_claims
"""
import csv
import math
import pathlib
import re
import unittest

from independent.commercial.studies.claims import claims as c

HERE = pathlib.Path(__file__).resolve().parents[1]
VENDOR = HERE / 'vendor'


class Arithmetic(unittest.TestCase):
    def test_project_numbers(self):
        rows = c.checks()
        self.assertGreaterEqual(len(rows), 8)
        for name, unit, quoted, ours, tol, source in rows:
            with self.subTest(name):
                self.assertLessEqual(abs(ours - quoted), tol * abs(quoted) + 1e-12)

    def test_planted_errors_are_caught(self):
        """The tolerances must be tight enough to see plausible mistakes."""
        self.assertGreater(abs(c.count_mA(.0005, 50) / 48.83 - 1), .3)      # divider forgotten
        # Output power used where the project charges motor-side power.
        wrong = c.joint_torque(60, c.H) * 12 + 1.5 * .039 * 3600
        self.assertAlmostEqual(wrong, 625.32, places=2)
        self.assertGreater(abs(wrong / 671.4 - 1), .002)
        # Adapter charged once instead of once per motor.
        self.assertGreater(abs(c.cost(9913, 11591, 158.41, axes=1)['tie_adapter'] / 88.49 - 1), 1)

    def test_can_frame_by_hand(self):
        # 24 B. slow 36+13+8 stuff = 57 us. fast 197 + 50 stuff + 25 CRC + 7 fixed = 279 bits.
        self.assertAlmostEqual(c.canfd_us(24), 57 + 279 / 5)
        # 20 B. fast 165 + 42 + 25 + 7 = 239 bits.
        self.assertAlmostEqual(c.canfd_us(20), 57 + 239 / 5)

    def test_break_even_is_first_crossing(self):
        rows = [dict(robots=str(n), custom_USD='0', buy_USD='10') for n in (1, 9, 10, 11)]
        self.assertEqual(c.recovery(rows, 100), 10)
        self.assertIsNone(c.recovery(rows, 1000))

    def test_adapter_carries_the_whole_saving(self):
        d = c.cost(9912.8523, 11590.91, 158.40991)
        self.assertLess(d['saving'], d['adapters'] / 2)
        # 1,678.06 - 24 * (158.41 - 50) = -923.78, and nothing is left at the tie.
        self.assertAlmostEqual(c.saving_at(50), -923.78, places=1)
        self.assertAlmostEqual(c.saving_at(d['tie_adapter']), 0)

    def test_raw_recount(self):
        self.assertEqual(c.recount(), dict(
            force_combinations=36, force_models=7, force_failed=7,
            force_verdict_changed=0, lifts=48, lift_verdict_changed=0,
            winding_cases=252, winding_over_72=1))

    def test_finger_job_recount(self):
        """The all-seven column, not only the 1 gf column, decides the sensor claim."""
        self.assertEqual(c.finger_jobs(), {
            'full': (105, 104), '2k': (101, 98), '1k': (99, 84),
            '12bit': (107, 104), '10bit': (110, 104), 'quad': (27, 14)})

    def test_torque_recount(self):
        self.assertEqual(c.torque_tests(), dict(
            before1=(821, 1008), rapid1=(704, 1008), late_full=(765, 1008), fast_full=(958, 1008)))
        # The note's hardest condition: a hot motor failed every fast trial.
        self.assertEqual(c.torque_tests(('hot',))['fast_full'], (0, 48))
        # Planted error: dropping one motion must not reproduce the total.
        self.assertNotEqual(c.torque_tests(c.MOTIONS[:-1])['fast_full'], (958, 1008))

    def test_gear_recount(self):
        self.assertEqual(c.first_gear('nominal', .2), 8.75)
        self.assertEqual(c.first_gear('combined', .2), 11.25)
        self.assertEqual(c.first_gear('combined', 2), 14)


class Needs(unittest.TestCase):
    def test_force_to_current(self):
        # 0.1 N * 35 mm / 0.14 N m/A = 25 mA
        self.assertAlmostEqual(c.amps_for_force(.1), .025)

    def test_sine_delay_against_time_samples(self):
        t = c.sine_delay_ms(.1, .025, 5) / 1e3
        n, w = 10000, 2 * math.pi * 5
        e = [.1 * (math.sin(w * k * .2 / n) - math.sin(w * (k * .2 / n - t))) for k in range(n)]
        self.assertAlmostEqual(math.sqrt(sum(x * x for x in e) / n), .025, places=6)

    def test_sine_bandwidth_against_phasor(self):
        f = c.sine_bandwidth_hz(.1, .025, 5)
        self.assertAlmostEqual(.1 * abs(1 - 1 / (1 + 5j / f)) / math.sqrt(2), .025)

    def test_balance_against_closed_form(self):
        _, x = c.balance(.3, 0)
        self.assertAlmostEqual(x, c.balance_exact(.3), delta=.003)
        fine = c.balance(.3, 20, dt=2.5e-5)[1]
        self.assertAlmostEqual(c.balance(.3, 20)[1], fine, delta=.01)

    def test_balance_delay_ceiling(self):
        """50 ms passes the screen. Past sqrt(2)/p no such controller holds."""
        self.assertLess(abs(c.balance(.3, 50)[1]), 2)
        self.assertGreater(c.balance(.3, 300, stop=6)[0], 1000)

    def test_contact_and_slide(self):
        self.assertAlmostEqual(c.contact_ms(5, 25000, .12), 5 / 3)
        self.assertAlmostEqual(c.slide_ms(.5 * c.G, 1), 1000)


class Sources(unittest.TestCase):
    def test_quotes_exist_at_the_pin(self):
        with open(HERE / 'studies/claims/quotes.csv', newline='') as f:
            rows = list(csv.DictReader(f))
        full = {pin[:7]: pin for pin in (c.PIN, c.NEWER)}
        text = {k: c.pinned(k[1], full[k[0]]) for k in {(r['commit'], r['path']) for r in rows}}
        for r in rows:
            with self.subTest(r['needle']):
                self.assertIn(r['needle'], text[r['commit'], r['path']])

    @unittest.skipUnless((VENDOR / 'moteus').is_dir() and (VENDOR / 'bldc').is_dir()
                         and (VENDOR / 'ODrive').is_dir(), 'pinned vendor sources absent')
    def test_vendor_constants(self):
        for path, pattern in (
                ('moteus/fw/bldc_servo_structs.h', r'family == 2 \? 0\.002f'),
                ('moteus/fw/bldc_servo_structs.h', r'family == 3 \? 15000'),
                ('moteus/fw/bldc_servo_structs.h', r'default_timeout_s = 0\.1f'),
                ('moteus/fw/bldc_servo_control.h',   # only these two modes time out
                 r'mode == kPosition \|\| self\(\)\.status_\.mode == kStayWithinBounds\) &&\s+'
                 r'!std::isnan\(self\(\)\.status_\.timeout_s\)'),
                ('moteus/fw/bldc_servo_control.h', r'pwm_rate_hz > 30000\) \? 2 : 1'),
                ('moteus/docs/reference/hardware.md', r'moteus-x1 \| 10V \| 24V \| 54V'),
                ('moteus/docs/reference/hardware.md', r'moteus-c1 \| 10V \| 24V \| 51V'),
                ('ODrive/Firmware/Board/v3/Inc/board.h', r'AXIS_COUNT \(2\)'),
                ('moteus/fw/drv8323.h', r'csa_gain = 20;'),
                ('moteus/lib/python/moteus/moteus_tool.py', r"cal-bw-hz'[^)]*default=200\.0"),
                ('moteus/lib/python/moteus/moteus_tool.py', r'control_rate_hz / 30'),
                ('bldc/hwconf/trampa/vesc6/hw_60_core.h', r'MCCONF_FOC_F_ZV\s+30000\.0'),
                ('bldc/motor/mcpwm_foc.c', r'CounterMode_CenterAligned1'),
                ('ODrive/Firmware/Board/v3/Inc/main.h', r'TIM_1_8_RCR 2'),
                ('ODrive/Firmware/MotorControl/motor.hpp', r'current_control_bandwidth = 1000\.0f')):
            with self.subTest(pattern):
                self.assertTrue(re.search(pattern, (VENDOR / path).read_text(errors='replace'), re.S))


class TorqueBasis(unittest.TestCase):
    def test_output_and_calculated_torque(self):
        """0.0924 A x 0.08 N.m/A x 8 = 0.0591 N.m before losses, x 0.9 = 0.0532 N.m at the output."""
        self.assertAlmostEqual(.0924 * .08 * 8, .0591, places=4)
        self.assertAlmostEqual(c.joint_torque(.0924, c.H), .0532, places=4)


class Document(unittest.TestCase):
    """Claims found wrong on 2026-12-21 must not come back."""
    TEXT = ' '.join((HERE.parents[1] / 'docs/independent-commercial/CLAIMS.md').read_text().split())

    def test_withdrawn_claims_are_gone(self):
        for wrong in ('2,124', 'No task test exists', 'Both can sit outside a bought drive',
                      'a custom controller wins and a bought one loses',
                      'A few milliseconds is enough', 'a gearing choice decides it',
                      'motors passed a 0.75 A', 'moteus stops after 0.1 s',
                      'about 18 µs', 'and it is unexplained', 'friction removed, unexplained'):
            with self.subTest(wrong):
                self.assertNotIn(wrong, self.TEXT)

    def test_corrections_are_present(self):
        jobs, torque = c.finger_jobs(), c.torque_tests()
        for right in (f"{torque['fast_full'][0]} of 1,008", f"{torque['rapid1'][0]}",
                      f"{jobs['1k'][1]} against {jobs['full'][1]}",
                      f"{c.first_gear('combined', .2):g}:1", f"{c.first_gear('combined', 2):g}:1",
                      '133.42 mm', '1.96 mm', '0.312 gf', '92 of 98', '73.20 A', '76.86 A',
                      '21,416 of 21,876', 'about $88', 'Nine cells', '107 ms', '7.30 gf',
                      'equal cooling it is 120', '0.059 N·m', 'about 15 µs, or 61 µs'):
            with self.subTest(right):
                self.assertIn(right, self.TEXT)


if __name__ == '__main__':
    unittest.main()
