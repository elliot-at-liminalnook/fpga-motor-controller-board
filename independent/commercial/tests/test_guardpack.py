"""studies/guardpack: hand calculations, planted failures, and the page against its files. SPDX-License-Identifier: MIT. OUR SIMULATION, no measurements.

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_guardpack      from the repository root"""
import ctypes as C, json, math, os, re, subprocess as sp, tempfile, unittest
from pathlib import Path
import numpy as np
from independent.commercial.studies.guardpack import again as G, counting, hand, prepare, sim as S, study as Y, tables
DOC = S.bm.TOP.parents[1] / 'docs/independent-commercial/topics/GUARDPACK.md'; F3 = C.c_float * 3


class Cfg(C.Structure): _fields_ = [(k, C.c_float) for k in 'dt max_speed r l flux v_dead emf_lim r_tol sum_lim'.split()] + [(k, C.c_int) for k in 'pp jump_n emf_n sum_n three'.split()]
class Dc(C.Structure): _fields_ = [('c', Cfg)] + [(k, C.c_float) for k in 'last good w ia ib ea eb top_emf top_sum top_share'.split()] + [(k, C.c_int) for k in 'have n_jump n_emf n_sum fault'.split()]


def setUpModule():
    global LIB, TMP
    if not all((S.WORK / x).exists() for x in ('arm', 'arm_soft', 'hours')) or b'gear_lag' not in (S.WORK / 'hours').read_bytes(): prepare.build()
    TMP = tempfile.TemporaryDirectory(dir=S.WORK); so = TMP.name + '/dc.so'; sp.run(['gcc', '-O2', '-shared', '-fPIC', str(prepare.SNAP / 'guard/drivecheck.c'), '-lm', '-o', so], check=True); LIB = C.CDLL(so); LIB.dc_step.argtypes = [C.POINTER(Dc), C.c_float, C.c_float, F3, F3]
def tearDownModule(): TMP.cleanup()


