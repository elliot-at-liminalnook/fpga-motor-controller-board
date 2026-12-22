"""The supervisor program (studies/watcher): each rule against a known answer, every mistake found on the way, the models against hand calculations.
SPDX-License-Identifier: MIT. OUR SIMULATION, no measurements."""
import ctypes as C, json, math, os, subprocess as sp, tempfile, unittest
from pathlib import Path
import numpy as np
from independent.commercial.studies.watcher import sim as S, study as Y, order as O

N, RING = 6, 16; F, I, U, B = C.c_float, C.c_int, C.c_uint32, C.c_uint8
def st(name, *f): return type(name, (C.Structure,), {'_fields_': list(f)})
Lim = st('Lim', *((k, F) for k in 'track fast over cross lo hi'.split()))
Cfg = st('Cfg', *((k, I) for k in 'joints track_n fast_n over_n cross_n sensor_n volts_n amps_n'.split()), ('tick_s', F), ('coast_s', F), ('silent_n', I), ('host_s', F), ('volts', F), ('amps', F), ('grip_s', F), ('cut_s', F), ('always_cut', I), ('calm_s', F), ('settle_s', F), ('j', Lim * N))
JIn = st('JIn', ('enc_ok', I), ('enc', F), ('cmd_new', I), ('cmd_pos', F), ('cmd_vel', F), ('rep_new', I), ('rep_pos', F), ('rep_tau', F), ('rep_age_s', F), ('fault', I), ('count', U))
In = st('In', ('poll', I), ('volts', F), ('amps', F), ('j', JIn * N))
Out = st('Out', ('reset', B * N), ('brake', B), ('cut', B), ('kick', B))
HOLD, GRIP, NOW = 1, 2, 3
LIB = TMP = None


def setUpModule():
    global LIB, TMP
    S.WORK.mkdir(parents=True, exist_ok=True); TMP = tempfile.TemporaryDirectory(dir=S.WORK); p = Path(TMP.name)
    (p / 'peek.c').write_text('#include "watcher.h"\nunsigned size(void) { return sizeof(wt); }\nunsigned cfg(void) { return sizeof(wt_cfg); }\nunsigned insize(void) { return sizeof(wt_in); }\nint kind(const wt *w) { return w->kind; }\nint why(const wt *w) { return w->why; }\n')
    sp.run(['gcc', '-std=c99', '-O2', '-shared', '-fPIC', '-Wall', '-Wextra', '-Werror', f'-I{S.HERE}', str(p / 'peek.c'), str(S.HERE / 'watcher.c'), '-o', str(p / 'w.so')], check=True); LIB = C.CDLL(str(p / 'w.so'))


def tearDownModule(): TMP.cleanup()


class Bench:
    """Feeds the program one joint moving at a steady 1 rad/s, polled every 4 ms, and lets a test spoil one thing."""
    def __init__(self, joints=1, every=4, joint=None, **k):
        c = Cfg(joints=joints, track_n=2, fast_n=2, over_n=2, cross_n=2, sensor_n=5, volts_n=2, amps_n=3, tick_s=1e-3, coast_s=.02, silent_n=3, host_s=.25, volts=46, amps=30, grip_s=.02, cut_s=5e-3)
        for i in range(joints): c.j[i] = joint or Lim(.08, 1.2, 9., .017, -9., 9.)
        for a, b in k.items(): setattr(c, a, b)
        assert LIB.cfg() == C.sizeof(Cfg) and LIB.insize() == C.sizeof(In), 'layout differs from watcher.h'
        self.w = C.create_string_buffer(LIB.size()); LIB.wt_init(self.w, C.byref(c)); self.n = joints; self.every = every; self.k = 0; self.out = Out(); self.log = []; self.held = None

    def run(self, ticks, change=lambda k, x: None):
        for _ in range(ticks):
            k = self.k; self.k += 1; b = self.braked
            if b is not None and k >= b + 20 and self.held is None: self.held = 1e-3 * k       # the brake has gripped: the joint stands still from here
            t = 1e-3 * k if self.held is None else self.held; x = In(poll=int(k % self.every == 1 % self.every), volts=36., amps=3.)
            for i in range(self.n):
                j = x.j[i]; j.enc_ok = 1; j.enc = t
                if k % self.every == 0: j.cmd_new = 1; j.cmd_pos = t; j.cmd_vel = 1.
                if k % self.every == 2 % self.every: j.rep_new = 1; j.rep_pos = t - (0 if self.held else 1e-3); j.rep_age_s = 1e-3; j.count = k + 1; j.rep_tau = 1.
            change(k, x); LIB.wt_step(self.w, C.byref(x), C.byref(self.out)); self.log.append((LIB.kind(self.w), self.out.brake, tuple(self.out.reset[:self.n]), self.out.cut, self.out.kick))
        return self

    def first(self, what): return next((k for k, z in enumerate(self.log) if what(z)), None)
    kind = property(lambda s: LIB.kind(s.w)); why = property(lambda s: Y.WHY[LIB.why(s.w)])
    braked = property(lambda s: s.first(lambda z: z[1])); reset = property(lambda s: s.first(lambda z: any(z[2]))); cut = property(lambda s: s.first(lambda z: z[3]))


