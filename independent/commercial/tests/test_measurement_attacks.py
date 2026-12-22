"""Bench mistakes that once fooled the scorers. Each is a small recording with a known answer.

    bin/light python3 -B -m unittest tests.test_measurement_attacks      (from independent/commercial)

The first version of measurement/ gave a confident wrong verdict on most of these. Found by an outside review, 2026-12-21.
"""
import json, math, sys, tempfile, unittest
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from measurement import before, fmt, power, score as S, synth as Y

SLOW = ((1250, 20), (730, 20))


def said(test, q, n=3, **k): return {S.score(Y.MAKE[test](seed=s, **k))['verdicts'][q] for s in range(n)}


class Noise(unittest.TestCase):
    def test_real_noise_that_runs_past_the_band_is_not_subtracted(self):
        """30 mA from 10 to 240 Hz holds 30*sqrt(90/230) = 18.8 mA in the band. Version 1 reported about 6 mA and passed it."""
        for rates in (None, SLOW):
            self.assertEqual(said('noise', 'noise', broad=(240, .03), rates=rates), {'FAIL'}); r = S.score(Y.noise(broad=(240, .03), rates=rates))['numbers']
            self.assertAlmostEqual(math.sqrt(max(r['band_least_a'], 0)**2), .0188, delta=.0025); self.assertGreater(r['band_a'], .018)

    def test_mains_harmonics_do_not_hide_noise(self):
        """15 mA in the band plus 20 mA at 180 and 240 Hz. Version 1 reported 0 mA."""
        for rates in (None, SLOW): self.assertEqual(said('noise', 'noise', slow_a=.015, tones=((180, .02, 0), (240, .02, 1)), rates=rates), {'FAIL'})

    def test_a_harmless_fast_tone_does_not_fail_the_drive(self):
        """1,040 Hz folds to 40 Hz at 500 readings a second, but to 210 and 310 Hz at 1250 and 730."""
        self.assertEqual(said('noise', 'noise', tones=((1040, .02, 1),)), {'PASS'})
        self.assertNotIn('FAIL', said('noise', 'noise', tones=((1040, .02, 1),), rates=SLOW)); self.assertEqual(said('noise', 'noise', tones=((1040, .02, 1),), rates=((4100, 20), (2900, 20))), {'PASS'})

    def test_slow_reports_alone_cannot_pass_a_quiet_drive(self):
        """Folded noise of a quiet n1 is 0.039*sqrt(90/625) = 15 mA at 1,250 readings a second. That upper reading is over the limit, so it stays UNCLEAR."""
        self.assertEqual(said('noise', 'noise', rates=SLOW), {'UNCLEAR'})

    def test_two_rates_in_a_simple_ratio_are_refused(self): self.assertEqual(said('noise', 'noise', 1, rates=((1000, 20), (500, 20))), {'INVALID'})

    def test_slow_wander_and_zero_error_are_judged(self):
        """100 mA at 1 or 5 Hz and a 500 mA zero error all passed version 1. One coherent tone varies enough between runs to be FAIL only with two rates or fast long runs, so 'not PASS' is what is promised."""
        for f in (1, 5): self.assertNotIn('PASS', said('noise', 'drift', tones=((f, .1, 1),)))
        self.assertEqual(said('noise', 'drift', tones=((1, .1, 1),), rates=SLOW), {'FAIL'})
        self.assertEqual(said('noise', 'zero', offset_a=.5), {'FAIL'}); self.assertEqual(said('noise', 'zero'), {'PASS'}); self.assertEqual(said('noise', 'zero', centred=False), {'FAIL'})


class Touch(unittest.TestCase):
    def test_shaking_is_seen(self): self.assertEqual(said('touch', 'insensitive', shake=.2), {'FAIL'})
    def test_trials_lost_to_the_dose_are_seen(self): self.assertEqual(said('touch', 'insensitive', lose=.4), {'FAIL'})
    def test_nothing_changed_is_worthless_when_the_job_fails(self): self.assertEqual(said('touch', 'insensitive', good=.3), {'UNCLEAR'})

    def test_a_weak_drive_cannot_hide_behind_a_bad_cell(self):
        """0.030 N low on every trial, while the cell reads 1.9% high and drifts by 0.015 N. Version 1 passed 17 of 20."""
        self.assertEqual(said('touch', 'works', low=.03, good=1., scale=1.019, drift=.015), {'INVALID'}); self.assertEqual(said('touch', 'works', low=.03, good=1.), {'FAIL'})

    def test_a_good_drive_is_not_failed_by_a_bad_cell(self):
        self.assertEqual(said('touch', 'works', scale=1.018), {'INVALID'})           # 0.018 N of scale error against 0.005 allowed
        self.assertEqual(said('touch', 'works', drift=.03), {'PASS'})                # slow drift is removed by the zero before each pair


class Friction(unittest.TestCase):
    def test_a_wrong_level_mark_does_not_make_a_smooth_gear_rough(self):
        for d in (.05, .17): self.assertEqual(said('friction', 'hidden', left_nm=.008, tilt=d), {'FAIL'})
        self.assertAlmostEqual(S.score(Y.friction(left_nm=0., tilt=.05))['numbers']['level_offset_rad'], .05, delta=.01)

    def test_a_wandering_drive_is_not_a_rough_gear_if_its_drift_was_noted(self):
        self.assertEqual(said('friction', 'hidden', left_nm=.008, wander=.1, drift=.1), {'FAIL'}); self.assertEqual(said('friction', 'hidden', left_nm=.008, wander=.1), {'PASS'})      # the second is a known slip


