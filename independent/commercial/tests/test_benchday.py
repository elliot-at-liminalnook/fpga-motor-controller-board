"""The bench-day kit: hand calculations with a tolerance, what it must refuse, and that the published tables come from the stored result. SPDX-License-Identifier: MIT
Fast: no run of the virtual joint except one of 0.1 s when its library is built. Run: independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_benchday (repository root)"""
import json, math, re, sys, unittest, unittest.mock
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT)] * (str(ROOT) not in sys.path)
from independent.commercial.studies.benchday import build, fits, hardware, hidden, judge, kit, player, record, score, steps      # noqa: E402
HERE = ROOT / 'independent/commercial/studies/benchday'; PAGE = ROOT / 'docs/independent-commercial/topics/BENCHDAY.md'; N = 15.; ARM = (17.28, .26)


def rest_rows(n=60, **k):
    """What a healthy bench answers while nothing happens: drive off, arm hanging, 24 V, a flange that flickers."""
    return [[{**dict(t=i * 1e-3, mode=0, fault=0, pos=0., vel=0., iq=0., id=0., vq=0., vd=0., volt=24., power=0., ta=i * 1e-3, angle=-1.5708, tf=i * 1e-3, force=.01 * (i % 7), coil=0.), **k}[c] for c in kit.COLS] for i in range(n)]


class Quiet:
    """A link that answers every question with rest_rows, and counts."""
    made_by = 'test'
    def __init__(self, **k): self.sent = 0; self.k = k
    def play(self, f, l, z): self.sent += 1; return dict(rows=rest_rows(**self.k), why=None)


def run(p, answers, sensor=lambda i: (-1.5708, .01 * (i % 7), i * 1e-3, i * 1e-3)):
    """Plays a Player to its end against made-up answers -> the frames it sent."""
    out, i, r = [], 0, None
    while (f := p.next(r, *sensor(i))) is not None: out.append(f); r = answers(i, f); i += 1
    return out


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

    def test_power_when_a_step_starts_early(self):
        """Development machines 5201 to 5248: the quick strokes began right after the slow ones, the drive's smoothed supply value still lagged by volts, and torque per ampere read 1.2 % low. Supply climbs 8 V/s for 2 s, then rests at 40 V; the second recording starts 50 ms later. By hand the lag there is still 8 x 0.5 x (1 - exp(-4)) x exp(-0.1) = 3.55 V of 40: 9 %. Carried over, 100 W must come back within 0.5 %."""
        t = np.arange(0, 3.05, 1e-3); raw = 24 + 8 * np.minimum(t, 2.); lag = np.where(t < 2, 4 * (1 - np.exp(-t / .5)), 4 * (1 - math.exp(-4)) * np.exp(-(t - 2) / .5)); P = 100. * (raw - lag) / raw; k, j = t <= 2., t >= 2.05; self.assertAlmostEqual(lag[j][0], 3.55, delta=.03)
        a, b = (dict(t=t[m], volt=raw[m], power=P[m]) for m in (k, j)); self.assertGreater(abs(fits.true_power(b) / 100 - 1).max(), .08); fits.whole_day([b, a]); self.assertLess(max(abs(fits.true_power(x) / 100 - 1).max() for x in (a, b)), .005)
        c = dict(b, t=b['t'] + 60.); c.pop('true'); c['power'] = 0 * c['t'] + 100.; fits.whole_day([a, c]); self.assertLess(abs(c['true'] / 100 - 1).max(), .005)      # a minute later the smoothed value has settled
    def test_brake_from_the_label_only(self):
        """Development machine 5213: the day ended at the brake test, before torque per ampere was measured. A hot motor made 5 % less than the label, and a brake of 2.99 N.m was stated as 3.16 +- 0.16."""
        self.assertGreaterEqual(judge.LABEL_KT, .055); T = np.linspace(0, 4, 260); L = kit.Log({c: 0 * T for c in kit.COLS}, t=T, volt=0 * T + 24, mode=0 * T + 10, iq=T / .083, pos=np.where(T < 3.16, 0., (T - 3.16) * 8)); v = judge.numbers(dict(zero=[0., 0.], arm=ARM, why=dict(grip='turn'), logs=dict(grip=[L])))[0]['brake_nm']; self.assertLess(v[0] - v[1], 2.99); self.assertGreater(v[1], .3)
    def test_energy_that_comes_back(self):
        """17.28 N.m x (1 - cos 1.2) = 11.0 J on the way down; 2 x 1.2 mF from 24 to 46 V takes 1/2 x 0.0024 x (46^2 - 24^2) = 1.85 J. The warning in steps.py must say both."""
        self.assertAlmostEqual(steps.NAME['arm_nm'] * (1 - math.cos(1.2)), 11.0, delta=.1); self.assertAlmostEqual(.5 * .0024 * (46**2 - 24**2), 1.85, delta=.01); self.assertIn('11 J', steps.CLAMP); self.assertIn('1.9 J', steps.CLAMP)


