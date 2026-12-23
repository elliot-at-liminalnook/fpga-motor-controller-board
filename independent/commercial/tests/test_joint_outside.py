"""The parts around the drive: supply branch, brake, both stop boards, sensors, and the numbers of motor and gear. SPDX-License-Identifier: MIT
OUR SIMULATION against hand calculations, against studies/stopspec, and with one part broken at a time. Nothing about hardware."""
import math, unittest
from dataclasses import replace
import numpy as np
from independent.commercial.joint import core, outside
from independent.commercial.joint.host import Job
from independent.commercial.joint.outside import boards, brake, data, sensors, supply, tune
from independent.commercial.joint.outside.contract import Outside, seen                 # noqa: F401  the contract runs here too
from independent.commercial.joint.parts import BoardIn, BranchLines, Fault, Report
H = 50e-6; LOWER = Job('lower', [.5], [[(.55, .4, -.5)]], 1.15); SHORT = Job('short', [.1], [[(.12, .15, 0.)]], .3); T0 = .2
FROZEN = Fault('frozen', T0, 'drive', 'hang')


def bench(board, t1, drive=lambda t, l: {}, brake_=None):
    """Board (and brake) alone, with a drive that answers and pulses unless `drive(t, lines)` says otherwise -> [(t, coil, reset, stop_open, switch, contactor)] """
    board.start(0); board.release(0); out = []; l = br = None; q = 0.; edge = 0.
    for k in range(round(t1 / H)):
        t = k * H; d = dict(pulses=True, answers=True, speed=0., amps=1., volts=37.8, reading=True); d.update(drive(t, l) if l else {}); run = l is None or not (l.reset or l.stop_open); awake = l is None or not l.reset; q += H * d['speed']; edge = t if d['pulses'] and run else edge; tick = k % 20 == 0
        x = BoardIn(t, [edge], [(t, q)] if d['reading'] else [None], [(t, 0.)], [(t, dict(joint=0, joint_rad=0., joint_rad_s=0.))] if k % 40 == 0 else [], [Report(t, 10 if run else 1, 0 if run else 66, q, 0., 0., 0., d['volts'], k + 1)] if tick and d['answers'] and awake else [], d['volts'], d['amps'], d.get('stop', False))
        if brake_: brake_.torque(t, H, l.coil if l else False)
        ls, br = board.step(H, x); l = ls[0]; out.append((t, l.coil, l.reset, l.stop_open, br.switch, br.contactor))
    return out


def when(rows, col, value, after=T0 - 1e-9): return next((1e3 * (r[0] - T0) for r in rows if r[0] >= after and r[col] == value), None)
def words(b): return [w for _, _, w in b.log if w != 'started']