class Latency(unittest.TestCase):
    def test_rare_long_stalls_fail(self):
        r = S.score(Y.latency(late=0., stalls=1 / 60, stall_s=1.8)); self.assertEqual(r['verdicts']['fast'], 'FAIL'); self.assertAlmostEqual(r['numbers']['longest_stall_s'], 1.8, delta=.03)

    def test_lost_answers_count_until_the_next_one(self):
        r = Y.latency(late=0.); k = np.flatnonzero(r.col['kind'] == 'command')[500:510]; r.col['seen_s'][k] = r.col['i_seen_a'][k] = math.nan; r = S.score(r)
        self.assertAlmostEqual(r['numbers']['longest_stall_s'], .2, delta=.005); self.assertEqual(r['verdicts']['fast'], 'FAIL')

    def test_a_slow_force_sensor_fails_even_when_commands_are_fast(self):
        r = S.score(Y.latency(slow_touch=.2)); self.assertEqual(r['verdicts'], {'fast': 'PASS', 'reaction': 'FAIL'})

    def test_no_touches_is_not_a_pass(self): self.assertEqual(said('latency', 'reaction', 1, touches=0), {'UNCLEAR'})


class Stopping(unittest.TestCase):
    def test_long_run_on_fails_even_when_the_formula_holds(self):
        """1 W from 2.2 mF runs on for 126 ms by hand. Version 1 passed it because the formula agreed."""
        r = S.score(Y.cut(P=1., each=3)); self.assertEqual((r['verdicts']['stops'], r['verdicts']['capacitor_model']), ('FAIL', 'PASS')); self.assertAlmostEqual(r['numbers']['run_on_s'], .126, delta=.012)

    def test_torque_that_outlives_the_voltage_is_seen(self): self.assertEqual(said('cut', 'stops', still_on_s=.02), {'FAIL'})

    def test_load_is_measured_and_a_typed_figure_is_ignored(self):
        for p in (4., 8., 12.):
            r = Y.cut(P=p); r.head['load_w'] = 6; x = S.score(r); self.assertAlmostEqual(x['numbers']['load_w'], p, delta=.08 * p); self.assertEqual(x['verdicts']['capacitor_model'], 'PASS')

    def test_frozen_processor(self):
        self.assertEqual(said('freeze', 'frozen'), {'PASS'}); self.assertEqual(said('freeze', 'frozen', frozen_delay=1.), {'FAIL'}); self.assertEqual(said('freeze', 'reset', frozen_delay=1.), {'PASS'})
        self.assertEqual(said('freeze', 'frozen', halted_by='none'), {'UNCLEAR'})


class Looks(unittest.TestCase):
    def test_two_looks_keep_the_promise_and_ten_would_not(self):
        """Exact sums for a drive exactly on the touch limit."""
        self.assertLess(power.two_looks(40, .75, 2), .05)
        g = np.random.default_rng(1); wrong = 0; A = S.A; S.A = .05                  # version 1: 5% at every look, no limit on looks
        try:
            need = {n: min(k for k in range(n + 1) if S.share(k, n)[0] >= .75) for n in range(30, 301, 30)}
            for _ in range(1000): k = np.cumsum(g.binomial(30, .75, 10)); wrong += any(k[i] >= need[30 * (i + 1)] for i in range(10))
        finally: S.A = A
        self.assertGreater(wrong / 1000, .10)

    def test_the_log_refuses_a_third_look_and_a_swapped_first_look(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d); log = d / 'log'
            def go(name, seed, **note):
                r = Y.heat(seed=seed); r.head.update(synthetic='no', **note); fmt.write(r, d / name); return S.attempt(d / name, S.score(fmt.read(d / name)), log), S.hashlib.sha256((d / name).read_bytes()).hexdigest()
            a, sha = go('a', 1); self.assertNotIn('INVALID', a['verdicts'].values()); self.assertEqual(go('a', 1)[0]['verdicts'], a['verdicts'])      # scoring the same file again is no new look
            self.assertIn('INVALID', go('b', 2)[0]['verdicts'].values()); self.assertIn('INVALID', go('c', 3, look=2, first_look_sha256='0' * 64)[0]['verdicts'].values())
            self.assertNotIn('INVALID', go('d', 4, look=2, first_look_sha256=sha)[0]['verdicts'].values()); self.assertIn('INVALID', go('e', 5, look=2, first_look_sha256=sha)[0]['verdicts'].values())
            self.assertEqual(len(log.read_text().splitlines()), 5)


class BeforePower(unittest.TestCase):
    ARM = dict(supply_v=24, supply_a=.5, drive_limit_a=1.5, r_ohm=.047, kt_nm_a=.0273, gear=9, arm_m=.3, bus_c_f=.0022, safe_v=30, motion_j=.1, max_force_n=5)

    def test_half_an_ampere_is_not_gentle(self):
        """24 V x 0.5 A = 12 W. sqrt(12/(1.5*0.047)) = 13.0 A in the motor, 3.2 N.m after 9:1 and 10.7 N at 0.3 m. At 5 A: 41 A and 34 N."""
        r = before.danger(**self.ARM); self.assertEqual(r['stop'], []); self.assertAlmostEqual(r['supply_alone_allows_a'], 13.05, delta=.05); self.assertAlmostEqual(r['supply_alone_allows_n'], 10.7, delta=.1)
        self.assertAlmostEqual(before.danger(**{**self.ARM, 'supply_a': 5})['supply_alone_allows_n'], 33.8, delta=.3)

    def test_it_says_stop(self):
        self.assertAlmostEqual(before.danger(**self.ARM)['energy_room_j'], .3564, places=4)
        for k in (dict(drive_limit_a=13), dict(motion_j=.4), dict(safe_v=60), dict(supply_v=48)): self.assertTrue(before.danger(**{**self.ARM, **k})['stop'], k)
        self.assertTrue(before.danger(supply_v=24)['stop'])


if __name__ == '__main__': unittest.main()