class Rules(unittest.TestCase):
    def test_healthy_joint_runs_and_the_timer_is_fed_every_tick(self):
        b = Bench(3).run(1500); self.assertEqual(b.kind, 0); self.assertTrue(all(a[4] != c[4] for a, c in zip(b.log, b.log[1:])))

    def test_silent_drive_is_reset_only_after_the_brake_grips(self):
        """Three unanswered questions, asked at 401, 405 and 409: decided 2 ms after the third. Reset 20 ms later. The first version reset in the same tick,
        because it measured time since the stop before noting when the stop began."""
        def hush(k, x):
            if k > 400: x.j[0].rep_new = 0
        b = Bench().run(500, hush); self.assertEqual((b.why, b.braked, b.reset), ('drive silent', 411, 431))

    def test_silence_is_noticed_at_every_poll_rate(self):
        """Found on the 500 Hz fault runs: the rule waited 2 ms after the last question, so with a question every 2 ms or faster it never fired. A cut cable
        went unseen in 3 of 12 runs. By hand: silent_n questions, plus one period or 2 ms for the last answer."""
        def hush(k, x):
            if k > 400: x.j[0].rep_new = 0
        for every, n in ((4, 3), (2, 4), (1, 6)):
            b = Bench(every=every, silent_n=n).run(500, hush); self.assertEqual((b.why, every), ('drive silent', every)); self.assertLessEqual(b.braked - 400, every * n + 2); self.assertEqual(Bench(every=every, silent_n=n).run(1500).kind, 0)

    def test_a_blocked_bus_that_recovers_costs_a_pause_not_a_dropped_joint(self):
        def hush(k, x):
            if 400 < k < 415: x.j[0].rep_new = 0
        b = Bench().run(500, hush); self.assertEqual((b.why, b.braked, b.reset, b.kind), ('drive silent', 411, None, HOLD))

    def test_frozen_control_loop_that_still_answers_is_silent(self):
        """The control counter stands still although replies arrive."""
        def stuck(k, x):
            if k > 400: x.j[0].count = 400
        self.assertEqual(Bench().run(500, stuck).why, 'drive silent')

    def test_slipped_encoder_is_caught_by_the_second_reply(self):
        """Half an electrical turn is 0.056 rad at the joint, limit 0.017. Replies at 402 and 406; reset at once."""
        def slip(k, x):
            if k > 400: x.j[0].rep_pos += Y.SLIP / 8
        b = Bench().run(500, slip); self.assertEqual((b.why, b.braked, b.reset), ('angles disagree', 406, 406))

    def test_one_false_angle_reading_is_ignored_whatever_its_size(self):
        """Also while other readings are missing: a small false reading once left a false speed behind, and the reading after it, thrown out as bad, let that speed count twice."""
        for size in (.005, .01, .02, .025, .029, .05, 1., 3.):
            for lost in ((), (451,), (451, 452), (449,)):
                def spike(k, x):
                    if k == 450: x.j[0].enc += size
                    if k in lost: x.j[0].enc_ok = 0
                b = Bench().run(700, spike); self.assertEqual((b.kind, size, lost), (0, size, lost))

    def test_joint_beyond_half_a_turn_at_power_on_is_not_a_fault(self):
        """Found on confirmation units: the program starts from an angle within half a turn, the drive reports the whole angle, and the two differ by 6.283 rad. A real slip there is still caught."""
        def far(k, x): x.j[0].enc += start; x.j[0].cmd_pos += start; x.j[0].rep_pos += start
        def slip(k, x): far(k, x); x.j[0].rep_pos += .06 if k > 400 else 0
        for start in (3., 3.3, -3.3, 9.):
            self.assertEqual((Bench().run(900, far).kind, start), (0, start)); self.assertEqual(Bench().run(500, slip).why, 'angles disagree')

    def test_dead_own_sensor_stops_the_joint(self):
        def dead(k, x):
            if k >= 450: x.j[0].enc_ok = 0
        b = Bench().run(600, dead); self.assertEqual((b.why, b.braked, b.reset), ('own sensor', 454, 474))

    @staticmethod
    def surge(tau, host=True, reply=True, quiet=401):
        """The joint picks up 3 rad/s beyond its command, away from it. tau: what the drive says it is doing."""
        def f(k, x):
            if k > 400:
                x.j[0].enc += 3e-3 * (k - 400); x.j[0].rep_pos += 3e-3 * (k - 401); x.j[0].rep_tau = tau
                if not reply: x.j[0].rep_new = 0
            if not host and k >= quiet: x.poll = x.j[0].cmd_new = x.j[0].rep_new = 0
        return f

    def test_push_is_held_and_runaway_is_cut(self):
        push = Bench().run(425, self.surge(-5.)); self.assertEqual((push.why, push.kind, push.reset), ('too fast', HOLD, None))
        drive = Bench().run(425, self.surge(5.)); self.assertEqual((drive.why, drive.kind), ('too fast', NOW)); self.assertEqual(drive.reset, drive.braked)

    def test_host_pause_does_not_turn_a_swing_into_a_drop(self):
        """Found on selection units: with no questions asked, the drive's last reported torque is old and proves nothing."""
        b = Bench().run(430, self.surge(5., host=False, quiet=386)); self.assertEqual((b.kind, b.reset), (HOLD, None))

    def test_known_gap_a_host_pause_younger_than_10_ms_still_drops_the_joint(self):
        """The rule needs 10 ms without a question before it calls the host quiet. A swing that starts sooner is still taken for a runaway. Not fixed: written down."""
        b = Bench().run(430, self.surge(5., host=False)); self.assertEqual((b.kind, b.reset), (NOW, b.braked))

    @staticmethod
    def brisk(k, x):
        """The joint moves at 3 rad/s towards a limit at 1.2 rad. When the pause begins the plan stops at once; the joint, still in motion, does not."""
        j = x.j[0]; j.enc *= 3; j.rep_pos = j.enc - 3e-3; j.rep_tau = 5.; j.cmd_vel = 3.; j.cmd_pos = min(3e-3 * k, 1.2)
        if k > 402: j.cmd_vel = 0.

    def paused(self, ticks, change=None, **k):
        def both(n, x): self.brisk(n, x); change and change(n, x)
        b = Bench(joint=Lim(9., 1.2, 99., .017, -9., 1.2), **k); return b.run(ticks, both)

    def test_a_pause_in_a_fast_move_stays_a_pause(self):
        """Failure found in review: the plan stops faster than the joint can, `too fast` takes that for a runaway, and the healthy joint loses its motor before the brake grips."""
        old = self.paused(500); self.assertEqual((old.why, old.kind), ('joint limit', NOW)); self.assertLess(old.reset - old.braked, 20)
        new = self.paused(500, calm_s=.04, settle_s=.1); self.assertEqual((new.why, new.kind, new.reset), ('joint limit', HOLD, None))

    def test_the_calmer_rule_still_lets_other_rules_reset(self):
        def slip(k, x):
            if k > 406: x.j[0].rep_pos += .06
        b = self.paused(500, slip, calm_s=.04, settle_s=.1); self.assertEqual(b.kind, NOW); self.assertLess(b.reset - b.braked, 20)

    def test_only_the_guilty_joint_is_reset(self):
        def slip(k, x):
            if k > 400: x.j[1].rep_pos += .06
        b = Bench(3).run(500, slip); self.assertEqual(b.log[-1][2], (0, 1, 0)); self.assertIsNone(b.cut)

    def test_supply_is_cut_when_current_still_flows_after_the_reset(self):
        def shorted(k, x):
            if k > 400: x.amps = 300.
        b = Bench(3).run(500, shorted); self.assertEqual((b.why, b.braked, b.reset), ('supply current', 403, 403)); self.assertAlmostEqual(b.cut, 408, delta=1)

    def test_joint_that_keeps_moving_after_the_brakes_closed_loses_its_motor(self):
        """Pushed off its command: brakes close, the drive keeps holding. Watching starts 40 ms later; half the 0.08 rad limit at 1.1 rad/s takes another 36 ms."""
        def creep(k, x):
            if k > 400: x.j[0].enc += 1e-3 * (k - 400) * 1.1; x.j[0].rep_pos += 1e-3 * (k - 401) * 1.1; x.j[0].rep_tau = -5.
        b = Bench().run(700, creep); self.assertEqual(b.why, 'off command'); self.assertAlmostEqual(b.reset - b.braked, 40 + .04 / 1.1e-3, delta=4)


