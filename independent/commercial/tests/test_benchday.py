"""The bench-day kit: hand calculations with a tolerance, what it must refuse, and that the published tables come from the stored result. SPDX-License-Identifier: MIT
Fast: no run of the virtual joint except one of 0.1 s when its library is built. Run: independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_benchday (repository root)"""
import json, math, re, sys, unittest
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT)] * (str(ROOT) not in sys.path)
from independent.commercial.studies.benchday import build, fits, hardware, hidden, judge, kit, player, steps      # noqa: E402
HERE = ROOT / 'independent/commercial/studies/benchday'; PAGE = ROOT / 'docs/independent-commercial/topics/BENCHDAY.md'; N = 15.


def made_up(R=.030, kt=.080, c=.8, f0=.5, f1=.1, Jm=6e-4, G=17., Jl=.18, K=1500., play=.012, tail=0.):
    """A slow and a quick stroke worked out from the equations in fits.py, on paper, without any simulator. -> two Logs and the truth."""
    out = []
    for f in (steps.slow(), steps.fast()):
        x, v = f[:, 0] / N, f[:, 1] / N; w = np.hanning(61); x = np.convolve(np.pad(np.nan_to_num(x), 30, 'edge'), w / w.sum(), 'valid'); v = np.gradient(x, 1e-3); a = np.gradient(v, 1e-3)      # rounded corners: a real shaft has no jumps
        s = np.tanh(v / .02); F = G * np.sin(x) + Jl * a; xm = x + F / K + play / 2 * np.tanh(F / .3); am = np.gradient(np.gradient(xm, 1e-3), 1e-3); T = (F + Jm * N * N * am + s * (f0 + f1 * np.abs(F))) / N; i = T / kt; we = 20 * v * N; t = np.arange(len(x)) * 1e-3 + tail
        P = 1.5 * (R * i * i + kt / 30 * we * i + c * np.abs(i)); z = dict(t=t, mode=0 * t + 10, fault=0 * t, pos=N * xm, vel=v * N, iq=i, id=0 * t, vq=0 * t, vd=0 * t, volt=0 * t + 36, power=P, ta=t, angle=x, tf=t, force=F, coil=0 * t + 1); out.append(kit.Log(z)); tail = t[-1] + 1
    return out


