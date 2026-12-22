"""studies/guard: each rule of the card and of the in-drive checks against a known answer, the models against hand calculations, the statistics against
textbook values, and the report against its files. SPDX-License-Identifier: MIT. OUR SIMULATION, no measurements."""
import ctypes as C, hashlib, json, math, subprocess as sp, tempfile, unittest
from pathlib import Path
import numpy as np
from independent.commercial.studies.guard import risk as K, sim as S, study as Y

F, I, U, B = C.c_float, C.c_int, C.c_uint32, C.c_uint8
def st(name, *f): return type(name, (C.Structure,), {'_fields_': list(f)})
Lim = st('Lim', *((k, F) for k in 'track fast over cross law lo hi kp kd twist tmax'.split()))
Cfg = st('Cfg', ('joints', I), ('rules', U), ('graded', I), ('vote', I), *((k, I) for k in 'track_n fast_n over_n proof_n sensor_n silent_n wire_n'.split()), *((k, F) for k in 'tick_s coast_s host_s grip_s'.split()), ('j', Lim * 6))
JIn = st('JIn', ('enc_ok', I), ('enc', F), ('cmd_new', I), *((k, F) for k in 'cmd_pos cmd_vel cmd_ff cmd_age_s'.split()), ('rep_new', I), *((k, F) for k in 'rep_pos rep_vel rep_tau rep_age_s'.split()), ('fault', I), ('count', U), ('wire', I))
In = st('In', ('poll', I), ('j', JIn * 6)); Out = st('Out', ('reset', B * 6), ('brake', B), ('alarm', B), ('kick', B))
DCfg = st('DCfg', *((k, F) for k in 'dt max_speed r l flux v_dead emf_lim r_tol sum_lim'.split()), *((k, I) for k in 'pp jump_n emf_n sum_n three'.split()))
LIB = None; SIZE = {}


def setUpModule():
    global LIB
    src = [S.HERE / f for f in 'guard.c guard.h drivecheck.c drivecheck.h count.cpp arm.cpp arm.hpp joint.hpp build.sh snap/watcher.c snap/watcher.h'.split()]; out = [S.WORK / f for f in ('count_arm', 'count_heavy', 'arm', 'libguard.so')]
    if not all(o.exists() for o in out) or min(o.stat().st_mtime for o in out) < max(p.stat().st_mtime for p in src): sp.run([str(S.HERE / 'build.sh')], check=True, capture_output=True)
    LIB = C.CDLL(str(S.WORK / 'libguard.so')); LIB.dc_judge.argtypes = [C.c_void_p, F, F, F, F]; LIB.dc_room.restype = F; LIB.dc_room.argtypes = [C.c_void_p, F]; LIB.dc_step.argtypes = [C.c_void_p, F, F, C.POINTER(F), C.POINTER(F)]; LIB.gd_law.restype = F; LIB.gd_law.argtypes = [C.c_void_p] + [F] * 7
    with tempfile.TemporaryDirectory(dir=S.WORK) as d:
        p = Path(d, 's.c'); p.write_text('#include <stdio.h>\n#include "guard.h"\n#include "drivecheck.h"\nint main(void) { printf("%zu %zu %zu %zu %zu %zu", sizeof(gd_cfg), sizeof(gd_in), sizeof(gd_out), sizeof(gd), sizeof(dc_cfg), sizeof(dc)); }\n')
        sp.run(['gcc', f'-I{S.HERE}', str(p), '-o', f'{d}/s'], check=True); SIZE.update(zip(('cfg', 'in', 'out', 'gd', 'dcfg', 'dc'), map(int, sp.run([f'{d}/s'], capture_output=True, text=True).stdout.split())))
    assert (SIZE['cfg'], SIZE['in'], SIZE['out'], SIZE['dcfg']) == tuple(map(C.sizeof, (Cfg, In, Out, DCfg))), 'layout differs from the headers'