class Never(unittest.TestCase):
    def test_nothing_moves_without_a_yes(self):
        for yes in (None, lambda s: False, lambda s: 'yes', lambda s: 1):
            k = Quiet(); s = kit.Session(k, ARM, yes); s.do('look'); self.assertIsNone(s.why['look']); n = k.sent
            with self.assertRaises(kit.NotDone): s.do('winding')
            self.assertEqual(k.sent, n)
    def test_only_the_exact_sentence(self):
        w = steps.BY['winding']; import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()): self.assertFalse(hardware.ask(w, lambda _: 'yes')); self.assertFalse(hardware.ask(w, lambda _: hardware.SENTENCE.format('slow'))); self.assertTrue(hardware.ask(w, lambda _: hardware.SENTENCE.format('winding'))); self.assertFalse(sys.stdin.isatty() or hardware.ask(w))
    def test_a_failed_step_stops_the_day(self):
        class Link(Quiet):
            def play(self, f, l, z): return dict(rows=rest_rows(), why='fault' if len(f) > 200 else None)
        s = kit.Session(Link(), ARM, lambda s: True); s.do('look'); s.do('winding'); self.assertIsNone(s.do('silence')); self.assertIn('did not pass', s.why['silence']); self.assertIsNone(s.do('first'))
    def test_every_moving_step_says_nobody_is_near(self):
        for s in steps.LIST: self.assertTrue(not s.moves or any('Nobody is within reach' in b for b in s.before), s.id)
    def test_limits_close_the_brake(self):
        """The motor turns 1 rad where 0.2 is allowed: from the next frame on the brake is closed, and the last frames are stop orders."""
        r = dict(pos=0., vel=0., fault=0, volt=36.); p = player.Player(steps.first(), dict(turn=.2), (0., -1.5708)); k = run(p, lambda i, f: dict(r, pos=1. * (i >= 20))); self.assertEqual(p.why, 'turn'); self.assertEqual(k[20][7], 1); self.assertEqual(k[21][7], 0); self.assertEqual(k[-1][6], 0); self.assertTrue(all(g[7] == 0 for g in k[21:]))
    def test_every_limit_trips_alone(self):
        """One signal at a time goes 1 % past its limit, or stays 1 % inside, on a frame that asks for 0 rad. Each must end the step with its own name within two frames, and must not end it from inside."""
        ok = dict(pos=0., vel=0., fault=0, volt=36.); lim = dict(turn=3., speed=10., behind=2., volts=(20., 46.), force=30., joint=.4, apart=.15); f = steps.rest(60)
        def go(name, x):
            r, s = dict(ok), [-1.5708, .01]
            if name in ('pos', 'vel', 'volt', 'fault'): r[name] = x
            if name == 'both': r['pos'], s[0] = 15 * x, -1.5708 + x
            if name == 'angle': s[0] += x
            if name == 'force': s[1] = x
            p = player.Player(f, lim, (0., -1.5708)); n = len(run(p, lambda i, g: r if i >= 20 else ok, lambda i: (s[0] if i > 20 else -1.5708, (s[1] if i > 20 else 0.) - 1e-6 * (i % 7) * (1 if s[1] > 0 else -1), i * 1e-3, i * 1e-3))); self.assertTrue(p.why is None or 20 < n - 91 <= 23, (name, n)); return p.why
        self.assertEqual([go('pos', 2.02), go('vel', -10.1), go('volt', 19.8), go('volt', 46.5), go('fault', 33), go('force', 30.3), go('force', -30.3), go('angle', .152)], ['behind', 'speed', 'volts', 'volts', 'fault', 'force', 'force', 'apart'])
        self.assertEqual([go('pos', 1.98), go('vel', 9.9), go('volt', 20.2), go('volt', 45.5), go('fault', 0), go('force', 29.7), go('angle', .148)], [None] * 7)
        lim['behind'] = math.nan; self.assertEqual(go('pos', 3.03), 'turn'); lim.update(turn=1e9, joint=.1); self.assertEqual([go('both', .101), go('both', .099)], ['joint', None])
    def test_a_dead_signal_ends_the_step(self):
        """A comparison with "not a number" is always false, so a dead sensor used to switch its own limit off: all 4240 orders of the slow step were played. Now nothing may stay unreadable or frozen for more than 8 ms (a frozen flange value with a running clock: 100 ms)."""
        ok = dict(pos=0., vel=0., fault=0, volt=36.); good = lambda i: [-1.5708, .01 * (i % 7), i * 1e-3, i * 1e-3]; f = steps.rest(400)
        def go(change=None, answer=None, wide=dict(apart=1.)):
            def sensor(i): x = good(i); (i > 20 and change) and change(x); return x
            p = player.Player(f, wide, (0., -1.5708)); n = len(run(p, lambda i, g: answer if i >= 20 and answer != 0 else ok, sensor)) - 91; return p.why, n
        put = lambda k, v: lambda x: x.__setitem__(k, v)
        for k in range(4):
            for v in (None, math.nan): why, n = go(put(k, v), 0); self.assertEqual(why, 'sensor'); self.assertLessEqual(n, 31)
        for k in (2, 3): why, n = go(put(k, .02), 0); self.assertEqual(why, 'sensor'); self.assertLessEqual(n, 31)      # the clock of one reading stands still
        why, n = go(put(1, .03), 0); self.assertEqual(why, 'sensor'); self.assertLessEqual(n, 125)
        for r in (None, dict(ok, pos=math.nan), dict(ok, vel=None), dict(ok, volt=math.nan)): why, n = go(None, r); self.assertEqual(why, 'silent'); self.assertLessEqual(n, 31)
        self.assertEqual(go(None, 0)[0], None)
    def test_silence_on_purpose_is_not_an_error(self):
        """The 25 ms pause of the silent step gets no answers, and the player does not call that a dead drive."""
        p = player.Player(steps.silence(), dict(turn=.6), (0., -1.5708)); k = run(p, lambda i, f: None if f[6] == -1 else dict(pos=0., vel=0., fault=0, volt=24.)); self.assertIsNone(p.why); self.assertEqual(sum(f[6] == -1 for f in k), 25)
    def test_look_wants_everything_alive(self):
        """Step 0 with both sensors dead used to pass."""
        go = lambda **k: (s := kit.Session(Quiet(**k), ARM), s.do('look'), s.why['look'])[-1]; self.assertIsNone(go()); self.assertIn('does not read', go(angle=math.nan)); self.assertIn('does not read', go(force=math.nan)); self.assertIn('frozen', go(force=.1)); self.assertIn('supply', go(volt=12.)); self.assertIn('answers', go(n=20))
        class Off(Quiet):
            def play(self, f, l, z): return dict(rows=[[*r[:14], r[14] + 3., r[15]] for r in rest_rows()], why=None)
        s = kit.Session(Off(), ARM); s.do('look'); self.assertIn('zero', s.why['look'])
    def test_the_arm_must_be_weighed(self):
        for bad in ((17.28, 0.), (17.28, 2.), (math.nan, .2), (25., .3)):
            with self.assertRaises(ValueError): kit.Session(Quiet(), bad)
        with self.assertRaises(TypeError): kit.Session(Quiet())
    def test_wrong_ratio_stops_the_day(self):
        """The first move of a 12:1 gear: the step itself ends well, and the next one must not start."""
        L = made_up()[0]; L['why'] = None; s = kit.Session(Quiet(), ARM); self.assertIsNone(s.gate('first', L)); L['pos'] = L['pos'] * 12 / 15; self.assertIn('12', s.gate('first', L))
    def test_a_drive_that_ignores_silence(self):
        """Answers before and after a pause of 26 ms. Mode 0 or 1 after it: the drive let go. Mode 10: it went on. Mode 11, the maker's own time-out hold, keeps pushing and counts as going on."""
        t = np.r_[np.arange(60) * 1e-3, .085 + np.arange(20) * 1e-3]; s = kit.Session(Quiet(), ARM); go = lambda m, why=None: s.gate('silence', kit.Log(t=t, mode=np.r_[np.full(60, 10), np.full(20, m)], why=why))
        self.assertEqual([go(0), go(1, 'fault'), go(10), go(11), go(10, 'turn')], [None, None, kit.DEAF, kit.DEAF, 'turn']); self.assertIn('no pause', s.gate('silence', kit.Log(t=t[:60], mode=np.full(60, 10), why=None)))
        o = judge.verdict(dict(zero=[0., 0.], arm=ARM, why=dict(look=None, winding=None, silence=kit.DEAF), readings={}, made_by='test', logs={})); self.assertEqual(o['suspects'], ['drive deaf']); self.assertIn('OVERTURNED', o['advice'][0]); self.assertFalse(judge.may_lift(o))
    def test_brake_first_then_height(self):
        """By hand: letting go at 70 degrees, 17.28 x (1 - cos 1.2) = 11.0 J, with the rotor carried along, 0.18 + 0.000569 x 225 kg m2: 8.5 rad/s, 3.4 m/s at 0.4 m. So no step raises the arm over 20 degrees before brake torque, brake delay and silence were tested."""
        w = math.sqrt(2 * 17.28 * (1 - math.cos(1.2)) / (.18 + .000569 * 225)); self.assertAlmostEqual(w, 8.5, delta=.1); self.assertAlmostEqual(w * .4, 3.4, delta=.05); self.assertIn('3.4 m/s', steps.__doc__); high = []
        for s in steps.LIST[:-1]: f = s.frames(); x = np.concatenate([a[:, 0] for a in ([f] if isinstance(f, np.ndarray) else [a for a in f if isinstance(a, np.ndarray)])]); high.append(np.nanmax(np.abs(np.nan_to_num(x))) / N)
        first = next(i for i, h in enumerate(high) if h > .35); self.assertEqual(steps.LIST[first].id, 'slow'); self.assertLessEqual({'silence', 'tap'}, set(steps.BY['slow'].needs)); self.assertIn('grip', steps.BY['tap'].needs)
    def test_orders_stay_in_bounds(self):
        for s in steps.LIST:
            if s.frames:
                for f in (x for x in ([s.frames()] if not isinstance(s.frames(), list) else s.frames()) if isinstance(x, np.ndarray)): self.assertLessEqual(np.nanmax(np.abs(f[:, 5])), 4.5); self.assertLessEqual(np.nanmax(np.abs(np.nan_to_num(f[:, 0]))) / N, 1.25)
    def test_the_kit_knows_no_simulator(self):
        for n in ('kit', 'steps', 'fits', 'player', 'judge', 'hardware'):      # record.py imports none of them either: next test
            t = (HERE / f'{n}.py').read_text(); self.assertFalse(re.search(r'^\s*(from|import)\s.*\b(hidden|joint|rig|score|bench)\b(?!day)', t, re.M), n); self.assertNotIn('sealed.json', t)
    def test_the_kits_process_gets_only_a_number(self):
        """record.py neither draws a machine nor hears its kind: it must refuse a number that was not drawn before, and the scripts hand on only the first word of a line."""
        t = (HERE / 'record.py').read_text(); self.assertFalse(re.search(r'^\s*(from|import)\s.*\b(hidden|rig|score)\b', t, re.M)); self.assertNotIn('kind)', t); self.assertIn('read -r n _', (HERE / 'lane.sh').read_text()); self.assertIn("cut -d' ' -f1", (HERE / 'batch.sh').read_text())
        with self.assertRaises(SystemExit): record.steps_of('development', '999999999')
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            a = hidden.draw_all(d, 'development', '# x\n5 weak brake\n6 slow brake, slight\n'); self.assertEqual(list(a), ['5', '6'])
            with self.assertRaises(FileExistsError): hidden.draw_all(d, 'development', '5 healthy\n')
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
        k = [0]; load = [.2]
        def sensors(): k[0] += 1; return -1.57, k[0] * 1e-3, load[0] + 1e-6 * (k[0] % 7), k[0] * 1e-3
        w, coil = Wire(), []; d = hardware.Drive(w, coil.append, sensors); r = d.play(steps.rest(50), dict(turn=1e9, speed=1e9, joint=1e9), (0., 0.)); L = kit.log(r['rows'], r['why']); self.assertIsNone(L.why); self.assertGreaterEqual(len(L.t), 49)
        for c, x in (('pos', math.pi), ('vel', math.pi / 2), ('iq', 3.), ('id', .5), ('power', 12.), ('volt', 24.), ('mode', 10), ('fault', 0), ('angle', -1.57), ('force', .2)): self.assertAlmostEqual(L[c][-1], x, 5, c)
        self.assertEqual(coil[0], True); self.assertIs(coil[-1], False); self.assertEqual(w.out[-1].data[:3], b'\x01\x00\x00'); self.assertTrue(all(f.id == 0x8001 and len(f.data) <= 64 for f in w.out)); self.assertIn(struct.pack('<f', 1.), w.out[0].data)
        load[0] = 99.; go = lambda: d.play(steps.rest(50), dict(turn=1e9, speed=1e9, joint=1e9), (0., 0.)); self.assertEqual(go()['why'], 'force'); self.assertIs(coil[-1], False); load[0] = .2
        n = len(w.out); d.play(np.vstack([steps.rest(20), steps.quiet(25), steps.rest(20)]), dict(turn=1e9, speed=1e9, joint=1e9), (0., 0.)); self.assertEqual(len(w.out) - n, 41)      # 40 orders and the last stop: nothing is sent in the pause
        d.sensors = lambda: 1 / 0 if k[0] > 0 else None; r = go(); self.assertEqual(r['why'], 'broke down: ZeroDivisionError'); self.assertIs(coil[-1], False); self.assertEqual(w.out[-1].data[:3], b'\x01\x00\x00')
        d.sensors = lambda: (math.nan, 0., None, 0.); self.assertEqual(go()['why'], 'sensor'); self.assertEqual([hardware.split(10, 99), hardware.split(1, 67), hardware.split(10, 33)], [0, 67, 33])

    def test_from_a_made_up_drive_to_a_printed_verdict(self):
        """The way a real day takes: hardware link, session, folder, verdict in words. A made-up drive that never turns gets through steps 0 to 2 and stops at the first move, and the folder tells so. A step that breaks down leaves a readable folder as well."""
        import struct, tempfile; from independent.commercial.openstack.interface.core import Frame; from independent.commercial.studies.benchday import report
        class Wire:
            def __init__(self): self.t = 0.; self.box = []; self.on = False; self.last = 0.
            def now(self): return self.t
            def wait_until(self, t): self.t = t
            def poll(self): b, self.box = self.box, []; return [(self.t, f) for f in b]
            def send(self, f):      # lets go by itself after 20 ms without an order, and then answers mode 1, fault 67, until a stop order comes
                stop = f[0].data[:3] == b'\x01\x00\x00'; late = self.on and self.t - self.last > .02; self.fault = 0 if stop else 67 if late or getattr(self, 'fault', 0) else 0; self.on = not stop and not self.fault; self.last = self.t; m = 0 if stop else 1 if self.fault else 10
                self.box = [Frame('canfd', b'\x21\x00' + bytes([m]) + b'\x2f\x01' + struct.pack('<3f', 0., 0., 5.) + b'\x2e\x04' + struct.pack('<2f', 0., 0.) + b'\x2d\x07' + struct.pack('<f', 1.) + b'\x2d\x0d' + struct.pack('<f', 24.) + b'\x22\x0e\x19' + bytes([self.fault]), 0x100)]
        k = [0]
        def sensors(): k[0] += 1; return -1.5708, k[0] * 1e-3, .01 * (k[0] % 7), k[0] * 1e-3
        try: hardware.Drive(None, None, None)
        except Exception as e: self.skipTest(f'maker library: {e}')
        with tempfile.TemporaryDirectory() as d:
            s = hardware.session(Wire(), lambda on: None, sensors, ARM, d); s.yes = lambda st: True
            for st in steps.LIST[:-1]: s.do(st.id)
            self.assertEqual([s.why[x] for x in ('look', 'winding', 'silence')], [None] * 3); self.assertIsNotNone(s.why['first']); o = judge.verdict(judge.load(d)); self.assertEqual(o['answer'], 'STOP'); self.assertFalse(judge.may_lift(o)); text = report.plain(d); self.assertIn('measurement of one joint', text); self.assertIn('Answer: STOP', text); self.assertIn('last step: NO', text)
        with tempfile.TemporaryDirectory() as d:
            s = kit.Session(Quiet(), ARM, lambda st: True, d); s.do('look'); s.link.play = lambda *a: 1 / 0
            with self.assertRaises(ZeroDivisionError): s.do('winding')
            self.assertIn('broke down', judge.load(d)['why']['winding']); self.assertIn('NO', report.plain(d))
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
        v = dict.fromkeys('r_ohm kt arm_nm arm_j stiffness play f0 f1 beta rotor_j'.split(), (1., .1)); self.assertEqual(set(judge.withhold(v, dict(beta='OUTSIDE', drive='PASS', flange='OUTSIDE'), {})), {'arm_nm', 'arm_j', 'stiffness', 'f0', 'f1'}); self.assertEqual(set(judge.withhold(v, {}, dict(twist_left_rad=.002))), {'play', 'stiffness', 'f0', 'f1', 'beta'}); self.assertEqual(judge.withhold(v, {}, dict(twist_left_rad=.0002)), {})
    def test_noise_on_the_supply_withholds_the_resistance(self):
        """Selection machine 5130: the supply jumped, and the resistance was stated 21 % low. Development machine 5247: a good brake was shaken loose at 3.5 of its 4.1 N.m."""
        v = dict(r_ohm=(.028, .003), kt=(.08, .001)); self.assertEqual(set(judge.withhold(dict(v, brake_nm=(3.5, .2)), {}, dict(volt_jumps_v=8.))), {'r_ohm', 'brake_nm'}); self.assertEqual(set(judge.withhold(v, {}, dict(sag_v=.2))), set())
    def test_which_instrument_is_wrong(self):
        """The arm weighs 17.28 N.m on the scale. By hand: motor torque / flange 1.14 and flange / arm 1.00 give drive / arm 1.14: the drive misreads, advice overturned. Flange / arm 1.14 and motor / flange 0.88 give drive / arm 1.00: bent flange. Both 1.12 off and agreeing: the arm was weighed wrong."""
        for arm, beta, want, hit in ((17.28, 1.14, 'drive misreads', True), (19.7, .877, 'bent flange', False), (19.35, 1., 'arm weighed wrong', False)):
            v = dict(arm_nm=(arm, .26), beta=(beta, .03)); v.update(judge.instruments(v, ARM)); self.assertAlmostEqual(v['drive'][0], beta * arm / 17.28, 6); m = dict({k: kit.part(k, v[k]) for k in ('beta', 'drive', 'flange')}, kt='PASS', ratio='PASS'); s = judge.suspects(dict(why={}), v, {}, {}, m); self.assertEqual(s[0][1][0], want)
            a = judge.advice(dict(answer='STOP', marks=m, seen=s, suspects=s[0][1]), {}, []); self.assertEqual('OVERTURNED' in a[0], hit, want)
    def test_an_arm_off_its_label_blames_nobody(self):
        """The review's machine: good drive, flange reads 0.91, and the arm is 5 % heavier than the label. Against the label the flange looked right and the drive wrong. Weighed: flange 0.91, drive 1.00."""
        W = 17.28 * 1.05; v = dict(arm_nm=(.91 * W, .26), beta=(1 / .91, .03)); x = judge.instruments(v, (W, .015 * W)); self.assertAlmostEqual(x['drive'][0], 1., 6); self.assertEqual([kit.part(k, x[k]) for k in ('drive', 'flange')], ['PASS', 'OUTSIDE'])
    def test_how_often_the_wrong_instrument_is_blamed(self):
        """Drawn 200,000 times: scale 0.75 %, flange fit 0.9 %, motor against flange 0.9 % (one sigma each; the last from the second round's table), true error 3 to 35 %. A bent flange may overturn the advice in under 1 of 1000, and a misreading drive may be called a bent flange in under 1 of 1000. With the label in place of the scale, 3 % off, it was some percent."""
        g = np.random.default_rng(3); n = 200000; e = 1 + g.uniform(.03, .35, n) * g.choice([-1, 1], n); z = lambda s: 1 + s * g.standard_normal(n); hw = math.hypot(.03, .021)
        for bad in ('flange', 'drive'):
            fl, dr = (e, 1.) if bad == 'flange' else (1., e); f = fl * z(.009) / z(.0075); b = dr / fl * z(.009); d = b * f; out = lambda x, w, m: (x * (1 + w) < 1 - m) | (x * (1 - w) > 1 + m); inside = lambda x, w, m: (x * (1 - w) >= 1 - m) & (x * (1 + w) <= 1 + m); D, F = out(d, hw, .07), out(f, .021, .06)
            self.assertLess(np.mean(D & inside(f, .021, .06)) if bad == 'flange' else np.mean(F & ~D), 1e-3, bad)
    def test_a_doubtful_instrument_widens_and_withholds(self):
        """The review's drive that misreads by 8 %: resistance was stated 0.0281 +- 0.0018 where 0.0312 was true. Drive / arm 1.08 +- 0.037 is not a pass, so nothing that rests on its current is stated. At 1.03 it is stated, with 3 % more range."""
        v = dict(r_ohm=(.0281, .0018), arm_nm=(17.3, .26), drive=(1.08, .04), flange=(1.0, .02)); self.assertIn('r_ohm', judge.withhold(v, dict(drive=kit.part('drive', v['drive']), flange='PASS'), {})); self.assertNotIn('arm_nm', judge.withhold(v, dict(drive='CANNOT TELL', flange='PASS'), {}))
        w = judge.widen(dict(v, drive=(1.03, .03))); self.assertAlmostEqual(w['r_ohm'][1], .0018 + .03 * .0281, 9); self.assertEqual(w['arm_nm'], v['arm_nm'])
    def test_brake_delay_by_hand(self):
        """A shaft at 45 rad/s, a brake that starts 15 ms after the coil goes off and climbs 0.4 N.m a ms: 2 N.m at 20 ms. The motor pushes nothing, the arm is taken off, J = 0.0006. The fit takes 1.2 ms off for the age of a real drive's speed answer, which this made-up one does not have: 18.8 ms, within 1, and never stated narrower than 1.2 ms."""
        t = np.arange(0, .2, 1e-3); off = .1; tau = np.clip((t - off - .015) * 400, 0, 4); w = 45 - np.cumsum(tau) * 1e-3 / 6e-4; w = np.maximum(w, 0); c = np.where(t < off, 1., 0.); L = dict(t=t, coil=c, iq=0 * t, vel=w, force=0 * t); x, e = fits.closing([L], .083, 6e-4, 0., 0., N, 17.28)
        self.assertAlmostEqual(x, 20. - 1.2, delta=1.); self.assertGreaterEqual(e, 1.2)
    def test_the_brake_mark_is_for_what_is_measured(self):
        """The mark was 33 ms, a time to 90 %, held against a time to 2 N.m. Worked out here again with the joint's brake: healthy brakes (24.3 to 31.9 ms to 90 %, 3.6 to 7 N.m) reach 2 N.m after 20.1 to 28.8 ms. With 1.5 ms for the method that is the mark. A brake of 4 N.m that needs 35 ms to 90 % must not pass."""
        from independent.commercial.joint.outside.brake import PowerOffBrake
        def t2(nm, grip, h=5e-5):
            b = PowerOffBrake(nm, grip, squeezed=False); k = 0
            while k * h < .8: b.torque(k * h, h, True); k += 1
            n = k
            while b.torque(k * h, h, False) < 2.: k += 1
            return 1e3 * (k - n) * h
        m = judge.MARKS['pass']['brake_ms']; lo, hi = t2(7., .02428), t2(3.6, .03185); self.assertAlmostEqual(lo, 20.1, delta=.2); self.assertAlmostEqual(hi, 28.8, delta=.2); self.assertAlmostEqual(m['low'], lo - 1.5, delta=.15); self.assertAlmostEqual(m['high'], hi + 1.5, delta=.15); self.assertNotEqual(kit.part('brake_ms', (t2(4., .035), 1.5)), 'PASS'); self.assertEqual(kit.part('brake_ms', (t2(4., .045), 1.5)), 'OUTSIDE')
    def test_the_gates_before_the_arm_goes_up(self):
        """grip: a brake that slips at 2.4 N.m ends the day, one that slips at 3.9 does not (3.6 is the mark), and no reading ends it. tap: no grip in time ends it."""
        s = kit.Session(Quiet(), ARM); T = np.linspace(0, 4.3, 300); z = lambda slip: kit.Log(mode=0 * T + 10, iq=T / .083, pos=np.where(T < slip, T / 900, .005 + (T - slip) * 8), force=0 * T, why='turn'); self.assertEqual(s.gate('grip', z(2.4)), 'turn'); self.assertIsNone(s.gate('grip', z(3.9))); self.assertIsNotNone(s.gate('grip', kit.Log(z(2.4), mode=0 * T, why=None))); self.assertEqual(s.gate('grip', kit.Log(z(3.9), why='fault')), 'fault')
        t = np.arange(0, .2, 1e-3); part = kit.Log(t=t, coil=np.where(t < .05, 1., 0.), iq=0 * t, vel=0 * t + 22., force=0 * t); self.assertIn('did not grip', s.gate('tap', kit.Log(parts=[part], why=None)))
        def shaft(start, J=5.7e-4): tau = np.clip((t - .05 - start) * 400, 0, 4); return kit.Log(part, vel=np.maximum(22. - np.cumsum(tau) * 1e-3 / J, 0))      # 2 N.m comes 5 ms after `start`
        go = lambda p: s.gate('tap', kit.Log(parts=[p], why=None)); self.assertIsNone(go(shaft(.020))); self.assertIn('ms', go(shaft(.035)))
    def test_wide_play_is_not_a_slow_brake(self):
        """Development machine 5216: 118 mrad of play. The arm swung loose, no delay could be read, and the day ended with "slow brake". The shaft had stood still after 31 ms against the push of the motor: the brake was in time."""
        t = np.arange(0, .2, 1e-3); s = kit.Session(Quiet(), ARM); go = lambda ms: s.gate('tap', kit.Log(parts=[kit.Log(t=t, coil=np.where(t < .05, 1., 0.), iq=0 * t, force=0 * t, vel=np.where(t < .05 + ms * 1e-3, 22., 0.))], why=None))
        with unittest.mock.patch.object(fits, 'closing', return_value=None): self.assertIsNone(go(31)); self.assertIn('did not grip', go(60))
    def test_ranges_are_never_narrower_than_the_method(self):
        """The floors in fits.py, once more by hand on the strokes made up on paper: a fit without noise must still state them."""
        L = made_up(); S = fits.join([fits.smooth(x, (0., 0.), .08, N) for x in L]); m, g = fits.mechanics(S, N), fits.gear(S); self.assertGreaterEqual(m['rotor_j'][1], .1 * m['rotor_j'][0]); self.assertGreaterEqual(m['f0'][1], .1); self.assertGreaterEqual(m['beta'][1], .02); self.assertGreaterEqual(g['stiffness'][1], .1 * g['stiffness'][0]); self.assertGreaterEqual(g['play'][1], .0015)
        T = np.linspace(0, 4, 260); a = fits.grip(dict(mode=0 * T + 10, iq=T / .08, pos=T / 900), .08, None); self.assertFalse(a['slipped']); self.assertGreaterEqual(a['brake_nm'][1], .08 * a['brake_nm'][0]); b = fits.grip(dict(mode=0 * T + 10, iq=T / .08, pos=np.where(T < 2.4, 0., (T - 2.4) * 8)), .08, None); self.assertGreaterEqual(b['brake_nm'][1], .05 * b['brake_nm'][0])
    def test_the_locked_prediction_can_fail(self):
        """The holding current must lie within 10.84 to 12.94 A, 0.2 A allowed for the bench. 11.9: inside. 14: outside, repeat. With the hand 30 mm behind as well: WRONG."""
        def go(amps, behind=5.): t = np.arange(0, 1.6, .01); return judge.verdict(dict(zero=[0., 0.], arm=ARM, why={}, logs={}, made_by='test', readings=dict(hold=dict(answers=[[x, 10, amps, 24.] for x in t]), plan=dict(angle=[[x, behind / 400, 0.] for x in t]))))
        self.assertEqual([go(11.9)['prediction'], go(14.)['prediction'], go(14., 30.)['prediction']], ['survived on this one joint', 'repeat the reading outside', 'WRONG']); self.assertEqual(go(14.)['locked']['holding_current_a']['mark'], 'OUTSIDE')
    def test_a_held_brake_can_be_scored_wrong(self):
        """The scorer: "held at least 4.3 +- 0.2" is right for a brake of 4.2 and of 6, and wrong for one of 4.0."""
        self.assertEqual([score.right((4.3, .2), x, True) for x in (4.2, 6., 4.)], [True, True, False]); self.assertEqual([score.right((4.3, .2), x, False) for x in (4.2, 6., 4.)], [True, False, False])
    def test_the_words_point_at_brake_and_coupling(self):
        """Third round, 8045 and 8057: brakes of 3.2 and 2.9 N.m ended the day in step 4, rightly, but the list of suspects named magnet, coupling and gear. The rules were frozen, so the printed verdict says it. And 8042 to 8114: five couplings that give way at 52 to 66 N.m passed, so it asks for proof up to 84 N.m."""
        import tempfile; from independent.commercial.studies.benchday import report
        with tempfile.TemporaryDirectory() as d:
            s = kit.Session(Quiet(), ARM, folder=d); s.do('look'); s.why['grip'] = 'turn'; s.save(); self.assertIn('BRAKE first', report.plain(d)); s.why['grip'] = 'not done: first did not pass'; s.save(); x = report.plain(d); self.assertNotIn('BRAKE first', x); self.assertIn('84 N.m on the coupling', x)
    def test_readings_need_leave_to_lift(self):
        """record.readings opens the simulated hardware only when judge.may_lift agrees."""
        import tempfile; from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / 's/1'; f.mkdir(parents=True); (f / 'truth.json').write_text('{}'); s = kit.Session(Quiet(), ARM, folder=f); s.do('look')
            with mock.patch.object(record.build, 'OUT', Path(d)), mock.patch.object(record.kit, 'Pipe', side_effect=AssertionError('lifted')) as pipe, mock.patch('builtins.print'): record.readings('s', '1'); self.assertFalse(pipe.called); self.assertFalse((f / 'readings.json').exists())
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
        ok = dict.fromkeys(judge.MARKS['pass'], 'PASS'); go = lambda a='CANNOT TELL', done=True, **k: judge.may_lift(dict(answer=a, finished=done, marks=dict(ok, **k))); self.assertTrue(go(r_ohm='CANNOT TELL'))
        for k in ('brake_ms', 'brake_nm', 'ratio', 'kt', 'beta', 'drive', 'flange'): self.assertFalse(go(**{k: 'NOT MEASURED'}), k); self.assertFalse(go(**{k: 'CANNOT TELL'}), k)
        self.assertFalse(go('STOP')); self.assertFalse(go('PASS', False))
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
    def test_draws_differ_and_repeat(self): a, b = (hidden.draw('development', 7, 'weak brake') for _ in (0, 1)); self.assertEqual(a, b); self.assertLess(a['value'], 3.6); s = [hidden.draw('development', i, 'bent flange, slight')['value'] for i in range(20)]; self.assertTrue(all(.03 <= abs(x - 1) <= .12 for x in s)); self.assertTrue(min(s) < 1 < max(s))