class ByHand(unittest.TestCase):
    def near(self, got, want, share): self.assertLess(abs(got / want - 1), share, f'{got} against {want}')
    def test_resistance_from_power(self):
        """20 A in 30 mohm with 0.8 V of dead time: 1.5 x (0.030 x 400 + 0.8 x 20) = 42 W. The fit must give 30 mohm back."""
        i = np.repeat([5, -5, 12, -12, 20, -20, 30, -30.], 45); P = 1.5 * (.030 * i * i + .8 * abs(i)); self.assertAlmostEqual(P[4 * 45], 42.); self.near(fits.winding(dict(iq=i, power=P, mode=0 * i + 10))[0], .030, .002)
    def test_everything_from_two_strokes(self):
        L = made_up(); z = (0., 0.); kt = fits.magnets(L, (.030, 0))[0]; self.near(kt, .080, .003); self.near(fits.ratio(L, z)[0], N, .012); S = fits.join([fits.smooth(x, z, kt, N) for x in L]); m = fits.mechanics(S, N); g = fits.gear(S)
        for k, want, tol in (('arm_nm', 17., .01), ('arm_j', .18, .03), ('rotor_j', 6e-4, .03), ('f0', .5, .05), ('f1', .1, .08), ('beta', 1., .01)): self.near(m[k][0], want, tol)
        self.near(g['play'][0], .012, .05); self.near(g['stiffness'][0], 1500., .05); self.assertLess(fits.shift(L, z, kt, N, g), 1e-3)
    def test_wrong_ratio_shows(self):
        L = made_up(); [L[k].update(pos=L[k]['pos'] * 12 / 15) for k in (0, 1)]; self.near(fits.ratio(L, (0., 0.))[0], 12., .015)
    def test_a_slip_shows(self):
        """The second stroke starts 8 mrad further on: the creep must read 8 mrad within 1.5."""
        L = made_up(); L[1]['pos'] = L[1]['pos'] + N * .008; S = fits.join([fits.smooth(x, (0., 0.), .08, N) for x in made_up()]); self.assertAlmostEqual(fits.shift(L, (0., 0.), .08, N, fits.gear(S)), .008, delta=1.5e-3)
    def test_brake_slip(self):
        """Slips all at once at 30 A x 0.08 = 2.4 N.m. The rule takes the moment 6 ms before the motion is sure, and the push grows 0.012 N.m a ms, so it reads 0.07 low: 4 % allowed, 5 % is stated."""
        i = np.linspace(0, 45, 300); p = np.where(i < 30, 0., (i - 30) * .1); a = fits.grip(dict(mode=0 * i + 10, iq=i, pos=p), .08, None); self.assertTrue(a['slipped']); self.near(a['brake_nm'][0], 2.4, .04)

    def test_brake_that_gives_before_it_slips(self):
        """Development machine 5042: a closed brake gives like a spring (900 N.m/rad) and creeps before it slips at 2.4 N.m. A fixed "still at rest" limit of 3 mrad read 1.9 N.m."""
        T = np.linspace(0, 4, 260); rate = np.where(T < 2.4, .36 * (T / 2.4)**12, .36 + 8 * (T - 2.4)); p = T / 900 + np.cumsum(rate) * 1e-3; self.assertLess(T[np.flatnonzero(p < .003)[-1]], 2.2)      # the old rule's mistake
        a = fits.grip(dict(mode=0 * T + 10, iq=T / .08, pos=p), .08, None); self.assertTrue(a['slipped']); self.near(a['brake_nm'][0], 2.4, .06)

    def test_a_knock_is_not_a_weak_brake(self):
        """Development machine 5055: in wide play the arm swung into the teeth while the motor pushed 3.95 N.m on a 4.4 N.m brake. 16 N.m on the flange are 1.1 N.m more on the motor shaft, and it slipped. That is no proof of a weak brake: it held 3.95."""
        T = np.linspace(0, 3.95, 260); F = np.zeros(260); p = T / 900; F[-20:] = -16.; p[-20:] += np.linspace(0, .08, 20); a = fits.grip(dict(mode=0 * T + 10, iq=T / .08, pos=p, force=F), .08, None); self.assertFalse(a['slipped']); self.near(a['brake_nm'][0], 3.65, .05)
        b = fits.grip(dict(mode=0 * T + 10, iq=T / .08, pos=p, force=0 * F), .08, None); self.assertTrue(b['slipped'])

    def test_magnets_when_the_winding_reads_low_at_rest(self):
        """Development machines: in motion the winding loses about 20 % more than at rest, and torque per ampere read 2 % high because the value from rest was forced on it. 36 against 30 mohm here; the answer must stay within 0.3 %."""
        self.near(fits.magnets(made_up(R=.036), (.030, .001))[0], .080, .003)

    def test_power_while_the_supply_climbs(self):
        """The drive divides by a supply value smoothed over 0.5 s, and the message gives the raw one. By hand: supply climbing k V/s from 24 V, smoothed value lags by k x 0.5 x (1 - exp(-t / 0.5)). True power 100 W must come back within 0.5 %."""
        t = np.arange(0, 2., 1e-3); k = 6.; raw = 24 + k * t; slow = raw - k * .5 * (1 - np.exp(-t / .5)); L = dict(t=t, volt=raw, power=100. * slow / raw)
        self.assertGreater(abs(L['power'] / 100 - 1).max(), .05); self.assertLess(abs(fits.true_power(L) / 100 - 1).max(), .005)

    def test_energy_that_comes_back(self):
        """17.28 N.m x (1 - cos 1.2) = 11.0 J on the way down; 2 x 1.2 mF from 24 to 46 V takes 1/2 x 0.0024 x (46^2 - 24^2) = 1.85 J. The warning in steps.py must say both."""
        self.assertAlmostEqual(steps.NAME['arm_nm'] * (1 - math.cos(1.2)), 11.0, delta=.1); self.assertAlmostEqual(.5 * .0024 * (46**2 - 24**2), 1.85, delta=.01); self.assertIn('11 J', steps.CLAMP); self.assertIn('1.9 J', steps.CLAMP)