class Bench:
    """One joint moving at a steady 1 rad/s, asked every 4 ms, whose drive obeys its law exactly; a test spoils one thing. Brakes hold 20 ms after the order."""
    KP, KD = 540., 14.4
    def __init__(self, arr='f', **k):
        z = S.ARR[arr]; c = Cfg(joints=1, rules=z['rules'], graded=z['graded'], vote=z.get('vote', 0), track_n=2, fast_n=2, over_n=2, proof_n=2, sensor_n=5, silent_n=12 if arr in 'bfe' else 3, wire_n=3, tick_s=1e-3, coast_s=.02, host_s=.10 if arr in 'fe' else .25, grip_s=.03)
        c.j[0] = Lim(.08, 1.2, 9., .017, 8., -9., 9., self.KP, self.KD, 1 / 21762, 38.4)
        for a, b in k.items(): setattr(c, a, b)
        self.w = C.create_string_buffer(SIZE['gd']); LIB.gd_init(self.w, C.byref(c)); self.k = 0; self.out = Out(); self.log = []

    def run(self, ticks, change=lambda k, x: None):
        for _ in range(ticks):
            k = self.k; self.k += 1; b = self.first('brake'); stop = 1e9 if b is None else 1e-3 * (b + 20); t = min(1e-3 * k, stop); x = In(poll=int(k % 4 == 1)); j = x.j[0]; j.enc_ok = 1; j.enc = t
            if k % 4 == 0: j.cmd_new = 1; j.cmd_pos = t; j.cmd_vel = 1. if t < stop else 0.; j.cmd_ff = 5.
            if k % 4 == 2: j.rep_new = 1; j.rep_age_s = 1e-3; j.rep_pos = min(1e-3 * (k - 1), stop) + 5 / 21762; j.rep_vel = 1. if t < stop else 0.; j.rep_tau = 5. - self.KP * 5 / 21762; j.count = k + 1
            change(k, x); LIB.gd_step(self.w, C.byref(x), C.byref(self.out)); self.log.append(dict(brake=self.out.brake, reset=self.out.reset[0], alarm=self.out.alarm, kick=self.out.kick))
        return self

    def first(self, what): return next((k for k, z in enumerate(self.log) if z[what]), None)