class Branch_(unittest.TestCase):
    def push(self, s, amps, seconds, h=H, lines=None):
        v, out = 37.8, []; c = 1.2e-3; x = math.exp(-h / .01 / c)
        for k in range(round(seconds / h)): n = s.solve(k * h, h, [(v, h / (c * (1 - x)), True)], lines or BranchLines()); end = n + .01 * amps; w = end + (v - end) * x; s.settle(h, [c * (w - v) / h - amps]); v = w; out.append(n)
        return np.array(out), v

    def test_voltage_at_rest_by_hand(self):
        """Ohm: a neighbour that takes 100 W pulls 2.65 A through 20 mohm: 0.053 V. 2 %."""
        s = supply.Branch(neighbour_w=lambda t: 100.); v, _ = self.push(s, 0., .02); self.assertAlmostEqual(37.8 - v[-1], .02 * 100 / 37.75, delta=.002)

    def test_dead_clamp_ends_at_the_diodes(self):
        """20 A with nowhere to go: 2.4 mF rise 8.3 V a ms until the diodes start at 46.75 V, then sit at 46.75 + 20 x 0.66 / 16 = 47.6 V. 0.3 V. Without diodes the voltage just goes on."""
        s = supply.Branch(); s.inject('battery_refuses'); s.inject('clamp_dead'); v, _ = self.push(s, 20., .01); self.assertAlmostEqual(v[-1], 46.75 + 20 * supply.TVS_OHM / 16, delta=.3); self.assertEqual(s.heat, 0.)
        s = supply.Branch(); [s.inject(k) for k in ('battery_refuses', 'clamp_dead', 'diodes_missing')]; v, _ = self.push(s, 20., .005); self.assertAlmostEqual(v[-1], 37.8 + 20 * .005 / 2.4e-3, delta=1.5)

    def test_clamp_peak_does_not_depend_on_the_step(self):
        """The comparator acts inside the exchange step: overshoot is 5 us of 20 A into 2.4 mF, 0.04 V, plus 0.2 V in the lead. The first version was up to 0.8 V late."""
        for h in (100e-6, 50e-6, 25e-6): s = supply.Branch(); s.inject('battery_refuses'); self.push(s, 20., .02, h); self.assertTrue(40.8 < s.top < 41.1, (h, s.top))

    def test_short_trips_the_switch(self):
        """0.05 ohm across the branch: the battery cable's 2 uH lets the current climb at up to 19 A/us, so 160 A pass within some 20 us, and the switch stays open."""
        s = supply.Branch(); s.inject('short', True, .05); self.push(s, 0., 1e-3); self.assertTrue(s.tripped); v, _ = self.push(s, 0., 2e-3); self.assertEqual(s.batt_a, 0.); self.assertLess(v[-1], 1.)

    def test_stuck_parts(self):
        s = supply.Branch(); s.inject('clamp_stuck'); v, _ = self.push(s, 0., .02); self.assertAlmostEqual(s.batt_a, 37.8 / 1.02, delta=.3)
        s = supply.Branch(neighbour_w=lambda t: 100.); s.inject('switch_stuck'); v, _ = self.push(s, 0., .02, lines=BranchLines(switch=False)); self.assertGreater(v[-1], 37.7)
        v, _ = self.push(s, 0., .1, lines=BranchLines(switch=False, contactor=False)); self.assertLess(v[-1], 20.)

    def test_a_dead_branch_does_not_go_below_zero(self):
        """A neighbour that kept taking its watts at 0 V pulled the branch negative, and the drive's own solver stopped with an error."""
        s = supply.Branch(neighbour_w=lambda t: 12.); s.inject('battery_lost'); s.inject('clamp_stuck'); v, _ = self.push(s, 0., .1); self.assertGreaterEqual(v.min(), 0.); self.assertLess(v[-1], .1)

    def test_nothing_is_lost(self):
        """Charge and energy with everything at once: neighbour braking, battery refusing, clamp chopping."""
        s = supply.Branch(neighbour_w=('braking', .002, 600., .02)); s.inject('battery_refuses'); self.push(s, 10., .03); e = s.energy(); self.assertLess(abs(e['battery'] - e['battery_loss'] - e['clamp'] - e['neighbour'] - e['drives']), 2e-3 * e['clamp']); self.assertLess(abs(s.owed), 5.)


