"""The one firmware image with all our additions: nothing clashes, each rule acts, the healthy image is like the maker's, both levels agree. SPDX-License-Identifier: MIT
VENDOR CODE EXECUTED with our patches; everything around it is OUR SIMULATION, one nominal machine. Nothing here shows what real hardware does. About 45 s."""
import json, math, unittest
from pathlib import Path
from independent.commercial.joint.image import build, chip, hot, level1, levels, prepare, settings
R = Path(build.__file__).resolve().parent / 'results'; read = lambda n: json.loads((R / f'{n}.json').read_text())
SAMPLE = .25                                         # ms between two trace samples: a moment read from a trace may be this much late
NEEDS = all(level1.library(b).exists() for b in ('x1', 'n1')) and chip.IMAGES['joint'].exists()


def by(level, image, job, fault=None): return next(r for r in read('levels')['rows'] if (r['level'], r['image'], r['job'], r['fault']) == (level, image, job, fault))
def pair(a, b): return next(c for c in read('levels')['compared'] if c['of'] == [*a] and c['against'] == [*b])


class Stored(unittest.TestCase):
    """The numbers our report quotes."""
    def test_nothing_clashes(self):
        b = read('build'); c = b['clashes']; self.assertFalse(c['fault_numbers_twice'] or c['registers_twice']['write'] or c['registers_twice']['read']); self.assertLessEqual(len(c['settings_groups']), 16)      # the maker's library holds 16
        self.assertEqual(b['chip']['control_interrupt_reaches_bank2'], []); self.assertGreater(b['chip']['fast_memory_left'], 1000)
        self.assertFalse([p for p in b['order'] if 'oversampl' in p or 'selfcheck' in p])

    @unittest.skipUnless(NEEDS, 'joint image not built')
    def test_the_programs_are_the_ones_measured(self):
        b = read('build'); sha = build._module(build.S / 'faultwire/build.py', 'faultwire_build').sha; self.assertEqual(sha(chip.IMAGES['joint']), b['chip']['sha256'])
        for n in ('x1', 'n1'): self.assertEqual(sha(level1.library(n)), b['host'][n])

    def test_a_control_step_fits(self):
        """By hand: 170 MHz / 20 kHz = 8500 clock cycles for one step."""
        rows = {(r['image'], r['board'], r['pwm_hz']): r for r in read('timing')['rows']}
        for (i, b, hz), r in rows.items(): self.assertAlmostEqual(r['period'], 170e6 / hz, delta=2); self.assertLess(r['longest'], .92 * r['period'], (i, b, hz))
        x = rows['joint', 'x1', 20000]; self.assertLess(x['longest'], .65 * 8500); self.assertTrue(x['all_modes_reached']); self.assertLess(x['longest'] - rows['stock', 'x1', 20000]['longest'], 1300)
        for j in levels.WHEN: self.assertLess(by(0, 'joint', j)['cycles']['longest'], .65 * 8500); self.assertEqual(by(0, 'joint', j)['cycles']['period'], 8500)

    def test_the_known_false_trip(self):
        """KNOWN WEAKNESS, kept here so that nobody forgets it: with limits chosen for the heavy joint, the voltage rule stops the maker's small HEALTHY motor in field weakening at 15 kHz."""
        r = next(r for r in read('timing')['rows'] if (r['image'], r['board'], r['pwm_hz']) == ('joint', 'x1', 15000)); self.assertIn(75, r['faults']); self.assertFalse(r['all_modes_reached'])

    def test_healthy_is_like_the_makers(self):
        """Same level, same motion: the hand and current are equal at level 1. At level 0 the longer program shifts moments by microseconds: hand within 1 mm, current over 5 ms within 5 A, its mean within 0.1 A. No fault.
        These limits were set after seeing the numbers, and are close to how far the two levels differ from each other."""
        for j in levels.WHEN:
            for l in (0, 1): c = pair((l, 'joint', j, None), (l, 'stock', j, None)); self.assertLessEqual(c['hand_mm'], (1, 0)[l]); self.assertLessEqual(c['current_a'], (5, 0)[l]); self.assertLessEqual(c['mean_current_a'], (.1, 0)[l]); self.assertEqual((by(l, 'joint', j)['said'], by(l, 'stock', j)['said']), (0, 0))

    def test_the_levels_agree(self):
        """Three motions, and every fault that is no race: hand within 2 mm, current over 5 ms within 4 A, transistors off within one sample of each other."""
        for j in levels.WHEN: c = pair((0, 'joint', j, None), (1, 'joint', j, None)); self.assertLess(c['hand_mm'], 2); self.assertLess(c['current_a'], 4)
        for f, j in (('program frozen', 'short'), ('program frozen', 'lower'), ('main loop stuck', 'short'), ('stop wire breaks', 'short'), ('orders without permission', 'short'), ('robot computer silent', 'short'), ('robot computer silent', 'lower'), ('full voltage', 'short'), ('weak voltage, wrong way', 'short')):
            a, b = by(0, 'joint', j, f), by(1, 'joint', j, f); self.assertAlmostEqual(a['off_ms'], b['off_ms'], delta=SAMPLE + .01, msg=f); self.assertEqual(a['said'], b['said'], f); c = pair((0, 'joint', j, f), (1, 'joint', j, f)); self.assertLess(c['hand_mm'], 2, f); self.assertLess(c['current_a'], 4, f)

    def test_the_chip_alone(self):
        """No board, joint clamped, all rules on: only the drive can have acted. By hand: guard .2 ms and a step; stop wire 2 steps; main loop 30 ms, restart at 150 ms; permission 18 to 20 ms; voltage 2 steps, or filter .3 ms and 2 steps for a weak one."""
        z = [r for r in read('levels')['alone'] if r['level'] == 0]; f = lambda k, **w: next(r for r in z if r['kind'] == k and all(r[a] == b for a, b in w.items())); near = lambda r, lo, hi: (self.assertGreaterEqual(r['off_ms'], lo - .051, r), self.assertLessEqual(r['off_ms'], hi + .051, r))
        r = f('hang'); near(r, 0, .25); self.assertEqual(r['said'][0], 63); r = f('masked'); near(r, .15, .25); self.assertEqual(r['said'][0], 63); near(f('stop_wire'), .05, .15); near(f('main_stuck', permit_ms=20), 18, 20); near(f('no_permission'), 18, 20)
        r = f('main_stuck', permit_ms=60000); near(r, 29, 31); self.assertEqual(r['said'][0], 63); self.assertGreater(r['said'][1], 150); near(f('wrong_volts', value=1.), .05, .15); near(f('wrong_volts', value=-.12), .05, .6)
        near(f('reads', value=2048 + 1520), .05, .15); self.assertGreater(f('reads', value=2048 + 1460)['off_ms'], 1); self.assertEqual([f(k, **w)['said'][0] for k, w in (('stop_wire', {}), ('no_permission', {}), ('wrong_volts', dict(value=1.)), ('wrong_volts', dict(value=-.12)), ('reads', dict(value=3568)))], [66, 67, 75, 75, 68])
        for r in read('levels')['alone']:                                                                # the levels against each other: .3 ms where a rule decides
            if r['level'] == 1 and r['value'] != 3508: o = f(r['kind'], value=r['value'], permit_ms=r['permit_ms']); self.assertAlmostEqual(o['off_ms'], r['off_ms'], delta=.3, msg=r)

    def test_every_rule_acted_on_the_chip_image(self):
        for f, (_, _, _, changed, _, want) in levels.FAULTS.items():
            r = by(0, 'joint', 'short', f); self.assertIsNotNone(r['off_ms'], f)
            if 'main loop' in f or 'silent' in f: self.assertEqual(r['said'], 0, f)                      # it cannot answer, or nobody asks
            elif want: self.assertIn(r['said'], want if isinstance(want, tuple) else (want,), f)
        self.assertEqual(by(0, 'joint', 'short', 'current limit lost, wild order')['said'], 68)          # the only case where the current check speaks first with every rule on