class Rates(unittest.TestCase):
    def test_upper_limit(self):
        """No event in 1,000 h: 95 % sure of fewer than -ln(0.05) = 2.996 in that time."""
        self.assertAlmostEqual(Y.rate(0, 1000)['upper_95'], 500 * -math.log(.05) / 1000, 6); self.assertAlmostEqual(Y.share(0, 40), 1 - .05**(1 / 40), 6)

    def test_lost_replies_in_a_row(self):
        """One reply in ten lost: three in a row start 900,000 p^3 (1-p) = 810 times an hour. Each stop and re-arming then hides 175 ms, 4 %."""
        r = Y.total(Y.life('heavy', 'sweep', 900, 2, .1, hist=0, loss=.1, bump_h=0, pause_h=0, block_h=0, spike_h=0, bad_h=0, glitch_h=0)); k = r['holds_by'].get('drive silent', 0) + r['drops_by'].get('drive silent', 0); want = 810 * .2 / (1 + 810 * .175 / 3600)
        self.assertLess(abs(k - want), 4 * math.sqrt(want)); self.assertGreater(abs(k - 9 * want), 4 * math.sqrt(9 * want))       # and it is not two in a row

    def test_blocked_bus_and_faster_events(self):
        """Blocks of 4 ms on average stop the joint when they swallow three questions, 8 to 12 ms: exp(-2) - exp(-3) = 8.6 % of blocks. Making events ten times as often must not change the count per event."""
        for faster in (10, 30):
            r = Y.total(Y.life('heavy', 'sweep', 910, 1, 1., hist=0, faster=faster, block_h=20, loss=0, bump_h=0, pause_h=0, spike_h=0, bad_h=0, glitch_h=0)); want = 20 * faster * (math.exp(-2) - math.exp(-3)); k = sum(r['holds_by'].values()) + sum(r['drops_by'].values()); self.assertLess(abs(k - want), 4 * math.sqrt(want), (faster, k, want))