class Brake_(unittest.TestCase):
    def grip(self, b, coil_s=1., kind=None):
        k = 0
        while k * H < coil_s: b.torque(k * H, H, True); k += 1
        if kind: b.inject(kind) if isinstance(kind, str) else None
        t0 = k * H
        while b.torque(k * H, H, False) < .9 * b.nm and k * H - t0 < .4: k += 1
        return 1e3 * (k * H - t0)

    def test_times_are_those_of_the_circuit_study(self):
        """studies/stopspec/circuits.json, ngspice: 24.28 to 31.85 ms; minus switch stuck, so a diode only, 90 to 108 ms; plus switch stuck at 24 V, 38 to 81 ms. 4 %."""
        for slow, a, b, c in ((1., 24.28, 89.9, 38.3), (1.2, 31.85, 107.9, 81.)):
            lo = {}
            for drop in brake.circuits.DROP:
                x = brake.PowerOffBrake(4., 28e-3, drop); g = slow * 1e3 * (brake.T90 + x.fall(x.levels[1], x.hold, 68.)); make = lambda: brake.PowerOffBrake(4., 1e-3 * g, drop); y = make(); y.inject('minus_stuck_on'); z = make(); z.inject('plus_stuck_on'); lo[drop] = self.grip(make()), self.grip(y), self.grip(z, 2.)
            pick = min if slow == 1. else max; v = [pick(q[k] for q in lo.values()) for k in range(3)]; self.assertAlmostEqual(v[0], a, delta=.04 * a + .1); self.assertAlmostEqual(v[1], b, delta=.04 * b); self.assertAlmostEqual(v[2], c, delta=.04 * c)

    def test_stop_while_still_opening_is_slower(self):
        """At 0.14 s the coil carries most of 24 V / 9.55 ohm: circuits.json gives 33 to 64 ms. Squeezed, the default, is a settled coil."""
        b = brake.PowerOffBrake(4., 28e-3, squeezed=False); g = self.grip(b, .14); self.assertTrue(33 < g < 65, g); self.assertAlmostEqual(self.grip(brake.PowerOffBrake(4., 28e-3), .14), 28, delta=.3)

    def test_opening(self):
        for worn, ms in ((0., 70), (1., 140)): b = brake.PowerOffBrake(4., 28e-3, squeezed=False, worn=worn); f = [b.torque(k * H, H, True) for k in range(4000)]; self.assertAlmostEqual(f[round(ms * 1e-3 / H) - 1], .4, delta=.05)

    def test_failures(self):
        b = brake.PowerOffBrake(); b.inject('no_grip'); self.assertGreater(self.grip(b), 390); b = brake.PowerOffBrake(); b.inject('weak', True, .4); [b.torque(k * H, H, False) for k in range(2000)]; self.assertAlmostEqual(b.now, 1.6)
        b = brake.PowerOffBrake(); b.inject('does_not_open'); self.assertEqual(b.torque(0., H, True), 4.)