class Never(unittest.TestCase):
    def test_nothing_moves_without_a_yes(self):
        class Link:
            made_by = 'test'; sent = 0
            def play(self, f, l, z): Link.sent += 1; return dict(rows=[[0.] * 16] * 60, why=None)
        for yes in (None, lambda s: False, lambda s: 'yes', lambda s: 1):
            s = kit.Session(Link(), yes); s.do('look'); n = Link.sent
            with self.assertRaises(kit.NotDone): s.do('winding')
            self.assertEqual(Link.sent, n)
    def test_only_the_exact_sentence(self):
        w = steps.BY['winding']; import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()): self.assertFalse(hardware.ask(w, lambda _: 'yes')); self.assertFalse(hardware.ask(w, lambda _: hardware.SENTENCE.format('slow'))); self.assertTrue(hardware.ask(w, lambda _: hardware.SENTENCE.format('winding'))); self.assertFalse(sys.stdin.isatty() or hardware.ask(w))
    def test_a_failed_step_stops_the_day(self):
        class Link:
            made_by = 'test'
            def play(self, f, l, z): return dict(rows=[[0.] * 16] * 60, why='fault' if len(f) > 200 else None)
        s = kit.Session(Link(), lambda s: True); s.do('look'); s.do('winding'); self.assertIsNone(s.do('first')); self.assertIn('did not pass', s.why['first'])
    def test_every_moving_step_says_nobody_is_near(self):
        for s in steps.LIST: self.assertTrue(not s.moves or any('Nobody is within reach' in b for b in s.before), s.id)
    def test_limits_close_the_brake(self):
        """The motor turns 1 rad where 0.2 is allowed: from the next frame on the brake is closed, and the last frames are stop orders."""
        p = player.Player(steps.first(), dict(turn=.2), (0., 0.)); r = dict(pos=0., vel=0., fault=0, volt=36.); p.next(None); self.assertEqual(p.next(r)[7], 1); f = p.next(dict(r, pos=1.)); self.assertEqual(f[7], 0); self.assertEqual(p.why, 'turn'); k = [f]
        while (g := p.next(r)) is not None: k.append(g)
        self.assertEqual(k[-1][6], 0); self.assertTrue(all(g[7] == 0 for g in k))
    def test_orders_stay_in_bounds(self):
        for s in steps.LIST:
            if s.frames:
                for f in (x for x in ([s.frames()] if not isinstance(s.frames(), list) else s.frames()) if isinstance(x, np.ndarray)): self.assertLessEqual(np.nanmax(np.abs(f[:, 5])), 4.5); self.assertLessEqual(np.nanmax(np.abs(np.nan_to_num(f[:, 0]))) / N, 1.25)
    def test_the_kit_knows_no_simulator(self):
        for n in ('kit', 'steps', 'fits', 'player', 'judge', 'hardware'):
            t = (HERE / f'{n}.py').read_text(); self.assertFalse(re.search(r'^\s*(from|import)\s.*\b(hidden|joint|rig|score|bench)\b(?!day)', t, re.M), n); self.assertNotIn('sealed.json', t)
    def test_a_talking_bench_is_caught(self):
        p = kit.Pipe.__new__(kit.Pipe); import io; p.p = type('P', (), dict(stdin=io.StringIO(), stdout=io.StringIO('{"rows": [], "kind": "weak brake"}\n')))
        with self.assertRaises(kit.Leak): p.ask(dict(op='play'))