class Card(unittest.TestCase):
    def test_healthy_joint_is_left_alone_by_every_arrangement(self):
        for a in 'bcdf': b = Bench(a).run(1500); self.assertEqual((a, b.first('brake'), b.first('reset')), (a, None, None)); self.assertTrue(all(p['kick'] != q['kick'] for p, q in zip(b.log, b.log[1:])))

    @staticmethod
    def push(k, x):
        """From 400 on the joint is pushed away at an extra 3 rad/s. The drive resists exactly as ordered, up to its limit. Gear twist is included."""
        if k <= 400: return
        j = x.j[0]; off = 3e-3 * (k - 400); j.enc += off
        if j.rep_new: j.rep_tau = -38.4; j.rep_pos += off - 3e-3 - 43.4 / 21762; j.rep_vel += 3.

    def test_a_push_never_costs_torque_in_any_new_arrangement(self):
        """Known cause of the first program's removals. d pauses for a push and keeps holding. b, c and f do not even pause."""
        for a, pauses in (('b', False), ('c', False), ('d', True), ('f', False)):
            b = Bench(a).run(440, self.push); self.assertEqual((a, b.first('brake') is not None, b.first('reset')), (a, pauses, None))

    def test_dead_brake_under_an_honest_drive_raises_an_alarm_and_keeps_the_torque(self):
        """The old program took torque away when a joint moved after its brakes closed. With a dead brake that torque was all that held the load."""
        def creep(k, x):
            self.push(k, x)
        b = Bench('d').run(900, creep); self.assertIsNotNone(b.first('alarm')); self.assertIsNone(b.first('reset'))

    def test_wrong_torque_from_a_running_program_is_seen_by_the_second_reply(self):
        """20 N.m more than ordered, limit 8. Replies come at 402 and 406. The joint does not speed up, so torque waits 30 ms for the brake. b, which trusts the drive, never sees it."""
        def wrong(k, x):
            if k > 400: x.j[0].rep_tau += 20
        for a in 'df': b = Bench(a).run(500, wrong); self.assertEqual((a, b.first('brake'), b.first('reset')), (a, 406, 436))
        self.assertIsNone(Bench('b').run(500, wrong).first('brake'))

    def test_proven_fault_that_speeds_the_joint_up_loses_its_torque_at_once(self):
        """First design let go of any proven fault that was moving. A joint being lowered always moves, so the load fell for the 20 ms the brake needs. Now it must speed up
        by half the 1.2 rad/s limit after the brakes were ordered. 60 rad/s2 from 406 gives 0.6 after 10 ms, and the speed is averaged over 5 ms: reset 10 to 16 ms after."""
        def runaway(k, x):
            if k > 400: x.j[0].rep_tau += 20
            if k > 406: d = .5 * 60 * (1e-3 * (k - 406))**2; x.j[0].enc += d; x.j[0].rep_pos += d
        b = Bench('d').run(425, runaway); self.assertEqual(b.first('brake'), 406); self.assertTrue(10 <= b.first('reset') - 406 <= 16, b.first('reset'))

    def test_silent_host_is_noticed_after_100_ms_in_f(self):
        def gone(k, x):
            if k > 400: x.poll = 0
        b = Bench('f').run(600, gone); self.assertTrue(495 <= b.first('brake') <= 505, b.first('brake')); self.assertIsNone(b.first('reset'))

    def test_card_sensor_that_slips_costs_a_healthy_drive_its_torque_only_without_the_vote(self):
        def own(k, x):
            if k > 400: x.j[0].enc += .025          # small enough to pass the reading filter, above the 0.017 limit
        self.assertIsNotNone(Bench('c').run(600, own).first('reset')); self.assertIsNotNone(Bench('d').run(600, own).first('reset')); f = Bench('f').run(600, own); self.assertIsNotNone(f.first('brake')); self.assertIsNone(f.first('reset'))

    def test_silent_drive(self):
        """d: three questions unanswered, asked at 401, 405, 409; 2 ms grace: brake at 411, reset 30 ms later. f: the wire falls at 401: brake at the third tick."""
        def dead(k, x):
            if k > 400: x.j[0].rep_new = 0; x.j[0].wire = 1
        b = Bench('d').run(500, dead); self.assertEqual((b.first('brake'), b.first('reset')), (411, 441)); b = Bench('f').run(500, dead); self.assertEqual((b.first('brake'), b.first('reset')), (403, 433))

    def test_fault_wire_glitch_costs_a_pause_not_the_torque(self):
        def glitch(k, x): x.j[0].wire = int(400 < k < 405)
        b = Bench('f').run(700, glitch); self.assertEqual((b.first('brake'), b.first('reset')), (403, None))

    def test_broken_fault_wire_costs_a_pause_not_the_torque(self):
        """The wire opens at 401 and stays open; the drive is healthy and keeps answering. Before 2026-12-22 the card took its torque at 433, once the brake had gripped. The drive
        answers at 402 and 406 that it is fine, so by then the wire is known to be the broken part."""
        def cut(k, x): x.j[0].wire = int(k > 400)
        for a in 'bf': b = Bench(a).run(1200, cut); self.assertEqual((a, b.first('brake'), b.first('reset')), (a, 403, None))

    def test_bad_contact_of_60_ms_costs_a_pause_not_the_torque(self):
        def loose(k, x): x.j[0].wire = int(400 < k < 460)
        for a in 'bf': b = Bench(a).run(700, loose); self.assertEqual((a, b.first('brake'), b.first('reset')), (a, 403, None))

    def test_a_broken_wire_does_not_hide_a_later_real_fault(self):
        """Wire open from 401. In f the drive's program adds 20 N.m from 501: proof at the second reply, 506, and the brake has long gripped. Or the drive stops answering at 601: silent within 55 ms."""
        def wrong(k, x):
            x.j[0].wire = int(k > 400)
            if k > 500: x.j[0].rep_tau += 20
        def dead(k, x):
            x.j[0].wire = int(k > 400)
            if k > 600: x.j[0].rep_new = 0
        self.assertEqual(Bench('f').run(600, wrong).first('reset'), 506)
        for a in 'bf': t = Bench(a).run(800, dead).first('reset'); self.assertTrue(600 < t <= 655, t)

    def test_bus_blocked_for_30_ms_with_a_live_wire_costs_nothing_in_f_and_a_pause_in_d(self):
        def hush(k, x):
            if 400 < k < 431: x.j[0].rep_new = 0
        self.assertIsNone(Bench('f').run(600, hush).first('brake')); d = Bench('d').run(600, hush); self.assertEqual((d.first('brake'), d.first('reset')), (411, None))

    def test_law_by_hand(self):
        """540 x (1.0 + 2 x 0.003 - 0.99) + 14.4 x (2 - 1.5) + 4 = 19.84 N.m; past 20 ms the drive holds: 540 x (1.04 - 0.99) - 14.4 x 1.5 + 4 = 9.4; limit 38.4."""
        l = Lim(0, 0, 0, 0, 0, 0, 0, 540, 14.4, 0, 38.4); f = lambda *a: LIB.gd_law(C.byref(l), *a)
        self.assertAlmostEqual(f(1., 2., 4., .003, .02, .99, 1.5), 19.84, 3); self.assertAlmostEqual(f(1., 2., 4., .05, .02, .99, 1.5), 9.4, 3); self.assertAlmostEqual(f(9., 2., 4., .003, .02, .99, 1.5), 38.4, 4)