class Boards_(unittest.TestCase):
    def board(self, **k): return boards.StopBoard(1, **k)
    def test_frozen_program_as_in_the_paper(self):
        """STOPBOARD.md, How a stop runs: push ends 4.0 ms after a program freezes. Here brake at 0.23, reset at 3.23 to 4.0; no cut if nothing moves."""
        b = self.board(); r = bench(b, .3, lambda t, l: dict(pulses=False, answers=False) if t >= T0 else {}); self.assertAlmostEqual(when(r, 1, False), .23, delta=.06); self.assertTrue(3.2 < when(r, 2, True) < 4.1); self.assertIsNone(when(r, 4, False))
    def test_only_the_wire_broken_is_a_pause(self):
        """The drive still answers: brake at once, no reset, stop wire after 45 ms."""
        b = self.board(); r = bench(b, .3, lambda t, l: dict(pulses=t < T0)); self.assertAlmostEqual(when(r, 1, False), .23, delta=.06); self.assertAlmostEqual(when(r, 3, True), 45.2, delta=1.); self.assertIsNone(when(r, 2, True))
    def test_still_moving_after_the_reset_cuts_the_branch(self):
        """STOPBOARD.md rule 4: 9 ms after the reset."""
        b = self.board(); r = bench(b, .25, lambda t, l: dict(pulses=False, answers=False, speed=-1.) if t >= T0 else {}); self.assertAlmostEqual(when(r, 4, False) - when(r, 2, True), 9., delta=.6)

    def test_good_cut_does_not_drop_the_main_contactor(self):
        """walk.py expects 0 V a millisecond after a cut. 2.4 mF keep 37 V, so its reading would stop the whole robot each time. Ours looks at the current; a switch that really sticks is still found, if the drive draws."""
        go = lambda stuck, **k: bench(self.board(**k), .25, lambda t, l: dict(pulses=False, answers=False, speed=-1., amps=0. if not stuck and when_cut(l) else 8.) if t >= T0 else {})
        cut = [False]
        def when_cut(l): cut[0] = cut[0] or l.reset; return cut[0]
        self.assertIsNone(when(go(False), 5, False)); cut[0] = False; r = go(False, cut_check='volts'); self.assertAlmostEqual(when(r, 5, False) - when(r, 4, False), 13., delta=1.1); r = go(True); self.assertAlmostEqual(when(r, 5, False) - when(r, 4, False), 13., delta=1.1)

    def test_board_deaths(self):
        """limits.json: frozen processor: brake after 3 ms, reset 45 ms later, cut 4 ms after that, by timer chips alone. Pins let go: walk.py's logic resets and cuts at once, so RESETSTOP's 3 ms between the two are not kept."""
        b = self.board(); b_ = [False]
        def hit(kind, **k):
            b = self.board()
            def f(t, l):
                if t >= T0 and kind not in b.fault: b.inject(kind, True, 0.)
                return k
            return bench(b, .28, f), b
        r, b = hit('processor_frozen'); a = when(r, 1, False); self.assertTrue(2.4 < a < 3.6); self.assertAlmostEqual(when(r, 2, True) - a, 45., delta=.06); self.assertAlmostEqual(when(r, 4, False) - when(r, 2, True), 4., delta=.06)
        for kind in ('processor_dead', 'power_lost'): r, b = hit(kind); self.assertTrue(all(when(r, k, v) < .11 for k, v in ((1, False), (2, True), (4, False))), kind); self.assertIsNotNone(b.first)
        r, b = hit('button'); self.assertLess(when(r, 1, False), .11); self.assertAlmostEqual(when(r, 2, True), 45., delta=.11); r, b = hit('reset_open'); self.assertIn('reset lead voltage wrong', words(b)); r, b = hit('bus_deaf'); self.assertIn('drive silent on the bus, pulses present', words(b))
        v = boards.walk.Joint(broken=('processor', 'dead, pins let go')).look(); self.assertFalse(v['branch']); self.assertFalse(v['hi']); self.assertTrue(v['d1'])      # the paper's own logic, asked directly

    def test_confused_processor_is_found_by_the_question(self):
        b = self.board(); r = bench(b, 1.06, lambda t, l: b.inject('processor_confused') or {} if t >= T0 and 'processor_confused' not in b.fault else dict(pulses=t < .3)); w = words(b); self.assertIn('wrong answer to the robot computer: everything stops', w); self.assertAlmostEqual(when(r, 2, True), 800 + 45, delta=1.)
        self.assertAlmostEqual(when(r, 1, False), 100.2, delta=.2)                                                        # the health timer closes the brake without it

    def test_wire_noise_as_in_the_circuit_study(self):
        """circuits.json: three leads at 50 pF a metre 0.4789 V by hand; noise first counts as pulses at 183 pF a metre in ngspice, 1.48 V. The hand sum reads 9 % high, so it says a little less."""
        self.assertAlmostEqual(boards.wire_noise_v(50.), .4786, delta=.01); self.assertAlmostEqual(boards.wire_noise_v(50., 1), .1646, delta=.005); lim = next(p for p in range(50, 400) if boards.wire_noise_v(p) > 1.48); self.assertTrue(150 < lim < 190, lim)
        for pf, first in ((50., .23), (300., None)):                                                            # broken wire: a quiet cable is noticed, a noisy one hides it
            b = self.board(coupling_pf=pf); r = bench(b, .24, lambda t, l: b.inject('health_open') or {} if t >= T0 and 'health_open' not in b.fault else {}); a = when(r, 1, False); self.assertAlmostEqual(a, first, delta=.11) if first else self.assertIsNone(a)

    def test_drive_without_a_health_wire_is_guarded_too(self):
        """The first version never armed without pulses. Silent on the bus: 8 ms, then a pause; the brake opens at all."""
        b = self.board(health_wire=False); r = bench(b, .3, lambda t, l: dict(answers=t < T0, pulses=False)); self.assertTrue(r[2000][1]); self.assertTrue(7. < when(r, 1, False) < 13., when(r, 1, False))

    def test_healthy_and_planned_stop(self):
        b = self.board(); r = bench(b, .4); self.assertIsNone(b.first); b = self.board(); r = bench(b, .3, lambda t, l: dict(stop=t >= T0)); self.assertLess(when(r, 1, False), .6); self.assertAlmostEqual(when(r, 3, True), 45, delta=1.1); self.assertIsNone(when(r, 2, True)); self.assertIsNone(when(r, 4, False))

    def test_nobody_asks_is_not_silence(self):
        """The paper's rule stopped the joint 8 ms after the ROBOT COMPUTER paused. Its own limit for that is 100 ms."""
        b = self.board(); b.start(0); b.release(0)
        for k in range(round(.36 / H)):
            t = k * H; talk = t < .2 and k % 40 == 0; b.step(H, BoardIn(t, [t], [(t, 0.)], [(t, 0.)], [(t, dict(joint=0, joint_rad=0., joint_rad_s=0.))] if talk else [], [Report(t, 10, 0, 0., 0., 0., 0., 37.8, k + 1)] if talk else [], 37.8, 0.))
        self.assertEqual(words(b)[0], 'robot computer silent'); self.assertAlmostEqual(b.first, .3, delta=.004)

    def test_ringing_after_a_planned_stop_is_not_a_runaway(self):
        """A loaded arm swings 0.02 rad at 15 Hz, up to 1.9 rad/s, on the braked gear. No reset, no cut. One that creeps on at 1 rad/s is caught 60 + 50 ms after the stop."""
        swing = lambda t, l: dict(stop=t >= T0, speed=1.88 * math.cos(math.tau * 15 * (t - T0)) if t >= T0 else 0.); b = self.board(); r = bench(b, .5, swing); self.assertEqual(words(b), ['planned stop: brake']); self.assertIsNone(when(r, 4, False))
        b = self.board(); r = bench(b, .4, lambda t, l: dict(stop=t >= T0, speed=1. if t >= T0 else 0.)); self.assertAlmostEqual(when(r, 2, True), 111., delta=2.5); self.assertAlmostEqual(when(r, 4, False) - when(r, 2, True), 9., delta=1.)

    def test_brake_switch_faults_are_seen_in_the_current(self):
        """0.84 A is healthy. On 24 V for ever it climbs towards 2.51 A and passes 1.45 A after L/R ln(1.67 / 1.06) = 33 ms with the middle guess of the coil; STOPBOARD.md says about 50. A broken coil wire shows at once."""
        c = brake.circuits.coil(80, .5); up = 1e3 * c['l'] / c['r'] * math.log((24 / c['r'] - c['i']) / (24 / c['r'] - 1.45))
        for kind, a, b in (('plus_stuck_on', up - 1, up + 1.6), ('coil_open', 0, 1.1)):
            k = brake.PowerOffBrake(); s = self.board(brakes=[k.pins]); r = bench(s, .3, lambda t, l: k.inject(kind) or {} if t >= T0 and k.mode is None else {}, k); self.assertTrue(a <= when(r, 1, False) <= b, (kind, when(r, 1, False)))