class Published(unittest.TestCase):
    """The page against the stored results."""
    @classmethod
    def setUpClass(c):
        if not (HERE / 'results/confirmation.json').exists(): raise unittest.SkipTest('no confirmation result yet')
        c.r, c.dev, c.sel = (json.loads((HERE / f'results/{s}.json').read_text()) for s in ('confirmation', 'development', 'selection')); c.frozen = json.loads((HERE / 'results/frozen.json').read_text())
    def test_page_tables_come_from_the_result(self): from independent.commercial.studies.benchday import report; t = PAGE.read_text(); self.assertEqual(report.place(t, report.tables()), t); [self.assertNotIn(w, t) for w in ('HEADLINE', 'LEAD\n', 'NOTES')]
    def test_the_numbers_in_the_text(self):
        """The first lines of the page and the notes under the tables, counted again from the rows."""
        page = PAGE.read_text(); R = self.r['rows']; big = [x for x in R if x['kind'] != 'healthy' and not x['slight']]; small = [x for x in R if x['slight']]; ok = [x for x in R if x['kind'] == 'healthy']; over = [x for x in R if x['overturned']]; weak = sorted(x['planted'] for x in small if x['kind'] == 'slipping coupling' and x['answer'] == 'PASS'); held = [x['facts']['held_nm'] for x in ok]
        for s in (f"{len(R)} new machines", f"{sum(x['how'] == 'right refusal' for x in big)} of {len(big)} were named", f"{sum(x['how'] == 'silent' for x in small)} of {len(small)} passed", f"{sum(x['answer'] == 'PASS' for x in ok)} of {len(ok)} passed", f"on all {sum(not x['slight'] for x in over)} drives", f"none of the {sum(x['kind'] not in score.DRIVE for x in R)} joints", f"{weak[0]:.0f} to {weak[-1]:.0f} N·m", f"between {min(held):.0f} and {max(held):.0f} N·m"): self.assertTrue(s in page, s)
        self.assertEqual({(x['kind'], x['slight']) for x in over}, {('drive misreads', False), ('drive misreads', True), ('drive deaf', False)}); self.assertEqual(sum(x['overturned'] for x in small), 1)
    def test_rules_were_frozen_first(self):
        import hashlib; [self.assertEqual(hashlib.sha256((HERE / n).read_bytes()).hexdigest(), h, f'{n} changed after the confirmation machines were drawn: draw new ones') for n, h in self.frozen['rules'].items()]
    def test_every_listed_machine_is_scored_once(self):
        want = [x.split(' ', 1) for x in self.frozen['machines']]; self.assertEqual(sorted((int(n), k) for n, k in want), sorted((x['unit'], x['kind'] + ', slight' * x['slight']) for x in self.r['rows'])); self.assertEqual({str(x['unit']): x['sealed_sha'] for x in self.r['rows']}, self.frozen['sealed'])      # drawn and sealed in one go when the rules were frozen
    def test_the_joint_was_final(self): self.assertTrue(self.r['joint_final']); self.assertEqual({k: h for k, h in self.r['files'].items() if k.startswith('joint/')}, self.frozen['joint'])
    def test_sets_are_apart(self):
        old = [json.loads((HERE / f'results/confirmation-{n}.json').read_text()) for n in ('first', 'second')] + [json.loads((HERE / 'results/development-5201.json').read_text())]; u = [x['unit'] for r in (self.dev, self.sel, *old, self.r) for x in r['rows']]; self.assertEqual(len(u), len(set(u)))
    def test_planted_bugs_were_all_noticed(self): r = json.loads((HERE / 'results/planted.json').read_text()); self.assertEqual(r['missed'], []); self.assertIn(f"{r['planted']} planted bugs, all noticed", PAGE.read_text())
    def test_counts_again_by_hand(self):
        """Right means |value - truth| within the stated half width, counted again here from the rows."""
        bad = {x['unit'] for x in self.r['rows'] for v in x['values'].values() if (v['truth'] < v['value'] - v['half'] if v['at_least'] else abs(v['value'] - v['truth']) > v['half'])}; self.assertEqual(len(bad), self.r['summary']['machines_with_a_wrong_value']['bad'])


class Live(unittest.TestCase):
    def test_a_sealed_machine_answers_and_does_not_talk(self):
        """0.1 simulated seconds: the maker's control source executed behind the pipe. The arm hangs still, the supply reads what was planted, and only allowed keys come back."""
        if not build.SO.exists(): self.skipTest('library not built: python3 -B -m independent.commercial.studies.benchday.build')
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            m = hidden.draw('development', 1, 'weak brake'); link = kit.Pipe(hidden.seal(d, 'sealed', m)[0]); s = kit.Session(link, link.weigh()); L = s.do('look'); link.close()
        self.assertIsNone(L.why); self.assertIsNone(s.why['look']); self.assertLess(abs(s.arm[0] / m['machine']['load']['gravity_nm'] - 1), .0151); self.assertAlmostEqual(float(np.median(L.volt)), m['more']['bench_v'], delta=.25); self.assertAlmostEqual(s.zero[1], fits.HANG, delta=.01); self.assertFalse(np.any(L.fault))


if __name__ == '__main__': unittest.main()