class Judging(unittest.TestCase):
    def test_three_way_mark(self): self.assertEqual([judge.mark(v, 1, 2) for v in ((1.5, .1), (1.95, .1), (2.5, .1), (.5, .1), (1.5, math.inf))], ['PASS', 'CANNOT TELL', 'OUTSIDE', 'OUTSIDE', 'CANNOT TELL'])
    def test_maker_message(self):
        """10 rad and 6.2832 rad/s at the motor are 1.5915 turns and 1 turn/s in the maker's units."""
        try: d = hardware.Drive(None, None, None)
        except Exception as e: self.skipTest(f'maker library: {e}')
        got = {}; d.c.make_position = lambda **k: got.update(k); d.order([10., math.tau, .5, 1., 1., 2., 10, 1], 0.); self.assertAlmostEqual(got['position'], 1.591549, 5); self.assertAlmostEqual(got['velocity'], 1.); self.assertEqual((got['feedforward_torque'], got['maximum_torque']), (.5, 2.)); d.order([math.nan, 0, 1, 0, 0, 2, 10, 0], 5.); self.assertTrue(math.isnan(got['position']))
    def test_the_whole_way_through_the_makers_messages(self):
        """The real-drive link against a made-up drive that speaks bytes: frames built and read by the maker's own library. The answer is put together by hand from docs/protocol/registers.md. 0.5 turns must arrive as 3.1416 rad, the last frame must be a stop, and the brake coil must end closed."""
        import struct; from independent.commercial.openstack.interface.core import Frame
        class Wire:
            def __init__(self): self.t = 0.; self.out = []; self.box = []
            def now(self): return self.t
            def wait_until(self, t): self.t = t
            def send(self, f): self.out += f; self.box = [Frame('canfd', b'\x21\x00\x0a\x2f\x01' + struct.pack('<3f', .5, .25, .1) + b'\x2e\x04' + struct.pack('<2f', 3., .5) + b'\x2d\x07' + struct.pack('<f', 12.) + b'\x2d\x0d' + struct.pack('<f', 24.) + b'\x22\x0e\x19\x00', 0x100)]
            def poll(self): b, self.box = self.box, []; return [(self.t, f) for f in b]
        w, coil = Wire(), []; d = hardware.Drive(w, coil.append, lambda: (-1.57, 0., .2, 0.)); r = d.play(steps.rest(50), dict(turn=1e9, speed=1e9, joint=1e9), (0., 0.)); L = kit.log(r['rows'], r['why']); self.assertIsNone(L.why); self.assertGreaterEqual(len(L.t), 49)
        for c, x in (('pos', math.pi), ('vel', math.pi / 2), ('iq', 3.), ('id', .5), ('power', 12.), ('volt', 24.), ('mode', 10), ('fault', 0), ('angle', -1.57), ('force', .2)): self.assertAlmostEqual(L[c][-1], x, 5, c)
        self.assertEqual(coil[0], True); self.assertIs(coil[-1], False); self.assertEqual(w.out[-1].data[:3], b'\x01\x00\x00'); self.assertTrue(all(f.id == 0x8001 and len(f.data) <= 64 for f in w.out)); self.assertIn(struct.pack('<f', 1.), w.out[0].data)
        d = hardware.Drive(w, coil.append, lambda: (-1.57, 0., 99., 0.)); self.assertEqual(d.play(steps.rest(50), dict(turn=1e9, speed=1e9, joint=1e9), (0., 0.))['why'], 'force'); self.assertIs(coil[-1], False)
    def test_a_brake_that_held_is_not_called_weak(self):
        """Development machine 5032: weak magnets, so the test only pushed 2.8 N.m. The brake held all of it. That is 'cannot tell', not 'too weak'."""
        self.assertEqual(judge.brake_mark((2.8, .08), False), 'CANNOT TELL'); self.assertEqual(judge.brake_mark((3.9, .1), False), 'PASS'); self.assertEqual(judge.brake_mark((2.6, .1), True), 'OUTSIDE')
        d = dict(why=dict(grip='turn')); quiet = dict(kt='PASS'); say = lambda m: [s for _, c in judge.suspects(d, {}, {}, dict(brake_slipped=True), dict(quiet, brake_nm=m)) for s in c]
        self.assertIn('weak brake', say('OUTSIDE')); self.assertNotIn('weak brake', say('PASS'))
    def test_named_sign_before_a_stopped_step(self):
        """The same machine: 'torque per ampere is off' must be named before the vague 'step fast ended'."""
        out = judge.suspects(dict(why=dict(fast='fault')), {}, {}, {}, dict(kt='OUTSIDE')); self.assertEqual(out[0][1][0], 'weak magnets')
    def test_values_from_a_bad_instrument_are_withheld(self):
        """Development machines 5044 and 5054: with a bent flange the arm weight, and with another gear form play and friction, were stated with a range and were wrong."""
        v = dict.fromkeys('r_ohm kt arm_nm arm_j stiffness play f0 f1 beta rotor_j'.split(), (1., .1)); self.assertEqual(set(judge.withhold(v, dict(beta='OUTSIDE'), {})), {'arm_nm', 'arm_j', 'stiffness', 'f0', 'f1'}); self.assertEqual(set(judge.withhold(v, {}, dict(twist_left_rad=.002))), {'play', 'stiffness', 'f0', 'f1', 'beta'}); self.assertEqual(judge.withhold(v, {}, dict(twist_left_rad=.0002)), {})
    def test_noise_on_the_supply_withholds_the_resistance(self):
        """Selection machine 5130: the supply jumped, and the resistance was stated 21 % low."""
        v = dict(r_ohm=(.028, .003), kt=(.08, .001)); self.assertEqual(set(judge.withhold(v, {}, dict(volt_jumps_v=8.))), {'r_ohm'}); self.assertEqual(set(judge.withhold(v, {}, dict(sag_v=.2))), set())
    def test_which_instrument_is_wrong(self):
        """The arm is 17.28 N.m by weight. Flange says 17.3: the flange is right, so the drive misreads its current, and that overturns the advice. Flange says 19.7: the flange is bent, and the drive is not judged."""
        for arm, want, hit in ((17.3, 'drive misreads', True), (19.7, 'bent flange', False)):
            m = dict(beta='OUTSIDE', kt='PASS', ratio='PASS'); s = judge.suspects(dict(why={}), dict(arm_nm=(arm, .2), beta=(1.14, .03)), {}, {}, m); self.assertEqual(s[0][1][0], want)
            a = judge.advice(dict(answer='STOP', marks=m, seen=s, suspects=s[0][1]), {}, []); self.assertEqual('OVERTURNED' in a[0], hit)
    def test_what_overturns_the_advice(self):
        """By hand from marks.json: silence over 25 ms, two trips on healthy work, more than 25 mm behind. The last two only when all parts passed."""
        ok, bad = (dict(answer=x, marks={}, seen=[], suspects=['weak brake']) for x in ('PASS', 'STOP')); f = lambda o, r, t=(): judge.advice(o, r, list(t))[0][:17]
        self.assertEqual([f(ok, dict(silent_off_ms=18.5, behind_plan_mm=7.)), f(ok, dict(silent_off_ms=26.)), f(bad, dict(silent_off_ms=math.inf)), f(ok, dict(silent_off_ms=18.5), ('hold',)), f(ok, dict(silent_off_ms=18.5), ('hold', 'plan')), f(bad, dict(silent_off_ms=18.5), ('hold', 'plan')), f(ok, dict(behind_plan_mm=26.)), f(bad, dict(behind_plan_mm=26.))],
                         ['The advice to buy', 'ADVICE OVERTURNED', 'ADVICE OVERTURNED', 'The advice to buy', 'ADVICE OVERTURNED', 'No judgement abou', 'ADVICE IN DOUBT: ', 'No judgement abou'])
    def test_the_stop_board_must_not_cover_for_a_deaf_drive(self):
        """Selection machines 5138 and 5139: the drive ignored silence, our stop board stopped the joint after 51.75 ms, and the kit said "the advice stands" although the prediction was wrong. The drive alone needs 20 ms at most from the last order; 25 ms allows for the probe."""
        o = dict(answer='PASS', marks={}, seen=[], suspects=[], prediction='WRONG'); self.assertIn('OVERTURNED', judge.advice(o, dict(silent_off_ms=51.75), [])[0]); a = judge.advice(o, dict(silent_off_ms=18.5), [])[0]; self.assertNotIn('stands', a); self.assertIn('prediction', a)
    def test_an_uneven_ratio_is_named(self):
        """Selection machine 5126: friction that changes round the turn made the ratio read 13.7 with a range of 2.9. The day stopped, rightly, but the kit gave no reason."""
        out = judge.suspects(dict(why=dict(first='gear ratio reads 13.7, the label says 15')), dict(ratio=(13.7, 2.9)), {}, {}, dict(ratio='CANNOT TELL')); self.assertEqual(out[0][1][0], 'other form')
        self.assertEqual(judge.suspects(dict(why=dict(first='gear ratio reads 12.0, the label says 15')), dict(ratio=(12., .2)), {}, {}, dict(ratio='OUTSIDE'))[0][1], ['wrong gear'])
    def test_a_brake_that_never_grips_in_time_is_named(self):
        """First confirmation set, machine 6013: a brake of 95 ms never reached 2 N.m while we watched. The kit left the value out, said "cannot tell" and went on to lift the arm. The watched time is itself a finding."""
        t = np.arange(0, .2, 1e-3); c = np.where(t < .03, 1., 0.); v = np.where(t < .1, 45., 0.); self.assertAlmostEqual(fits.watched([dict(t=t, coil=c, vel=v)]), 69., delta=2.)
        self.assertEqual(judge.suspects(dict(why={}), {}, {}, dict(brake_later_than_ms=69.), {})[0][1], ['slow brake']); self.assertEqual(judge.suspects(dict(why={}), {}, {}, dict(brake_later_than_ms=20.), {}), [])
    def test_no_lifting_on_an_unproven_brake(self):
        ok = dict.fromkeys(judge.MARKS['pass'], 'PASS'); self.assertTrue(judge.may_lift(dict(answer='CANNOT TELL', marks=dict(ok, r_ohm='CANNOT TELL'))))
        for k in ('brake_ms', 'brake_nm', 'ratio', 'kt', 'beta'): self.assertFalse(judge.may_lift(dict(answer='CANNOT TELL', marks=dict(ok, **{k: 'NOT MEASURED'}))), k)
        self.assertFalse(judge.may_lift(dict(answer='STOP', marks=ok)))
    def test_the_brake_gets_time_to_close(self):
        """First confirmation set, 6053 and 6058: a brake of 100 ms was pushed 60 ms after its coil went off, moved, and was called a brake of 0 N.m. 0.4 s is four times the slowest brake we play. And a push that moves at once proves nothing about the torque."""
        f = steps.grip(); self.assertGreaterEqual(int(np.argmax(np.abs(f[:, 2]) > 0)), 400); T = np.linspace(0, 4, 260); p = np.linspace(0, .5, 260); self.assertIsNone(fits.grip(dict(mode=0 * T + 10, iq=T / .08, pos=p), .08, None))
    def test_a_very_weak_brake_in_the_first_step(self):
        """First confirmation set, 6047: a brake of 1.0 N.m let the arm swing 0.05 rad, and the kit suspected the wiring. The winding step pushes in levels: 0.75 N.m held, 1.08 slipped, so the brake is between them."""
        i = np.repeat([5, -5, 9, -9, 13.], 40); p = np.r_[np.zeros(163), np.linspace(0, .8, 37)]; a = fits.grip(dict(mode=0 * i + 10, iq=i, pos=p), .083, None, levels=True); self.assertTrue(a['slipped']); x, e = a['brake_nm']; self.assertTrue(x - e <= .75 and x + e >= 1.07); self.assertLess(x + e, 1.3)
        self.assertIn('joint', judge.WEAK_FIRST)
    def test_a_good_brake_that_slips_at_its_label(self):
        """Development machine 5074: nothing wrong, the brake slips at 3.7 N.m where 3.6 is allowed. That is "cannot tell" at worst, not "weak brake"."""
        k = judge.brake_mark((3.7, .185), True); self.assertEqual(k, 'CANNOT TELL'); self.assertEqual(judge.suspects(dict(why={}), {}, {}, dict(brake_slipped=True), dict(brake_nm=k)), [])
    def test_draws_differ_and_repeat(self): a, b = (hidden.draw('development', 7, 'weak brake') for _ in (0, 1)); self.assertEqual(a, b); self.assertLess(a['value'], 3.6)