class InDrive(unittest.TestCase):
    """A turning x1 motor made by hand: 7 pole pairs, 44 mohm, 16 uH, 7.62 mWb, 20 A of torque current, 50 rad/s, steps of 1/15000 s."""
    DT, R, L, FLUX, W = 1 / 15000, .044, 16e-6, .08 / 10.5, 50.
    def motor(self, change, steps=3000, **k):
        c = DCfg(dt=self.DT, max_speed=100., r=self.R, l=self.L, flux=self.FLUX, v_dead=0, emf_lim=196., sum_lim=9., pp=7, jump_n=10, emf_n=30, sum_n=10, three=1)
        for a, b in k.items(): setattr(c, a, b)
        s = C.create_string_buffer(SIZE['dc']); LIB.dc_init(s, C.byref(c)); we = 7 * self.W
        for n in range(steps):
            th = self.W * n * self.DT; e = 7 * th; vq = self.R * 20 + we * self.FLUX; vd = -we * self.L * 20
            i = [-20 * math.sin(e - 2.0943951 * q) for q in range(3)]; v = [vd * math.cos(e - 2.0943951 * q) - vq * math.sin(e - 2.0943951 * q) for q in range(3)]; a = [math.remainder(th, 2 * math.pi)]
            change(n, a, i, v); r = LIB.dc_step(s, a[0], 0., (F * 3)(*i), (F * 3)(*v))
            if r: return n, r
        return None, 0

    def test_healthy_motor_passes(self): self.assertEqual(self.motor(lambda *a: None), (None, 0))
    def test_slip_is_seen_in_ten_steps_and_a_short_glitch_is_not(self):
        """0.449 rad is half an electrical turn. Ten steps are 0.67 ms."""
        def slip(n, a, i, v): a[0] += Y.SLIP * (n >= 2000)
        def glitch(n, a, i, v): a[0] += Y.SLIP * (2000 <= n < 2009)
        self.assertEqual(self.motor(slip), (2009, 1)); self.assertEqual(self.motor(glitch), (None, 0))
    def test_frozen_sensor_is_seen_by_the_winding_voltage_when_turning_and_not_when_still(self):
        """The gap grows towards 350 electrical rad/s, limit 196, through a 200 Hz speed filter and a 150 Hz voltage filter: within 7 ms. At rest there is no voltage: never seen."""
        def freeze(n, a, i, v): a[0] = math.remainder(self.W * min(n, 2000) * self.DT, 2 * math.pi)
        n, why = self.motor(freeze); self.assertEqual(why, 2); self.assertLess((n - 2000) * self.DT, 7e-3)
        self.W = 1.; self.assertEqual(self.motor(freeze), (None, 0))
    def test_hot_winding_passes(self):
        """Elbow motor, 0.1 ohm, 4.76 mWb, 30 A, copper 39 % up (100 K). Gap from the set-up value: 0.039 x 30 / 0.00476 = 246, over the old flat limit of 196. Now the check assumes
        1.2 times the set-up value, so the gap is 0.019 x 30 / 0.00476 = 120, and the room 150 + 0.25 x 0.12 x 30 / 0.00476 = 339."""
        flux = .05 / 10.5; s = C.create_string_buffer(SIZE['dc']); c = DCfg(dt=1 / 15000, max_speed=100., r=.12, flux=flux, emf_lim=S.CHECK['emf'], r_tol=S.CHECK['r_tol'], pp=7, jump_n=10, emf_n=30, sum_n=10)
        self.assertEqual((S.CHECK['r_mid'], S.CHECK['r_tol'], S.CHECK['emf']), (1.2, .25, 150.)); self.assertAlmostEqual(LIB.dc_room(C.byref(c), 30.), 339, delta=1); self.assertAlmostEqual(.039 * 30 / flux, 245.7, 1)
        for lim, tol, gap, why in ((196., 0., 246., 2), (S.CHECK['emf'], S.CHECK['r_tol'], 120., 0), (S.CHECK['emf'], S.CHECK['r_tol'], 345., 2)):
            c.emf_lim, c.r_tol = lim, tol; LIB.dc_init(s, C.byref(c)); self.assertEqual([LIB.dc_judge(s, 0., gap, 30., 0.) for _ in range(40)][-1], why)

    def test_fast_push_is_not_a_slip_at_the_drives_own_rate(self):
        """Elbow pushed to 21 rad/s: 168 rad/s at the motor, limit 140. Judged once per ms, 0.168 rad is past 0.140 + 0.02: a false slip, which cost arrangement b four removals in the first
        hard-push count. The drive judges 15 times per ms: 0.0112 rad against 0.0093 + 0.02."""
        def go(khz, need, w):
            c = DCfg(dt=1e-3 / khz, max_speed=140., r=.1, flux=.005, emf_lim=1e9, pp=7, jump_n=need, emf_n=9, sum_n=9); s = C.create_string_buffer(SIZE['dc']); LIB.dc_init(s, C.byref(c))
            return [LIB.dc_judge(s, math.remainder(w * n * 1e-3 / khz, 2 * math.pi), 0., 0., 0.) for n in range(int(50 * khz))][-1]
        self.assertEqual((go(1, 3, 168.), go(15, 10, 168.), go(15, 10, 27. * 8)), (1, 0, 0))

    def test_dead_time_by_hand(self):
        """x1 board: 875 ns lost once per 1/15000 s cycle at 36 V is 0.47 V per phase; as a rotating voltage 4/pi of that, over 7.62 mWb: 79 rad/s. The check used to blame this on the motor.
        Maker's code, arm holding still: the shoulder's gap falls by about that much when the check allows for it."""
        hand = 4 / math.pi * 875e-9 * 15000 * 36 / (.08 / 10.5); self.assertAlmostEqual(hand, 79, delta=1); u = S.unit('development', 0, 'arm')
        got = [S.run(S.case('arm', 'moteus', 'f', u, S.PLANS['arm']['hold'], .6, armed=False, checks=dict(S.CHECK, emf=1e9, sum=1e9, r_tol=0., r_mid=1., dead=d)), trace=0)['dc_emf'][0] for d in (0., 1.)]; self.assertAlmostEqual(got[0] - got[1], hand, delta=.15 * hand)

    def test_dead_current_reading(self):
        def dead(n, a, i, v):
            if n >= 2000: i[0] = 0.
        n, why = self.motor(dead); self.assertEqual(why, 3); self.assertLess((n - 2000) * self.DT, 20e-3)      # the 20 A phase passes the 9 A limit within half an electrical turn, 9 ms