class Joint(unittest.TestCase):
    def test_held_torque_and_fall_until_the_brake_grips(self):
        """17.6 kg at 0.1 m is 17.27 N.m. Motor gone, brake after 20 ms: 1.57 degrees by hand (studies/faults/limits.fall). A second run without the brake must fail."""
        c = Y.broken('heavy', 'moteus', S.unit('development', None, 'heavy'), 'hold', .3, 'healthy stop', 0); r = S.run(c); self.assertFalse(r.err); k = (r.tr['t'] > .25) & (r.tr['t'] < .3); self.assertAlmostEqual(r.tr['tau'][k].mean(), 17.6 * 9.81 * .1, delta=.35)
        load, f, j, jr, tb = 17.27, .4057, .2, 3.1e-4 * 64, .02; a = (load - f) / (j + jr * 1.0965); v = a * tb; hand = math.degrees(a * tb * tb / 2 + v * v / 2 / ((37.8 + f - load) / (j + jr)))
        s = Y.score('heavy', c, r, 0, c['faults'][0]['t']); self.assertAlmostEqual(hand, 1.57, delta=.03); self.assertLess(abs(s['travel_deg'] / hand - 1), .25)
        c['supervisor']['brake_fails'] = [1]; self.assertGreater(Y.score('heavy', c, S.run(c), 0, c['faults'][0]['t'])['travel_deg'], 10 * hand)

    def test_a_lift_the_elbow_cannot_do_ends_in_a_motor_switched_off(self):
        """The maker's code on a healthy arm. A fast 1 kg lift asks the elbow for more than its 30 A; it falls behind and the drive's own error limit (0.12 motor turns = 0.094 rad here) switches the motor off, watched or not. The same lift empty is fine."""
        for load, off in ((0., False), (1., True)):
            r = S.run(S.case('arm', 'moteus', S.unit('development', 1, 'arm'), S.PLANS['arm']['lift'], 1.1, payload=load, sup=dict(watch_only=1, on=0))); self.assertFalse(r.err); self.assertEqual(bool(r['drive_fault']), off); self.assertEqual(r['m_track'][1] > .094, off)

    def test_message_times_match_the_bus_model(self):
        for hz, t in Y.TIMES.items():
            l = S.link(hz, 1); self.assertAlmostEqual(t['snap_ms'], 1e-3 * l['snapshot_typical_us'][0], delta=.12); self.assertAlmostEqual(t['back_ms'], 1e-3 * np.median(l['back_us']), delta=.30)