class Sensors_(unittest.TestCase):
    def test_a_reading_is_late_and_small_errors_stay_small(self):
        a = sensors.angle(5); q = lambda t: .3 + 2 * t; e = []
        for k in range(20000):
            t = k * H; a.sample(t, dict(q=q(t))); r = a.read(t)
            if r: self.assertTrue(.00099 < t - r[0] < .0021); e.append(r[1] - q(r[0]))
        self.assertLess(max(map(abs, e)), math.radians(.06) * 1.05 + 4 * math.radians(.015) + math.tau / 8192)
    def test_force_clips_at_its_last_limit(self): f = sensors.force(3); f.sample(0., dict(gear_nm=400.)); self.assertEqual(f.read(.001)[1], 150.); g = sensors.force(3); g.sample(0., dict(gear_nm=20.)); self.assertAlmostEqual(g.read(.001)[1], 20., delta=.2 + .1 + .25 + .1)


class Numbers(unittest.TestCase):
    def test_two_stages_make_the_ratio_and_the_strength_holds(self):
        """3 x 5 = 15. The brake at its strongest puts 4 x 1.75 x 15 = 105 N.m on the gear, under the 240 N.m that broke the 5:1 stage standing still, over the 75 N.m of a 50 N.m force flange."""
        m = data.heavy(); self.assertEqual(m['joint']['gear']['ratio'], 3 * 5); top = 4 * 1.75 * 15; self.assertLess(2 * top, 240); self.assertGreater(top, 1.5 * 50); self.assertLess(top, 1.2 * sensors.FORCE_FS)
    def test_shaft_of_the_kit_by_hand(self):
        """A hexagon turns like G 0.115 a^4 / L: half-inch steel, 76 mm: about 3,100 N.m/rad, twice our guess for the whole gear."""
        k = 79e9 * .115 * .0127**4 / .0762; self.assertAlmostEqual(k, 3100, delta=100); self.assertGreater(k, 1.5 * data.K_GEAR)
    def test_hot_motor_by_hand(self):
        """110 C: copper 1 + 0.00393 x 85 = 1.334, magnets 0.945. The drive still believes the cold values."""
        j = data.heavy()['joint']; data.hot(j, 110.); m, c = j['motor'], j['config']; self.assertAlmostEqual(m['r_ohm'] / .024, 1.334, delta=.001); self.assertAlmostEqual(m['kt_nm_a'] / .083, .9454, delta=.001); self.assertAlmostEqual((m['r_ohm'] + m['path_ohm']) * (1 + c['r_err']), .0271, delta=1e-9); self.assertAlmostEqual(m['kt_nm_a'] * (1 + c['kt_err']), .083, delta=1e-9)
    def test_units_stay_in_the_stated_ranges(self):
        U = [data.heavy(('development', i)) for i in range(200)]; f = lambda g: (min(map(g, U)), max(map(g, U)))
        for g, a, b in ((lambda m: m['brake']['grip_s'], .02428, .03185), (lambda m: m['brake']['nm'], 3.6, 7.), (lambda m: m['joint']['gear']['backlash_rad'], .002, .03), (lambda m: m['joint']['winding_c'], 20, 110), (lambda m: m['supply']['volts'], 31.5, 37.8), (lambda m: m['board']['lapse_ms'], .17, .29)): lo, hi = f(g); self.assertTrue(a <= lo < hi <= b)
    def test_every_number_group_has_a_source(self):
        for k, v in data.SRC.items(): self.assertGreater(len(v), 20, k)