class Models(unittest.TestCase):
    def count(self, **k):
        kind = k.pop('kind', 'arm'); p = sp.run([str(S.WORK / f'count_{kind}'), f'arm={int(kind == "arm")}', *(f'{a}={b}' for a, b in k.items())], capture_output=True, text=True, check=True); return [json.loads(l) for l in p.stdout.splitlines()]
    CALM = dict(bump_h=0, pause_h=0, block_h=0, spike_h=0, bad_h=0, wire_h=0, wrong_load=0)

    def test_counter_finds_every_planted_false_removal(self):
        """Positive control: a count of zero means something only if a real one would have been counted."""
        r = self.count(hours=.3, plant_drop_h=60, **self.CALM)[0]['incidents']; n = len(r['old']); self.assertGreater(n, 8)
        for a in 'abcd': self.assertEqual((a, sum(x[4] for x in r[a])), (a, n))
        self.assertEqual((len(r['f']), sum(x[4] for x in r['f'])), (n, 0))        # f holds and brakes instead: the vote

    def test_the_push_that_made_the_first_program_let_go(self):
        """Development machine 66, 479 s: pushed off its speed, paused, and 66 ms later the first program took torque away. None of the others does."""
        r = self.count(stream=21, unit0=66, hours=.136, faster=5)[0]['incidents']; x = [z for z in r['old'] if abs(z[0] - 479.0) < .1]; self.assertEqual([z[4] for z in x], [1]); self.assertAlmostEqual(x[0][6], 66, delta=5)
        for a in 'abcdf': self.assertEqual((a, sum(z[4] for z in r[a])), (a, 0))

    def test_the_motor_that_fooled_the_check_inside_the_drive(self):
        """Fresh machine 17 of the first count. Its elbow motor differs enough from the data sheet to show 196 rad/s of winding-voltage gap while healthy. With one flat limit of 196, b and f
        took its torque 8 times in an hour. With the room that grows with current it is left alone."""
        old = dict(stream=23, unit0=17, hours=.07, only=36, r_hi=.25); first = self.count(**old, emf0=196, r_tol=0, r_mid=1)[0]; now = self.count(**old)[0]; self.assertGreater(first['gap'][1], 196); self.assertLess(max(now['share']), .8)
        for a in 'bf': self.assertGreater(sum(z[4] for z in first['incidents'][a]), 0); self.assertEqual((a, sum(z[4] for z in now['incidents'][a])), (a, 0))
        self.assertEqual(S.load('history')['first']['per_machine'], [8, 1, 1])

    def test_too_wrong_a_resistance_does_stop_the_arm(self):
        """The check has a real edge, and the counter can reach it. The second count could not: no motor it could draw came near its limit. Here every motor's winding is 2.5 to 3.5 times its set-up value."""
        r = self.count(stream=21, unit0=1200, units=4, hours=.1, only=36, r_lo=1.5, r_hi=2.5); self.assertGreater(sum(z[4] for x in r for z in x['incidents']['b']), 0)

    def test_a_lost_order_ages(self):
        """The counter kept one age for all joints. An order lost on the way to one drive was then replayed as if new: at 4 rad/s the target jumps back 4 x 0.004 = 0.016 rad, or 0.016 x 540 = 8.6 N.m
        at the shoulder, over the 8 N.m limit. That made f look as if lost messages defeated it: 171 removals in 20 hours at 3 lost in 100. A drive carries an old order on, and so does the counter now."""
        self.assertGreater(4 * .004 * 540, 8); r = self.count(stream=21, unit0=1200, units=4, hours=.3, only=36, loss=.03); self.assertEqual(sum(z[4] for x in r for z in x['incidents']['f']), 0)

    def test_pushes_arrive_at_the_stated_rate(self):
        n = sum(r['bumps'] for r in self.count(hours=.5, units=4, faster=5)); self.assertLess(abs(n - 200), 4 * math.sqrt(200))

    def test_fall_after_a_torque_cut_by_hand(self):
        """Heavy joint at rest, level. Torque goes and the brake is ordered together; it grips 20 ms later. Load 17.6 kg x 0.1 m x g = 17.27 N.m, friction 0.41 N.m (gears unloaded),
        inertia 0.176 + 0.024 + 64 x 0.00031 = 0.220 kg.m2. a = 76.7 rad/s2: 0.88 deg and 1.53 rad/s at 20 ms. Brake 37.8 N.m: 95.2 rad/s2: another 0.71 deg. Sum 1.59 deg."""
        u = S.unit('development', 3, 'heavy'); u['mass'] = u['com'] = [1.]; u['joints'][0]['fric'] = 1.; c = S.case('heavy', 'moteus', 'd', u, S.PLANS['heavy']['hold'], .75, sup=dict(false_stop_t=.5, false_stop_joint=0)); r = S.run(c); self.assertEqual(r.err, '')
        k = r.tr['t'] >= .5; got = math.degrees(np.ptp(r.tr['q'][k][:, 0])); self.assertAlmostEqual(got, 1.59, delta=.25)

    def test_supply_wire_cut_while_lowering(self):
        """The falling load drives the motor, which pumps up a supply that nothing drains. First design: 71 V, hand 40 cm too far. The drive now shorts its windings 8 V above the battery.
        By hand: 24 J of the 17.6 kg load falling 0.14 m would lift 1.7 mF from 42 V to 173 V, so 50 V (0.6 J) is reached almost at once."""
        f = lambda e: math.sqrt(42**2 + 2 * e / 1.7e-3); self.assertAlmostEqual(f(17.6 * 9.81 * .14), 173, delta=1); self.assertAlmostEqual(.5 * 1.7e-3 * (50**2 - 42**2), .63, 2)
        r = Y.one('f', 'heavy', 0, 'lower', .34, 'drive supply wire cut', 0, stream='development'); self.assertNotIn('error', r); self.assertLess(r['volts'], 54); self.assertLess(r['extra_mm'], 60); self.assertTrue(r['still'])
        x = S.load('faults_heavy_first')['table']['f']['drive supply wire cut']; self.assertGreater(x['worst_volts'], 70); self.assertGreater(x['lower_mm'], 400)

    def test_push_against_real_drive_code_moves_the_joint_but_not_the_two_new_checks(self):
        """The mechanism. moteus code, arm holding, 30 N on the hand for 150 ms. Position error grows at least fivefold on the elbow; what the drive does still matches its orders."""
        u = S.unit('development', 0, 'arm'); go = lambda push: S.run(S.case('arm', 'moteus', 'f', u, S.PLANS['arm']['hold'], .8, armed=False, checks=dict(emf=1e9, sum=1e9), push=push), trace=0)
        calm, hit = go(None), go(dict(t=.45, dur=.15, n=30, angle=-1.2)); self.assertEqual(calm.err + hit.err, ''); self.assertGreater(hit['m_track'][1], 5 * calm['m_track'][1]); self.assertGreater(hit['m_track'][1], S.LIM['arm']['track'][1])
        for i in range(3): self.assertLess(hit['m_law'][i], .5 * S.LIM['arm']['law'][i]); self.assertLess(hit['m_cross'][i], .6 * S.LIM['arm']['cross'][i])