class Followed(unittest.TestCase):
    """What happens after a stop. The first version of the count did not look."""
    def test_pause_in_a_fast_lift_with_the_makers_code(self):
        """Known answer. Published rules: the pause becomes a reset 14 to 16 ms later, before the 20 ms brake has gripped. With the calmer rule it stays a pause. Lowering was never affected."""
        fix = dict(calm_s=Y.FIX['calm'], settle_s=Y.FIX['settle'])
        for kind, motion, t, lost in (('arm', 'lift', .35, True), ('heavy', 'lift', .3, True), ('heavy', 'lower', .32, False)):
            for k in ({}, fix):
                r = S.run(S.case(kind, 'moteus', S.unit('development', 0, kind), S.PLANS[kind][motion], t + .2, sup=dict(plant_pause_t=t, **k))); self.assertFalse(r.err); self.assertEqual(r['trip_why'], 'joint limit')
                if lost and not k: self.assertTrue(.010 < r['reset_t'] - r['trip_t'] < .020, (kind, r['reset_t'])); self.assertEqual(Y.WHY[int(r['later'])], 'too fast')
                else: self.assertIsNone(r['reset_t'], (kind, motion, k))

    def test_first_count_was_blind_to_it(self):
        """Healthy pauses planted in random moves, nothing else going on. The first count keeps the arm on its plan after a stop and reports no reset at all; the corrected one follows the joint and finds them."""
        q = dict(hist=0, bump_h=0, pause_h=0, block_h=0, spike_h=0, bad_h=0, glitch_h=0, loss=0, wrong_load=0, force_h=120)
        now, old, fixed = (Y.total(Y.life('arm', 'sweep', 3900, 3, .3, **k, **q)) for k in ({}, dict(count=0), Y.FIX)); self.assertGreater(now['planted'][1], 2); self.assertEqual(old['planted'][1], 0); self.assertEqual(fixed['planted'][1], 0)

    def test_one_incident_is_counted_once(self):
        """20 ms bus blocks, 60 an hour: many drops. The arm is stopped, lies still and starts again, so no two of them can be less than a fifth of a second apart, and none is on the clock while it stands."""
        for r in Y.life('arm', 'sweep', 3900, 3, .3, hist=0, bump_h=0, pause_h=0, spike_h=0, bad_h=0, glitch_h=0, loss=0, block_h=60, block_ms=20):
            at = sorted(x[0] for x in r['drops']); self.assertGreater(len(at), 1); self.assertGreater(min(np.diff(at)), .2); self.assertGreater(r['stopped_s'], .15 * len(at))

    def test_fault_wire_against_a_hand_calculation(self):
        """Holding 17.27 N.m, Revision E lets go 0.2 ms into the fault. Free fall until the brake grips, 20 ms after the order: about 4.5 degrees without the wire, 1.6 with it."""
        a, dec = (17.27 - .4057) / (.2 + 3.1e-4 * 64 * 1.0965), (37.8 + .4 - 17.27) / (.2 + 3.1e-4 * 64); rows = [r for r in S.load('wire_heavy')['rows'] if r['motion'] == 'hold' and r['fault'] == 'processor frozen' and r['way'] != 'moteus']; self.assertEqual(len(rows), 8)
        for r in rows: T = 1e-3 * (r['notice_ms'] - r['torque_off_ms'] + 20); v = a * T; self.assertLess(abs(r['travel_deg'] / math.degrees(a * T * T / 2 + v * v / 2 / dec) - 1), .25, r['way']); self.assertEqual(r['notice_ms'] < 2, 'wire' in r['way'])

    def test_dead_supervisor_distance_depends_on_the_brake(self):
        """How far past the plan it goes depends on how long the brake takes, so one figure without the brake time means nothing. The first report gave one: 35 mm."""
        g = {(b, n): max(r['hand_mm'] for r in S.load('dies')['rows'] if r['brake_ms'] == b and r['timer'] == n) for b, n in ((20., 'timer for a 20 ms brake'), (40., 'timer for a 20 ms brake'), (60., 'timer for a 20 ms brake'))}; v = list(g.values()); self.assertGreater(v[1], 2 * v[0]); self.assertGreater(v[2], 1.5 * v[1]); self.assertTrue(all(r['still'] for r in S.load('dies')['rows']))