def spin(m, amps, w, slip=0., rk=1., mk=1., old=False, sum_a=0., seconds=.6):
    """The unchanged check on a steady motor. The fault comes after 0.12 s and grows over 0.36 s: a sudden slip also kicks the check's own speed estimate, which hand.py leaves out. Returns why it stopped, after the fault began."""
    R, p, pp, _ = hand.MOTOR[m]; dt = 1 / 20000; d = Dc(); c = Cfg(dt, 1e4, 1.2 * R, 0, p, 0, 150, .25, 6, pp, 10, 40, 10, 1); LIB.dc_init(C.byref(d), C.byref(c)); th = 0.; a = np.arange(3) * 2 * math.pi / 3; n = int(seconds / dt)
    for k in range(n):
        f = min(1, max(0, (k - n // 5) / (.6 * n))); th += w * dt; i = -amps * np.sin(th - a); v = R * (1 + (rk - 1) * f) * i - p * (1 + (mk - 1) * f) * w * np.sin(th - a); i[0] += sum_a * f
        d.c.emf_lim = 150 if old else 1.5 / p + .1 * pp * abs(d.w); e = (th + slip * f) / pp; LIB.dc_step(C.byref(d), math.remainder(e, 2 * math.pi), 0, F3(*i), F3(*v))
        if not k: d.w = w / pp
        if not f and d.fault: return -1
    return d.fault


class ByHand(unittest.TestCase):
    """Just below the speed or size worked out in hand.py the unchanged check stays quiet. Just above, it stops."""
    def test_slip(self):
        for m in hand.MOTOR:
            for d in (.8, 1.57, 3.14):
                for old in (False, True):
                    pp, N = hand.MOTOR[m][2:]; w = hand.slip_speed(m, d, 0, old) * pp * N; self.assertEqual(spin(m, 0, .93 * w, slip=d, old=old), 0, (m, d, old)); self.assertEqual(spin(m, 0, 1.07 * w, slip=d, old=old), 2, (m, d, old))
    def test_resistance_at_standstill(self):
        for m, i in (('M8325s', 14), ('M8325s', 40), ('be8108', 8)):
            for old in (False, True): k = hand.resistance_factor(m, i, old); self.assertEqual(spin(m, i, 0, rk=.95 * k, old=old), 0); self.assertEqual(spin(m, i, 0, rk=1.05 * k, old=old), 2, (m, i, old))
    def test_magnets(self):
        for old in (False, True): pp, N = hand.MOTOR['M8325s'][2:]; w = hand.magnet_speed('M8325s', .5, 0, old) * pp * N; self.assertEqual(spin('M8325s', 0, .93 * w, mk=.5, old=old), 0); self.assertEqual(spin('M8325s', 0, 1.07 * w, mk=.5, old=old), 2)
    def test_a_tenth_lost_from_the_magnets_is_never_seen_by_the_new_limit(self): self.assertIsNone(hand.magnet_speed('M8325s', .9, 0)); self.assertEqual(spin('M8325s', 0, 6000, mk=.92), 0)
    def test_three_currents(self): self.assertEqual(spin('M8325s', 10, 500, sum_a=5.7), 0); self.assertEqual(spin('M8325s', 10, 500, sum_a=6.3), 3)


class Bench(unittest.TestCase):
    def go(self, fault, who='moteus', motion='hold', t=.5, end=.75, unit=0, hz=2000, **k): return S.run(S.case('heavy', who, S.unit('development', unit, 'heavy'), S.PLANS['heavy'][motion], end, faults=[dict(fault, joint=0, t=t)], **k), trace=hz)
    def test_frozen_program_falls_as_it_should(self):
        """Hold: 17.6 kg x 9.81 x .1 m = 17.3 N.m on the link's .2 plus the rotor's 5.43e-4 x 15^2 = .122 kg m2. Free from .5 s; the card hears within 4 ms, the brake needs 20 ms."""
        u = S.unit('development', 0, 'heavy'); r = self.go(dict(type='hang'), hz=20000); q = r.tr; self.assertEqual(r['trip_why'], 'fault wire'); self.assertLess(r['trip_t'] - .5, .0041); self.assertLess(r['gates_off_t'][0] - .5, 253e-6)
        m, c = u['mass'][0] * 17.6, u['com'][0] * .1; J = m * .1**2 + .024 + 5.43e-4 * 225; t = r['trip_t'] - .5 + .020; v = abs(q['qd'][np.searchsorted(q['t'], .5 + t), 0]); self.assertAlmostEqual(v / ((m * 9.81 * c - .9) / J * t), 1, delta=.12)
    def test_healthy_runs_do_not_stop_and_the_old_limit_does_stop_one(self):
        r = self.go(dict(type='none'), motion='lift', t=.34, end=.85); self.assertIsNone(r['trip_t']); self.assertIsNone(r['note_emf'][0]); self.assertIsNotNone(r['note_emf_old'][0]); self.assertGreater(r['old_share'][0], 1); self.assertLess(r['dc_share'][0], .8)
    def test_dry_only_takes_notes(self):
        f = dict(type='phase_offset', value=12.); a = self.go(f); d = self.go(f, dry=True); self.assertEqual(a['dc_fault'][0], 3); self.assertIsNotNone(a['trip_t']); self.assertIsNone(d['trip_t']); self.assertIsNone(d['gates_off_t'][0]); self.assertAlmostEqual(d['note_sum'][0], a['dc_t'][0], delta=2e-4)
    def one(self, v, who='moteus', n=1, loose=False):
        c = S.case('heavy', who, S.unit('development', 0, 'heavy'), S.PLANS['heavy']['hold'], .55, faults=[dict(type='enc_bad', joint=0, t=.5, n=n, value=v)], dry=True)
        if loose: c['joints'][0]['options']['servo.fault_velocity_error'] = 1e6
        r = S.run(c); self.assertFalse(r.err); return r
    def test_one_wrong_reading_by_hand(self):
        """moteus corrects its speed by (2 pi 600 / 2.48)^2 x 50 us = 115.5 rad/s for each rad of error. Its limit is 15 turns/s = 94.2 rad/s: one reading 0.816 rad off stops it. Revision E: 0.2 rad."""
        x = 15 * 2 * math.pi / ((2 * math.pi * 600 / 2.48)**2 * 50e-6); self.assertAlmostEqual(x, .816, delta=.001)
        a, b = self.one(.95 * x), self.one(1.05 * x); self.assertIsNone(a['own_t'][0]); self.assertEqual(b['own_code'][0], 50); self.assertIsNone(self.one(1.05 * x, loose=True)['own_t'][0])
        self.assertIsNone(self.one(.18, 'reve')['own_t'][0]); self.assertIsNotNone(self.one(.22, 'reve')['own_t'][0])
    def test_a_46_degree_slip_is_missed_at_rest(self):
        """Known answer for the headline: by hand the winding check needs 2.8 rad/s at the joint to see it."""
        r = self.go(dict(type='enc_jump', value=.8 / 20), end=1.); self.assertIsNone(r['trip_t'])
    def test_a_46_degree_slip_is_stopped_in_a_fast_move(self):
        r = self.go(dict(type='enc_jump', value=.8 / 20), motion='lift', t=.34, end=.6); w = abs(r.tr['qd'][np.searchsorted(r.tr['t'], .34), 0]); self.assertGreater(w, 1.2 * hand.slip_speed('M8325s', .8, 14)); self.assertIsNotNone(r['trip_t']); self.assertEqual(r['dc_fault'][0], 2); self.assertLess(r['trip_t'] - .34, .02)
    def test_weak_magnets_are_missed_at_rest_and_stopped_at_speed(self):
        f = dict(type='magnet', value=.5); self.assertIsNone(self.go(f, end=1.)['trip_t']); self.assertIsNotNone(self.go(f, motion='lift', t=.34, end=.6)['trip_t'])
    def test_the_x1_loses_more_to_dead_time_and_sits_closer_to_the_limit(self):
        """Failure seen: one shared limit hid that a healthy Revision E joint fills half as much of it. By hand a phase loses 875 ns x 20 kHz x 37.8 V = .66 V, 412 ns .31 V, Revision E's 100 ns at 60 kHz .23 V."""
        lost = {d: G.DRIVES[d]['dead'] * S.V * (60000 if G.DRIVES[d]['who'] == 'reve' else 20000) for d in ('x1', 'x1, fitted dead time', 'Revision E')}; [self.assertAlmostEqual(a, b, delta=.005) for a, b in zip(lost.values(), (.6615, .3119, .2268))]
        u = S.unit('development', 1, 'heavy'); a = [G.go(G.limits(S.case('heavy', G.DRIVES[d]['who'], u, S.PLANS['heavy']['lift'], .75, faults=[dict(type='none', t=.3)]), d, (1, 1)))['dc_share'][0] for d in lost]; self.assertGreater(a[0], 1.3 * a[1]); self.assertGreater(a[0], 1.3 * a[2])
    def test_a_tighter_limit_is_really_handed_to_the_check(self):
        u = S.unit('development', 1, 'heavy'); a, b = (G.go(G.limits(S.case('heavy', 'reve', u, S.PLANS['heavy']['lift'], .6, faults=[dict(type='none', t=.3)]), 'Revision E', (k, k)))['dc_share'][0] for k in (1, .5)); self.assertAlmostEqual(b, 2 * a, delta=.04 * b)
    def test_four_more_milliseconds_of_brake_by_hand(self):
        """A frozen program while lowering. The load turns at about 8 rad/s when the brake grips. 4 ms later it has gone 8 x .004 x 400 mm = 13 mm, runs .34 rad/s faster (17.3 N.m on .2 kg m2) and so needs w dw / a = 8 x .34 / 100 rad = 11 mm more to stop: between 13 and 24 mm."""
        u = S.unit('confirmation', 2, 'heavy'); t = Y.when(u, 'lower', .36); a, b = (Y.hand('heavy', S.run(S.case('heavy', 'moteus', u, S.PLANS['heavy']['lower'], t + .4, faults=[dict(type='hang', joint=0, t=t)], sup=dict(brake_s=x))), t)[0] for x in (.020, .024)); self.assertAlmostEqual(a, 53, delta=2); self.assertGreater(b - a, 13); self.assertLess(b - a, 24)
    def test_without_the_speed_error_rule_a_quarter_turn_slip_at_the_elbow_is_noticed_late(self):
        u = S.unit('fresh', 0, 'arm'); t = Y.when(u, 'hold', .5); f = Y.plant('angle slips 1.57', u, 1, t, 21); a, b = (S.run(G._opt(S.case('arm', 'moteus', u, S.PLANS['arm']['hold'], t + .3, faults=f), G.RULES[k])) for k in ('package', 'speed rule off')); self.assertLess(a['trip_t'] - t, .005); self.assertTrue(b['trip_t'] is None or b['trip_t'] - t > .02)
    def test_ten_wrong_readings_are_a_jump_and_nine_are_not(self): self.assertIsNone(self.one(1.5, n=9, loose=True)['note_jump'][0]); self.assertIsNotNone(self.one(1.5, n=11, loose=True)['note_jump'][0])
    def test_a_changed_copy_or_a_missing_line_stops_the_build(self):
        prepare.check()
        with self.assertRaises(RuntimeError): prepare.swap('one two', [('three', 'x')], 'planted')
        with self.assertRaises(RuntimeError): prepare.swap('one one', [('one', 'x')], 'planted')


class Hours(unittest.TestCase):
    def go(self, *a): r = sp.run([str(S.WORK / 'hours'), 'arm=1', 'pack=1', 'stream=70', 'unit0=0', 'units=1', 'hours=.4', 'only=32', *a], check=True, capture_output=True, text=True); return json.loads(r.stdout)
    def test_the_counter_can_count(self):
        r = self.go(); self.assertEqual(r['incidents']['f'], []); self.assertGreater(min(r['top'][4]), .05); self.assertGreater(len(self.go('plant_drop_h=20')['incidents']['f']), 2)
    def test_noise_on_the_fault_wire_by_hand(self):
        """60 bursts an hour on each of 3 wires, mean 1 ms: 72 in .4 h, and exp(-2) of them last the 3 ms the card asks for: 9.7 stops."""
        n = [sum(x[2] == 31 for x in self.go('wire_h=60', 'wire_ms=1', f'unit0={u}')['incidents']['f']) for u in range(3)]; self.assertAlmostEqual(sum(n), 3 * 72 * math.exp(-2), delta=3 * math.sqrt(29.2))
    def test_the_stops_counted_are_our_own_guess(self):
        """Failure seen: the page read 3 stops as evidence about the design. Our guessed wire noise predicts 3.1 by hand. Arm 36 of stream 72 stops at 7.4 s; the same burst made short does not stop it."""
        a = ('stream=72', 'unit0=36', 'hours=.004'); self.assertEqual([(round(x[0], 1), x[2]) for x in self.go(*a)['incidents']['f']], [(7.4, 31)]); self.assertEqual(self.go(*a, 'wire_ms=.01')['incidents']['f'], [])
        w = S.load('counting')['fault_wire_by_hand']; self.assertAlmostEqual(w['stops_expected_here'], 2400 * math.exp(-2 / .3), 6); self.assertAlmostEqual(w['per_branch_500h']['3'], 2.545, 3); self.assertAlmostEqual(w['per_branch_500h']['4'], .091, 3); self.assertEqual(round(math.exp(2 / .3), -2), 800)
    def test_a_gear_does_not_untwist_faster_than_the_rotor_can_turn(self):
        """Failure seen: arm 181 of stream 71 was stopped at 1,356 s because its gear untwisted within one millisecond. gear_lag=0 brings the flaw back."""
        old, new = (self.go('stream=71', 'unit0=181', 'hours=.38', f'gear_lag={k}')['incidents']['f'] for k in (0, 1)); self.assertEqual([(round(x[0]), x[2], x[3]) for x in old], [(1356, 31, 0)]); self.assertEqual(new, [])
    def test_two_stops_say_little(self):
        """By hand, 2 stops in 400 arm-hours are 3.3 per branch in 500 h. The exact range is .4 to 12, which holds the mark. Failure seen: the page said the mark was missed."""
        x = counting.exact(2, 2, 200, 2, 4 / 3); P = lambda k, m: sum(math.exp(-m) * m**i / math.factorial(i) for i in range(k + 1)); f = 500 / 400 * 4 / 3
        self.assertAlmostEqual(P(2, x['range_95'][1] / f), .025, delta=1e-4); self.assertAlmostEqual(1 - P(1, x['range_95'][0] / f), .025, delta=1e-4); self.assertAlmostEqual(x['by_arm_upper_95'], 10.4, delta=.05); self.assertAlmostEqual(x['chance_of_this_many_at_the_mark'], 1 - P(1, .632 / f), delta=1e-6)
    def test_without_the_twist_rule_the_card_stops_healthy_arms(self): self.assertGreater(len(self.go('twist=0')['incidents']['f']), 3)
    def test_a_detection_needs_a_quiet_twin(self):
        ok = dict.fromkeys(('note_jump', 'note_emf', 'note_sum')); r = [dict(ok, unit=0, note_emf_old=5., twin=dict(note_emf_old=None)), dict(ok, unit=1, note_emf_old=5., twin=dict(note_emf_old=-3.)), dict(ok, unit=2, note_emf_old=-2., twin=dict(note_emf_old=-2.))]; c = tables.cell(r, 'note_emf_old'); self.assertEqual((c['noticed'], c['honest'], c['twin_also_stopped'], c['honest_missed_by_new']), (2, 1, 2, 1))



class Page(unittest.TestCase):
    """GUARDPACK.md against the files in results/."""
    def setUp(self): self.doc = DOC.read_text()
    def test_every_table_row_is_on_the_page(self):
        P = tables.page(); self.assertEqual(set(P), {'heavy', 'old', 'reve', 'bad', 'angle', 'arm', 'work', 'speed', 'margins', 'own', 'brake'})
        for k, rows in P.items():
            for x in rows: self.assertIn(x, self.doc, k)
    def test_the_headlines(self):
        F, B, c = S.load('faults'), S.load('bad')['rows'], S.load('counting'); h = F['parts']['heavy']; b = [v for k, v in F['same_machines'].items() if k != 'none']; one = c['one set of motors each']; f = lambda x: self.assertIn(x, self.doc)
        self.assertEqual((h['act']['moteus, none']['stopped'], h['dry']['moteus, none']['winding_old']['twin_also_stopped'], h['act']['moteus, none']['runs']), (0, 24, 30)); a = F['arm']; o = a['old_limit_caught_and_new_missed']; two = lambda x: [sum(o[f'{x}, joint {j}'][i] for j in (0, 1)) for i in (0, 1)]
        self.assertEqual((a['healthy_runs'], a['new_checks_stopped'], a['old_limit_stopped']), (12, 0, 6)); f('The old winding limit stopped 24 of the 30, and 6 of the 12.'); f(f"On one arm it was {a['moteus_stopped']} and {a['reve_stopped']} of {a['same_runs']}."); f(f"noticed first in {a['only_the_makers_rules']} runs.** {a['of_those_speed_error']} were the speed-error rule")
        q = [two(x) for x in ('angle slips 0.8', 'resistance x4', 'magnets 50%')]; f('caught {} slips of 46°, {} cases of fourfold resistance and {} of half-strength magnets. The new checks missed {}, {} and {} of those'.format(*(x[0] for x in q), *(x[1] for x in q)))
        act = F['parts']['arm']['act']; miss = lambda x: sum(act[f'moteus, {x}, joint {j}']['runs'] - act[f'moteus, {x}, joint {j}']['stopped'] for j in (0, 1)); f(f"the checks missed {miss('angle slips 0.8')} of 24"); f(f"missed in {miss('magnets 50%')} of 24 arm runs")
        f(f"the two are level: {sum(x['moteus_stopped'] for x in b)} and {sum(x['reve_stopped'] for x in b)} of {sum(x['runs'] for x in b)}")
        self.assertEqual((one['by_check']['winding'], one['by_check']['three_currents'], one['by_check']['supply'], c['arms'], c['old winding limit']['sets'], one['sets']), (0, 0, 0, 400, 400, 400)); f(f"{one['arms_with_a_stop']} of 400 healthy arms were stopped"); f(f"**With the old limit,** {c['old winding limit']['arms_with_a_stop']} of the 400 arms were stopped")
        x = counting.exact(one['stops'], one['arms_with_a_stop'], 400, 2, 4 / 3); self.assertEqual([round(v, 6) for v in x['range_95']], [round(v, 6) for v in one['range_95']]); self.assertLess(x['range_95'][0], .632); self.assertGreater(x['range_95'][1], .632); f(f"{one['per_branch_500h']:.1f}. The true value may be {x['range_95'][0]:.1f} to {x['range_95'][1]:.1f}, 95% range")
        w = one['highest']; f(f"| {w['winding']:.0%}, {w['three_currents_a']:.1f} A of 6 A, {w['supply_v']:.1f} V of 8 V |"); y = c['fault_wire_by_hand']['per_branch_500h']; f(f"{y['3']:.1f} stops per branch in 500 hours, four times the mark. Waiting 4 ms gives {y['4']:.2f}")
        g = lambda k: B[k + ' rad at the shaft']; f(f"The hand moves up to {g('loose, 1 readings, 1.415')['hand_mm_if_it_went_on']:.1f} mm, and up to {g('loose, 9 readings, 1.415')['hand_mm_if_it_went_on']:.1f} mm for nine"); f(f"made up to {g('reve, 1 readings, 0.157')['wrong_torque_nm']:.0f} N·m of wrong torque and moved the hand {g('reve, 1 readings, 0.157')['hand_mm_if_it_went_on']:.1f} mm"); f(f"In {g('loose, 9 readings, 1.415')['stopped']} of 30 runs")
        self.assertEqual(max(x['before'] for x in B.values()), 0)      # a faulted run and its healthy twin are the same until the fault
        self.assertTrue(self.doc.rstrip().split('## ')[-1].startswith('What this does not show'))
    def test_what_the_review_changed(self):
        A = S.load('again'); f = lambda x: self.assertIn(x, self.doc); L, sc, sp = A['loose'], A['score'], A['speed']
        self.assertEqual((L['speed rule was first']['runs'], L['speed rule was first']['still_stopped'], L['position rule was first']['still_stopped']), (18, 18, 0)); self.assertGreater(L['fresh arms']['worst']['ms'][1], 50); self.assertEqual(sum(b['runs'] for b in sp['bins']), sp['runs']); self.assertEqual(sum(b['stopped'] for b in sp['bins'][3:]), sum(b['runs'] for b in sp['bins'][3:])); self.assertEqual(sp['slow'][0], 0)
        self.assertEqual([x['healthy_stopped'] for x in sc.values()], [0] * len(sc)); self.assertEqual(len({x['faulted'] for x in sc.values()}), 1); self.assertEqual({x['machines'] for x in sc.values()}, {8}); self.assertEqual({x['machines'] for k, x in A['margins'].items() if 'softer' not in k}, {16})
        b = A['brake']['moteus']; f(f"it goes {b['24']:.0f} to {b['32']:.0f} mm"); self.assertTrue(all(13 < b[y] - b[x] < 24 for x, y in (('20', '24'), ('24', '28'), ('28', '32'))))      # the hand calculation in Bench
        for gone in ('acted alone', 'up to 15 with 95%', 'does not yet meet our false-stop mark', 'because Revision E has the same gaps'): self.assertNotIn(gone, self.doc.split('## What the review changed')[0])
    def test_other_reports_agree(self):
        """Failure seen: three reports still said moteus needs ten bad readings, and the arm listed was not the arm tested."""
        T = {n: (DOC.parent / n).read_text() for n in ('FALSESTOP.md', 'GUARD.md', 'PACKAGE.md')}; b = S.load('again')['brake']['moteus']
        self.assertNotIn('Our check on moteus needs ten in a row', T['FALSESTOP.md']); self.assertIn('0.82 rad', T['FALSESTOP.md']); self.assertIn('Arm shoulder', T['PACKAGE.md']); self.assertIn('GUARDPACK.md', T['GUARD.md']); self.assertIn(f"{b['24']:.0f} to {b['32']:.0f}", T['PACKAGE.md']); self.assertIn(f"{b['24']:.0f} to {b['32']:.0f} mm", T['GUARD.md'])
        k = S.unit('confirmation', 0, 'arm'); o = S.case('arm', 'moteus', k, S.PLANS['arm']['hold'], .3)['joints'][0]['options']; self.assertEqual(o['servo.fet_junction_hot_start'], 0); self.assertIn('`servo.fet_junction_hot_start` is 0 here and 1 in the package', self.doc)
    def test_numbers_worked_out_by_hand(self):
        s = [hand.slip_speed('M8325s', d, 14, o) for o in (False, True) for d in (.8, 1.57, 3.14)]; self.assertIn('above {:.1f} rad/s at the joint, a 90° slip above {:.1f} and a 180° slip above {:.1f}. With the old limit those were {:.1f}, {:.1f} and {:.1f}'.format(*s), self.doc); self.assertIn(f"about {hand.resistance_factor('M8325s', 14):.0f}-fold before the new limit notices, against {hand.resistance_factor('M8325s', 14, True):.1f}-fold", self.doc)


if __name__ == '__main__': unittest.main()