class DriveFaults(unittest.TestCase):
    """One development machine each, real drive code."""
    def one(self, *a): r = Y.one(*a, stream='development'); self.assertNotIn('error', r); return r
    def test_revision_e_brakes_with_its_windings_when_its_own_program_sees_the_slip(self):
        """Its controller notices a slipped sensor before our added check does, and switched off. The falling load then went up to 109 mm further. That was a line missing from our wrapper, not the board."""
        r = self.one('e', 'heavy', 0, 'lower', .34, 'motor angle sensor slips', 0); self.assertLess(r['extra_mm'], 15); self.assertIsNotNone(r['drive_check_ms'])
    def test_a_drive_that_lost_its_host_stops_promptly(self):
        """By hand: 6.2 rad/s at the joint is 7.9 motor turns/s. At the factory's 50 turns/s2 it coasts for 0.16 s and 0.49 rad, 196 mm at the hand. At 2000, 4 ms and 5 mm."""
        v = 6.2 * 8 / (2 * math.pi); self.assertAlmostEqual(400 * .5 * 6.2 * v / 50, 196, delta=2); self.assertAlmostEqual(400 * .5 * 6.2 * v / S.ACCEL, 4.9, delta=.1)
        self.assertEqual(S.case('heavy', 'moteus', 'f', S.unit('development', 0, 'heavy'), S.PLANS['heavy']['hold'], .1)['joints'][0]['options']['servo.default_accel_limit'], 2000.); self.assertLess(self.one('f', 'heavy', 0, 'lower', .34, 'bus cable cut', 0)['extra_mm'], 25)
    def test_broken_fault_wire(self):
        r = self.one('f', 'heavy', 0, 'lower', .34, 'fault wire breaks', 0); self.assertIsNone(r['torque_off_ms']); self.assertLess(r['extra_mm'], 5); self.assertLess(r['notice_ms'], 5)
    def test_a_low_voltage_setting_hides_a_cut_supply_wire(self):
        """The drive's own braking begins 3 V below servo.max_voltage and holds the voltage there. Set 6.4 V above the battery it holds +3.4 V, and our check at +8 V never fires."""
        d = S.load('voltage')['worst']; self.assertLess(d['10.0']['notice_worst_ms'], 30); self.assertGreater(d['6.4']['notice_worst_ms'], 100); self.assertLess(d['6.4']['highest_v'], 42 + 8); self.assertGreater(d['10.0']['highest_v'], 42 + 8)