class Order(unittest.TestCase):
    def test_rail_against_energy(self):
        """Reset and supply cut together, ceramics only. No loss would give sqrt(V^2 + 3/2 L I^2 / C); resistance and diodes must bring the simulation below it, not to half the rise."""
        w = O.spice(O.deck(42., 1.6e-3, 1.6e-3, bulk=False)); top = O.hand(42., w['imax'], O.CER); self.assertLess(w['peak'], top); self.assertGreater(w['peak'] - 42, .4 * (top - 42)); self.assertGreater(w['peak'], 54)
        both = O.spice(O.deck(42., 1.6e-3, 1.6e-3, diode=True)); self.assertLess(both['peak'], 54)

    def test_no_single_order_suits_both_loads_without_the_added_parts(self):
        """Stored results. Cutting first spares the rail from a stuck drive (it eats the capacitors) and not from a braking neighbour (it fills them); together or just after the reset is worst for the stuck drive."""
        a = {(r['volts'], r['load'], r['kit'], round(r['delay_ms'], 1)): r['peak'] for r in S.load('order_rail')['rows']}; b = {(r['volts'], r['kit'], round(r['delay_ms'], 1)): r for r in S.load('order_neighbour')['rows']}; n, both = 'nothing added', 'diode and 1 mF'
        self.assertLess(a[42., 'stuck at full voltage', n, -3.], 43); self.assertGreater(b[42., n, -3.]['peak'], 100); self.assertGreater(a[42., 'stuck at full voltage', n, 0.], 150)
        self.assertLess(max(v for k, v in a.items() if k[0] == 42. and k[2] == both), 51); self.assertLess(max(r['peak'] for k, r in b.items() if k[0] == 42. and k[1] == both), 51)
        for k, r in b.items():
            if r['hand']: self.assertLess(abs(r['peak'] - r['hand']), 1.0, k)

    def test_timer_chain(self):
        g = S.load('order_timers'); self.assertAlmostEqual(g['cut_after_reset_ms']['chain'][0], g['hand_chain_min_ms'], delta=.05); self.assertGreater(g['cut_after_reset_ms']['chain'][0], 3); self.assertLess(g['cut_after_reset_ms']['together'][0], 0)

    def test_short_circuit_current(self):
        for k, r in S.load('order_short')['rows'].items(): self.assertLess(r['peak_a'], 1.01 * r['hand_final_a']); (self.assertLess(abs(r['i2t_a2s'] / r['hand_i2t'] - 1), .15, k) if 'after 0.01 ms' not in k and 'after 0.1 ms' not in k else None)