class Published(unittest.TestCase):
    """The page against the stored results."""
    @classmethod
    def setUpClass(c):
        if not (HERE / 'results/confirmation.json').exists(): raise unittest.SkipTest('no confirmation result yet')
        c.r, c.dev, c.sel = (json.loads((HERE / f'results/{s}.json').read_text()) for s in ('confirmation', 'development', 'selection')); c.frozen = json.loads((HERE / 'results/frozen.json').read_text())
    def test_page_tables_come_from_the_result(self): from independent.commercial.studies.benchday import report; t = PAGE.read_text(); self.assertEqual(report.place(t, report.tables()), t); [self.assertNotIn(w, t) for w in ('HEADLINE', 'LEAD\n', 'NOTES')]
    def test_rules_were_frozen_first(self):
        import hashlib; [self.assertEqual(hashlib.sha256((HERE / n).read_bytes()).hexdigest(), h, f'{n} changed after the confirmation machines were drawn: draw new ones') for n, h in self.frozen['rules'].items()]
    def test_every_listed_machine_is_scored_once(self):
        want = [x.split(' ', 1) for x in self.frozen['machines']]; self.assertEqual(sorted((int(n), k) for n, k in want), sorted((x['unit'], x['kind']) for x in self.r['rows'])); self.assertTrue(all(x['sha_as_announced'] for x in self.r['rows']))
    def test_sets_are_apart(self):
        old = json.loads((HERE / 'results/confirmation-first.json').read_text()); u = [x['unit'] for r in (self.dev, self.sel, old, self.r) for x in r['rows']]; self.assertEqual(len(u), len(set(u)))
    def test_counts_again_by_hand(self):
        """Right means |value - truth| within the stated half width, counted again here from the rows."""
        bad = {x['unit'] for x in self.r['rows'] for v in x['values'].values() if (v['truth'] < v['value'] - v['half'] if v['at_least'] else abs(v['value'] - v['truth']) > v['half'])}; self.assertEqual(len(bad), self.r['summary']['machines_with_a_wrong_value']['bad'])


class Live(unittest.TestCase):
    def test_a_sealed_machine_answers_and_does_not_talk(self):
        """0.1 simulated seconds: the maker's control source executed behind the pipe. The arm hangs still, the supply reads what was planted, and only allowed keys come back."""
        if not build.SO.exists(): self.skipTest('library not built: python3 -B -m independent.commercial.studies.benchday.build')
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            m = hidden.draw('development', 1, 'weak brake'); link = kit.Pipe(hidden.seal(d, 'sealed', m)[0]); s = kit.Session(link); L = s.do('look'); link.close()
        self.assertIsNone(L.why); self.assertAlmostEqual(float(np.median(L.volt)), m['more']['bench_v'], delta=.25); self.assertAlmostEqual(s.zero[1], fits.HANG, delta=.01); self.assertFalse(np.any(L.fault))


if __name__ == '__main__': unittest.main()