class Statistics(unittest.TestCase):
    def test_limits_by_machine(self):
        """2,500 clean machine-hours. If every removal comes alone: below 0.60 per 500 h. If a bad machine removes 8 times an hour, as one did, eight times that. The share of bad machines is below 3.0 / 2,500.
        For 8, 1 and 1 removals on three of 320 machines the limit is far above the 27 that independent events would give."""
        self.assertAlmostEqual(Y.clustered([], 2500), .599, 3); self.assertAlmostEqual(Y.clustered([], 2500, 8), 4.793, 3); self.assertAlmostEqual(1 / Y.share(0, 2500), 835, delta=1); self.assertAlmostEqual(Y.clustered([1] * 4, 500), Y.upper(4, 500), 6)
        self.assertGreater(Y.clustered([8, 1, 1], 320), 40); self.assertAlmostEqual(Y.upper(10, 320), 26.5, 1)
    def test_limits(self):
        """Zero events in H hours: the rate is below 2.996/H with 95 % confidence."""
        self.assertAlmostEqual(Y.upper(0, 500), 2.9957, 3); self.assertAlmostEqual(Y.upper(4, 500), 9.1535, 3); self.assertAlmostEqual(K.clean_hours(.6), 2496.4, 0)
        for k in (0, 3): self.assertAlmostEqual(Y.weighted({1: k}, 500)['upper_95'], Y.upper(k, 500), 6)
        self.assertGreater(Y.weighted({1: 0, 5: 0}, 100)['upper_95'], 14.9)          # speeding up pushes must not shrink the limit for everything else
    def test_risk_model_mark_by_hand(self):
        """Harms saved per branch divided by the chance that a brake fails: 0.00632 / 0.01 = 0.632, the 0.6 in FAULTTREE.md. The supply card unloads 16/6 joints and has no such simple form: 0.22."""
        self.assertAlmostEqual(K.hand_limit(K.T.LIKELY), .632, 3); self.assertAlmostEqual(K.T.false_stop_limit(K.T.LIKELY, K.T.R24, 'bought+reset', **K.T.CHEAP), K.hand_limit(K.T.LIKELY), 6); self.assertAlmostEqual(K.T.false_stop_limit(K.T.LIKELY, K.T.R24, 'bought+cut', **K.T.CHEAP), .221, 3)