class Report(unittest.TestCase):
    """Every number WATCHER.md leans on, looked up again in results/."""
    def test_numbers(self):
        text = (S.HERE.parents[3] / 'docs/independent-commercial/topics/WATCHER.md').read_text(); m = S.load('summary'); b = m['brakes_moteus']; o = S.load('order_rail')['rows']; h = [S.load(f'hours_confirmation_{x}') for x in ('arm_250', 'arm_250_fixed', 'arm_500', 'heavy_250', 'heavy_250_fixed')]
        both = max(r['peak'] for r in o if r['kit'] == 'diode and 1 mF' and r['volts'] == 42); bare = max(r['peak'] for r in o if r['kit'] == 'nothing added' and r['volts'] == 42); w = m['wire_heavy']; f = 'stuck at full voltage, reversed'
        for want in (f"{h[0]['drops']['count']} times in {h[0]['hours']:,.0f} hours", *(f"{x['drops']['per_500h']:.1f} ({x['drops']['lower_95']:.1f} to {x['drops']['upper_95']:.1f})" for x in h), f"{h[0]['drops_near_a_push']} of the {h[0]['drops']['count']} drops", f'{both:.0f} V', f'{bare:.0f} V', f"{w[f'Revision E | {f}']['extra_mm']:.0f} mm", f"{w[f'Revision E with a fault wire | {f}']['extra_mm']:.0f} mm",
                     *(f"**{max(v['hand_mm'] for k, v in b.items() if k.endswith('| ' + q)):.0f} mm**" for q in ('10.0', '20.0', '40.0', '60.0')), *(f"{max(v['hand_mm'] for k, v in m['dies'].items() if k.startswith(q)):.0f} mm" for q in ('20.0', '40.0', '60.0')),
                     f"{max(v['notice_ms']['worst'] for k, v in m['faults_moteus_heavy_250'].items() if k.startswith('encoder frozen') and v['notice_ms']):.0f} ms", '0.632', '0.221', '2.04'): self.assertIn(want, text)
        self.assertNotIn('4.5 (7.9)', text)

    def test_intervals_and_shares_are_recomputed(self):
        for x in ('arm_250', 'arm_250_fixed', 'heavy_250', 'heavy_250_fixed'): d = S.load(f'hours_confirmation_{x}'); self.assertEqual(d['drops'], Y.rate(len(d['drops_list']), d['hours'])); self.assertEqual(d['units'], 1000)

    def test_calmer_rule_costs_no_distance_on_real_faults(self):
        """Stored runs of the maker's code: six faults, alone and 5 or 20 ms after a healthy pause."""
        for kind in ('heavy', 'arm'):
            g = {}
            for r in S.load(f'fixcheck_{kind}')['rows']: g.setdefault(tuple(r[k] for k in ('unit', 'pause', 'fault', 'motion', 't', 'joint')), {})[r['way']] = r
            for k, v in g.items(): self.assertLess(v['fixed']['hand_mm'] - v['published']['hand_mm'], 1., (kind, k)); self.assertTrue(v['fixed']['still'])

    def test_break_even_comes_from_the_fault_tree(self):
        d = json.loads((S.HERE.parent / 'faulttree/results.json').read_text())['false_stop_limit_per_500h']; self.assertEqual((d['same_cheap_steps']['bought+reset'], d['as_found']['bought+reset']['r24'], d['same_cheap_steps']['bought+cut']['r24']), (dict(one=1.14, r24=.632, r48=.567), 2.04, .221))


if __name__ == '__main__': unittest.main()
