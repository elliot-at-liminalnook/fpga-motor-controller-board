"""Bugs that the joined joint had or that its reviewers found, each planted again: cut supply wire, drive at its limit, drifting orders, slipped sensor, stuck brake switch. SPDX-License-Identifier: MIT"""
import copy, json, math, types, unittest
import numpy as np
from independent.commercial.joint import core
from independent.commercial.joint.cases import CASES, JOBS, KINDS, level1, play, report, scoring, work
from independent.commercial.joint.cases.contract import fall, same_plant
from independent.commercial.joint.outside import data
from independent.commercial.joint.parts import Board, Fault, Report
from independent.commercial.joint.drives import split
J, G, N, H = data.J_LINK, data.G, data.RATIO, .4
READY = level1.TOP / 'build/joint/image/joint_x1.so'


def go(kind=None, value=0., part='drive', t=.19, job='short', drive=level1.image, m=None, end=None, **k):
    return play.run(JOBS[job], [m or data.heavy(conf=level1.CHECK)], faults=[Fault('x', t, part, kind, value=value)] if kind else [], drive=drive, end=end, **k)


@unittest.skipUnless(READY.exists(), 'python3 -B -m independent.commercial.joint.image.build')
class Joined(unittest.TestCase):
    """Clashes found when the parts ran together, one small case each."""
    def test_work_done_before_anybody_noticed_is_not_wrong_motion(self):
        """Battery lost at the start of a lowering: the falling load feeds the drive, the hand goes on with its plan and stops late. 'Beyond a healthy stop' then counts the whole plan, 328 mm in the first table. Wrong motion counts from the moment of the first action."""
        r = play.Bay('development', play.Strike(1, 'lower', 'as built', .6474)).play(CASES['battery lost']); self.assertGreater(r['beyond_healthy_mm'], 100.); self.assertLess(r['off_before_mm'], scoring.SEEN_MM); self.assertLess(r['wrong_mm'], 40.)

    def test_a_cut_drive_does_not_feed_the_branch(self):
        """Found by a reviewer: the supply went on as if the cut drive's capacitor were connected. Its phantom charge switched the clamp on, and the board 'noticed' the cut wire by that. The supply's own account showed it. Now it closes to 0.1 % and the clamp stays off. The old mistake planted again must show."""
        b = play.Bay('confirmation', play.strikes('confirmation', 16)[[s.unit for s in play.strikes('confirmation', 16)].index(0)]); r = b.play(CASES['drive supply wire cut']); self.assertLess(abs(r['unexplained_j'][0]), 1e-3 * r['moved_j']); self.assertNotIn('clamp on without cause', [a[2] for a in r['acts']]); old = play.Drive.lead_on
        try: play.Drive.lead_on = True; q = b.play(CASES['drive supply wire cut'])
        finally: play.Drive.lead_on = old
        self.assertGreater(abs(q['unexplained_j'][0]), 1e-3 * q['moved_j']); self.assertIn('clamp on without cause', [a[2] for a in q['acts']])

    def test_a_healthy_drive_at_its_limit_is_not_stopped(self):
        """Hard work on a hot machine with a low battery and a 43 A limit. The program says 99, 'at my current limit', and works on. The board once took any code for a fault: at level 0 it threw the arm down 382 mm, and level 1 hid the code (rows of both levels: image/results/limit.json)."""
        said = []; m = play.machine('development', 2, 'hot, battery low', {'servo.max_current_A': 43.}); real = play.Drive.report
        def listen(self): r = real(self); said.append(r); return r
        try: play.Drive.report = listen; r = play.run(JOBS['hard work'], [m])
        finally: play.Drive.report = real
        self.assertIn(99, {x.limit for x in said if x}); self.assertEqual({x.fault for x in said if x}, {0}); self.assertIsNone(r.stopped_t)
        def as_before(self): r = real(self); return r and play.replace(r, fault=r.fault or r.limit)
        try: play.Drive.report = as_before; r = play.run(JOBS['hard work'], [m])
        finally: play.Drive.report = real
        self.assertIn('drive reports a fault', [w for _, _, w in r.log])

    def test_orders_that_drift_are_obeyed_and_nobody_minds(self):
        """A hole, not a success. 1 rad/s for 0.45 s at 0.4 m is 180 mm by hand, 5 %."""
        b = play.Bay('development', play.Strike(2, 'hold', 'as built', .4)); c = play.replace(CASES['orders drift away'], faults=((play.replace(CASES['orders drift away'].faults[0][0], value=1.), None),)); r = b.play(c); self.assertEqual(r['outcome'], 'missed'); self.assertAlmostEqual(r['off_path_mm'], 180., delta=9.)

    def test_a_sensor_that_slipped_by_one_motor_turn_while_off(self):
        """Robot computer and board both ask this one sensor which motor turn it is. 1/15 turn of the joint is one motor turn: 0.419 rad x 0.4 m = 168 mm, 5 %, and nobody sees it. 0.2 rad is no whole turn and is caught."""
        b = play.Bay('development', play.Strike(0, 'lower', 'as built', .7)); f = lambda n, v: play.replace(CASES[n], faults=((play.replace(CASES[n].faults[0][0], value=v), None),)); r = b.play(f('joint angle sensor slipped by one motor turn while off', math.tau / 15)); self.assertEqual((r['outcome'], r['acts']), ('missed', [])); self.assertAlmostEqual(r['off_path_mm'], 168., delta=9.)
        r = b.play(f('joint angle sensor slipped otherwise while off', .2)); self.assertEqual(r['first_text'], 'motor and joint angle disagree'); self.assertLess(r['noticed_ms'], 200.)

    def test_a_stuck_brake_switch_grips_late(self):
        """Coil current dies against 0.8 V instead of 68 V: outside/brake.py gives about 100 ms instead of 28. In a planned stop of an arm at rest nobody notices."""
        b = play.Bay('development', play.Strike(0, 'lower', 'as built', .6)); a, c = b.play(CASES['frozen, brake minus switch stuck on']), b.play(CASES['drive program frozen']); self.assertGreater(a['brake_grips_ms'], 3 * c['brake_grips_ms']); self.assertGreater(a['wrong_mm'], c['wrong_mm'] + 20.); self.assertIsNone(play.Bay('development', play.Strike(0, 'hold', 'as built', .4)).play(CASES['brake minus switch stuck on'])['first'])

    def test_a_board_without_power_sends_no_message(self): x = data.heavy(); p = play.outside.build([x]); b = p['board']; b.first = .5; self.assertEqual(b.message(), .5); b.inject('power_lost'); self.assertIsNone(b.message())

    def test_every_drive_must_bring_the_same_motor_and_gear(self):
        """Each drive class brings its own plant. Nothing but this would notice a kinder one: here a rotor that is a tenth lighter."""
        m = data.heavy(); ok, mm = same_plant(level1.image, level1.host, m); self.assertTrue(ok, mm)
        def light(m): m = copy.deepcopy(m); m['joint']['motor']['rotor_j'] *= .9; return level1.image(m)
        ok, mm = same_plant(level1.image, light, m); self.assertFalse(ok, mm)
        q = fall(level1.image, m)[:1200]; t = 5e-5 * 1200; load = G * math.cos(.1); f0, f1 = data.FRIC; a = (load - f0 - f1 * load) / (J + data.J_ROTOR * N * N); self.assertAlmostEqual((.1 - q[-1]) / (.5 * a * t * t), 1., delta=.15)      # by hand: load less friction over all inertia, half a t squared

    def test_every_layer_can_be_taken_away(self):
        """Taking a layer away must change the run it was built for. Same machine, same moment."""
        s = play.Strike(0, 'lower', 'as built', .75)
        for off, case, is_there in (("drive's current and voltage checks", 'strong wrong voltage', lambda r: any(a[2] in ('error 75', 'error 68') for a in r['acts'])), ('permission that runs out', 'robot computer silent', lambda r: any(a[2] == 'error 67' for a in r['acts'])), ('health wire', 'drive program frozen', lambda r: any(a[1] == 'health timer' for a in r['acts'])),
                                    ('supply cut', 'drive program frozen', lambda r: any(a[2] == 'supply cut' for a in r['acts'])), ('both boards', 'drive program frozen', lambda r: any(a[1] == 'health timer' for a in r['acts'])), ('both boards', 'strong wrong voltage', lambda r: any(a[1] in ('watcher', 'health timer', 'branch board') for a in r['acts']))):
            with self.subTest(off): self.assertTrue(is_there(play.Bay('development', s).play(CASES[case]))); self.assertFalse(is_there(play.Bay('development', s, off=off).play(CASES[case])))


if __name__ == '__main__': unittest.main()