class Report(unittest.TestCase):
    def test_copies_are_unchanged(self):
        for l in (S.HERE / 'snap/SHA256SUMS').read_text().splitlines():
            h, f = l.split()
            if (S.HERE / 'snap' / f).exists(): self.assertEqual((f, hashlib.sha256((S.HERE / 'snap' / f).read_bytes()).hexdigest()), (f, h))
    def test_programs_are_those_that_were_counted(self):
        """The fresh machines were opened once, with these exact programs."""
        for l in (S.RES / 'frozen.sha256').read_text().splitlines():
            h, f = l.split(); f = Path(f).name
            if f in ('guard.c', 'guard.h', 'drivecheck.c', 'drivecheck.h', 'count.cpp', 'arm.cpp', 'joint.hpp', 'sim.py'): self.assertEqual((f, hashlib.sha256((S.HERE / f).read_bytes()).hexdigest()), (f, h))

    def test_every_table_row_and_headline_number_comes_from_the_results(self):
        from independent.commercial.studies.guard import report
        doc = (S.bm.TOP.parents[1] / 'docs/independent-commercial/topics/GUARD.md').read_text()
        for name, g in report.TABLES.items():
            for row in g(): self.assertIn(row, doc, name)
        self.assertNotIn('{{', doc); R = S.load('risk'); c = R['clean_hours']; m = R['clean_machines']['reset_lead']; t = S.load('third_sum'); h = S.load('history')
        for x in (f"{c['reset_lead']['0']:,.0f}", f"{c['supply_card']['0']:,.0f}", '0.632', '0.221', f"{m['1']['clean_machines_needed']:,.0f}", f"{m['3.3']['clean_machines_needed']:,.0f}", f"{m['8']['clean_machines_needed']:,.0f}", f"{h['first']['limit_by_machine']:.0f}", *(f'{v:.1f}' for v in t['rate_limit_if_one_bad_machine_removes'].values())): self.assertIn(x, doc)
    def test_an_arrangement_that_was_not_run_is_not_reported(self):
        """An arrangement left out of a run also shows no events. It must not appear as a clean one."""
        self.assertEqual(sorted(S.load('third_bf')['arrangements']), ['b', 'f']); self.assertEqual(sorted(S.load('third_sum')['arrangements']), ['b', 'f'])


if __name__ == '__main__': unittest.main()