@unittest.skipUnless(NEEDS, 'joint image not built')
class Live(unittest.TestCase):
    def off(self, fault, low, high, level=1, **k):
        r, _ = levels.one(level, 'joint', 'short', fault, **k); self.assertIsNotNone(r['off_ms'], fault); self.assertGreaterEqual(r['off_ms'], low - 1e-6, fault); self.assertLessEqual(r['off_ms'], high + SAMPLE + 1e-6, fault); return r

    def test_moments_by_hand(self):
        """Control step .05 ms. Frozen: guard .2 ms after the last sign of life. Stop wire: two steps. Full voltage: two steps, filter .3 ms. An order every 2 ms carries 20 ms of permission, so between 18 and 20 ms are left.
        A stuck main loop renews no permission."""
        self.off('program frozen', .15, .25); self.off('stop wire breaks', .05, .15); self.off('full voltage', .05, .4); self.off('orders without permission', 18, 20); self.off('robot computer silent', 18, 20)
        self.off('main loop stuck', 18, 20)

    def test_the_chip_image_live(self):
        a = self.off('program frozen', .15, .25, 0); self.assertLess(a['cycles']['longest'], 8500); r, _ = levels.one(0, 'joint', 'short'); self.assertEqual((r['said'], r['stopped_ms']), (0, None)); self.assertLess(r['missed_plan_mm'], 8)

    def test_main_loop_rule_with_nobody_else(self):
        """Met 2026-12-22: in the rig the board opens the stop wire at 29 ms, before the drive's own 30 ms are over, so the rig proves nothing about this rule. Here the drive is alone, with a permission that never ends."""
        r = levels.alone(1, 'main_stuck', permit_ms=60000); self.assertEqual(r['inside'], 64); self.assertAlmostEqual(r['off_ms'], 30, delta=1.1)

    def test_current_check_limit_by_hand(self):
        """2 x 60 A, and one code is 3.3 V / 4096 / 20 / .5 mohm = .0806 A (vendor fw, x1): 1489 codes. 1520 above the middle must stop the motor in two steps.
        1460 must not; the wrong reading then drives the other phases up until they pass the limit, later."""
        a, b = (levels.alone(1, 'reads', 2048 + c, change=levels.NO_VOLTS) for c in (1460, 1520)); self.assertEqual(b['inside'], 68); self.assertLessEqual(b['off_ms'], .2); self.assertGreater(a['off_ms'], 1)

    def test_a_rule_that_is_off_does_not_act(self):
        """So that the tests above can fail."""
        r, _ = levels.one(1, 'joint', 'short', 'weak voltage, wrong way', change={'ext_asked.error_V': 0., 'ext_asked.error_A': 0.}); self.assertNotIn(r['said'], (74, 75)); self.assertGreater(r['off_ms'], 1)
        r, _ = levels.one(1, 'joint', 'short', 'orders without permission', change={'ext_reflex.require_lease': 0}); self.assertEqual((r['said'], r['off_ms']), (0, None))

    def test_a_stop_pin_with_another_job_keeps_the_motor_off(self):
        """Met 2026-12-22: aux1.pins.3.mode not set to 0 gave fault 66 from the start. That is right, and must stay so."""
        m = hot.data.heavy(); d = level1.drive(m, pins_free=False)
        try:
            d.place(0., 0.); from independent.commercial.joint.parts import DriveIn
            for k in range(200): d.command(k * 5e-5, dict(mode='position', pos_rad=0.)) if k % 40 == 0 else None; o = d.advance((k + 1) * 5e-5, DriveIn(q=0., qd=0., branch_v=37.8, brake_nm=0., lead=1., reset=False, stop_open=False))
            self.assertEqual(d.truth()['fault'], 66); self.assertFalse(d.truth()['gates'])
        finally: d.close()

    def test_a_stuck_main_loop_is_silent(self):
        """Met 2026-12-22: level 1 went on answering with its main loop stuck, which the chip cannot."""
        r, _ = levels.one(1, 'joint', 'short', 'main loop stuck'); self.assertEqual(r['said'], 0); self.assertTrue(any('silent' in w for _, w in r['log']))

    def test_hot_winding(self):
        """By hand: 100 K x .393 % = 39.3 % of the winding's resistance is not explained. Six times the resistance: 26.6 A x .075 ohm = 2.0 V against 1.7 V + 5 % of the magnet's voltage, so the rule without room must stop
        a healthy machine. Room of .5 adds .5 x 26.6 x .148 = 2.0 V, so with it the rule must not. On the real joint .35 V stay far below: the room is not needed there."""
        a, b, c = hot.one(6, 100, 0.), hot.one(6, 100, .5), hot.one(1, 100, 0.); self.assertEqual((a['said'], b['said'], c['said']), (75, 0, 0)); self.assertLess(c['nearest_voltage_rule'], .8)
        r = hot.machine(6, 100); q = hot.machine(6, 0); self.assertAlmostEqual((r[2] - q[2]) / (q[2] - .0031), .393, delta=1e-3); self.assertAlmostEqual(b['unexplained_v'], 2.0, delta=.2)


class Tools(unittest.TestCase):
    def test_the_two_emulator_copies_stay_apart(self):
        """Met 2026-12-22: one cargo target folder for both linked the timing bench with a motor of 0 poles (fault 36)."""
        self.assertNotEqual(prepare.TIMER.parent, prepare.EXE.parent); self.assertTrue(all(0 in r['faults'] and 36 not in r['faults'] for r in read('timing')['rows']))

    def test_settings(self):
        for b in ('x1', 'n1'): s = settings.rules(b); self.assertEqual((s['ext_current.ratio'], s['ext_asked.error_ohm'], s['ext_reflex.require_lease']), (2., .5, 1)); self.assertGreater(s['ext_asked.error_V'], 0)


if __name__ == '__main__': unittest.main()