class Together(unittest.TestCase):
    def test_three_drives_on_the_shared_solver(self): p = outside.build([data.heavy(('development', i)) for i in range(3)]); self.assertEqual(len(p['supply'].C), 3); self.assertEqual(len(p['board'].j), 3)
    def test_healthy_machines_keep_their_distance(self):
        """tune.py on development machines: at least a third of every limit is left. Machine 7 came closest of ten."""
        z = tune.look(data.heavy(('development', 7)), tune.JOBS[1]); self.assertEqual(z['stopped'], []); self.assertEqual(z['advice'], [])
        for k in ('track', 'fast', 'over', 'cross'): self.assertLess(z[k], .67 * boards.LIMITS[k], k)
    def test_force_on_the_flange(self):
        """The brake throws more on gear and flange than any work does: a stop at top speed passes 75 N.m, where the 50 N.m flange is destroyed."""
        r = core.run(LOWER, faults=[replace(FROZEN, t=.75)]); top = np.abs(r.trace['j0.gear']).max(); self.assertTrue(75 < top < 150, top)
    def test_force_sensor_only_advises(self):
        """Machine 6 of the development stream was advised about while healthy: gear friction is part of what the flange does not feel. A real offset of 10 N.m is still named."""
        z = tune.look(data.heavy(('development', 6)), tune.JOBS[0]); self.assertEqual((z['advice'], z['stopped']), ([], []))
        with core.Rig(LOWER, faults=[Fault('x', .3, 'force', 'offset', value=10.)]) as r: r.run(); self.assertEqual([w for _, _, w in r.board.advice], ['force sensor and motor torque disagree']); self.assertIsNone(r.board.first)
    def test_motor_drives_a_dead_branch(self):
        """Frozen drive, brake that does not grip, branch cut: the falling arm turns the motor into a generator. The bench's motor solver gave up when a diode's current stayed near 1 nA. native.py cures our own copy of it."""
        r = core.run(replace(LOWER, end=.82), machines=[data.heavy(('development', 2))], faults=[replace(FROZEN, t=.75), Fault('b', .75, 'brake', 'no_grip')]); self.assertGreater(r.trace['j0.q'].size, 1000)
    def test_fall_by_hand_with_these_parts(self):
        """From torque off until the brake begins only gravity and gear friction act: the change of momentum is their sum over time. 5 %; here 0.1 %."""
        T = core.run(replace(LOWER, end=.78), faults=[replace(FROZEN, t=.75)]).trace; t = T['t']; k = (t > .751) & (t < .77); p = data.J_LINK * T['j0.qd'] + data.J_ROTOR * 15 * T['j0.rotor_rad_s']; f = -data.G * np.cos(T['j0.q'][k]) + data.FRIC[0] + data.FRIC[1] * abs(T['j0.gear'][k])
        self.assertAlmostEqual((p[k][-1] - p[k][0]) / (f[:-1].sum() * 2.5e-4), 1., delta=.05)
    def test_a_cut_branch_takes_its_healthy_joints_along(self):
        """STOPBOARD.md: neighbours on a cut branch lose their supply. The frozen joint is braked at once, the others at the cut and never before it. Our first version waited until their voltage had gone, 0.02 to 0.07 s later: brake_with_cut=False."""
        s = Job('short', [.1] * 3, [[(.12, .15, 0.)]] * 3, .4); r = core.run(s, faults=[replace(FROZEN, t=.19, joint=1)]); cut = next(t for t, _, w in r.log if w == 'supply cut'); first = {j: min(t for t, i, w in r.log if i == j and w != 'started') for j in range(3)}
        self.assertAlmostEqual(first[1], .1903, delta=2e-4)
        for j in (0, 2): self.assertAlmostEqual(first[j], cut, delta=1e-4); self.assertEqual(r.trace[f'j{j}.brake'][-1], 4.)
    def test_every_listed_fault_plays(self):
        """No kind in outside.FAULTS is only a name."""
        value = dict(sag=30., short=.5, weak=.5, noisy=3., offset=.02, noisy_cable=60.)
        for part, kinds in outside.FAULTS.items():
            for k in kinds:
                if part in ('angle', 'force') and k == 'offset' or part != 'force':
                    with self.subTest(part=part, kind=k): r = core.run(replace(SHORT, end=.16), faults=[Fault(k, .14, part, k, value=value.get(k, 0.))]); self.assertTrue(np.isfinite(r.trace['j0.q']).all())
    def test_a_hot_brake_stops_later(self):
        """mayr B.8981.EN p. 15, note 2: 30 % less torque above 100 C. Drive frozen at top speed, 4 against 2.8 N.m. By hand from full grip on: energy of arm and rotor = (15 x brake + friction - load) x angle. The arm is still faster than its shaft then, because the gear is springy. The hand value leaves out what the gear itself swallows, so it must come out higher, by at most 25 %. The real temperature of the brake is unknown."""
        far = []
        for nm in (4., 2.8):
            m = data.heavy(); m['brake']['nm'] = nm; r = core.run(LOWER, machines=[m], faults=[replace(FROZEN, t=.75)]); T = r.trace; s = T['j0.rotor_rad'] / data.RATIO; k = int(np.argmax((T['j0.brake'] >= .999 * nm) & (T['t'] > .76))); load = data.G * math.cos(T['j0.q'][k]); joule = .5 * data.J_LINK * T['j0.qd'][k]**2 + .5 * data.J_ROTOR * T['j0.rotor_rad_s'][k]**2; hand = joule / (data.RATIO * nm + data.FRIC[0] + data.FRIC[1] * load - load); self.assertTrue(.75 < abs(s[k] - s[k:].min()) / hand < 1., nm); far.append(400 * (T['j0.q'][np.searchsorted(T['t'], .75)] - T['j0.q'].min()))
        self.assertAlmostEqual(far[1] - far[0], 29., delta=1.)      # quoted in VIRTUALJOINT.md

    def test_an_unknown_kind_is_refused(self):
        for p in ('supply', 'board'):
            with self.assertRaises(KeyError): outside.build([data.heavy()])[p].inject('no such thing')
        for p in ('brakes', 'angles', 'forces'):
            with self.assertRaises(KeyError): outside.build([data.heavy()])[p][0].inject('no such thing')


if __name__ == '__main__': unittest.main()
