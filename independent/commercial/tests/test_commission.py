"""Automatic joint set-up: interface secrecy, hidden mechanics by hand, estimators on known answers, and past failures.
SPDX-License-Identifier: MIT"""
import ast, base64, contextlib, io, json, math, os, sys, tempfile, unittest
from pathlib import Path
import numpy as np
from bench import bm
D = bm.TOP / 'studies' / 'commission'
sys.path.insert(0, str(D))
import build, client, identify as I, rig, study  # noqa: E402


def setUpModule():
    build.build()


def direct(truth, prog, conf=None, tweak=None, **q):
    """Run a program on a rig object in this process (tests may see truth). Returns log and true trace."""
    r = rig.Rig(truth); head = np.array([len(prog), 0, -1e9, 1e9, 1e9, 1e9] + [0] * 6, float)
    if tweak:
        case = r.case; r.case = lambda *a: bm.merge(case(*a), tweak)
    a, s = r.run(dict(prog=base64.b64encode(head.tobytes() + prog.tobytes()).decode(), seconds=len(prog) * 1e-3, conf=conf or {}, **q), trace={'decimate': 30})
    d = np.frombuffer(base64.b64decode(a['log'])).reshape(-1, len(client.COLS)); L = client.Log({k: d[:, i] for i, k in enumerate(client.COLS)}); L.abort = int(a['abort']); return L, s


def commissioned(d):
    """Settings a perfect set-up would find, for tests of the mechanics alone."""
    off = d['e0'] - d['sign'] * 7 * d['mount']                 # theta_e = 7*sign*enc_angle + off when the encoder counts with the rotor
    pi = 0 if d['swap'] else 1; s = 1
    c = {'motor.poles': 14, 'motor.phase_invert': pi, 'motor_position.sources.0.sign': d['sign'], 'motor.Kv': 60 / (math.sqrt(3) * I.TAU * d['kt'] / 1.5), 'motor.resistance_ohm': .05, 'servo.pid_dq_hz': 1000, 'motor_position.sources.0.pll_filter_hz': 1000}
    return {**c, **{f'motor.offset.{i}': math.remainder(off, I.TAU) for i in range(64)}}


def plain(**k):
    d = rig.unit('development', 0); d.update(sign=1, swap=0, ecc=[], cog=[], ripple=[], strib=0, grav0=0., drop=0., sense=5, **k); return d


class Secrecy(unittest.TestCase):
    def test_reply_filter_catches_planted_truth(self):
        ok = {'log': '', 'abort': 0}; self.assertEqual(client.Joint._accept(ok, client.ALLOWED), ok)
        for bad in ({'kt': .03}, {'theta_out_end': 1.}, {'note': 'x'}):
            with self.assertRaises(client.Leak): client.Joint._accept({**ok, **bad}, client.ALLOWED)

    def test_truth_needs_the_key(self):
        with client.Joint('development', 0) as j:
            for op in ('truth', 'change', 'score', 'park'):
                self.assertEqual(j._ask({'op': op, 'what': ['worn']}, {'refused'}), {'refused': True})
            self.assertEqual(set(j.plate), client.NAMEPLATE)

    def test_bench_configuration_never_reaches_the_drive(self):
        # The bench would tell a controller the true resistance, magnet angle and torque constant. Corrupt that message: telemetry must not move.
        d = plain(); P = np.vstack([I.rows(100, 7, tau=.2), I.rows(200, 7, pos=1., tau=.3)])
        a, _ = direct(d, P); b, _ = direct(d, P, tweak={'config': {'r_err': .5, 'l_err': .5, 'kt_err': -.5, 'elec_offset_err_rad': 1.}})
        self.assertGreater(np.hypot(a.id, a.iq).max(), 2.)
        for k in client.COLS: np.testing.assert_array_equal(a[k], b[k])

    def test_identifier_imports_nothing_that_knows(self):
        t = ast.parse((D / 'identify.py').read_text()); names = {n.name for x in ast.walk(t) if isinstance(x, ast.Import) for n in x.names} | {x.module for x in ast.walk(t) if isinstance(x, ast.ImportFrom)}
        self.assertEqual(names, {'contextlib', 'importlib.util', 'io', 'math', 'numpy', 'pathlib', 'scipy.optimize'})
        calls = {x.func.id for x in ast.walk(t) if isinstance(x, ast.Call) and isinstance(x.func, ast.Name)}; self.assertFalse(calls & {'open', 'exec', 'eval', '__import__'})

    def test_tier_removes_sensors(self):
        L = client.Log({k: np.zeros(3) for k in client.COLS}); self.assertNotIn('enc2', client.strip(L, 'M')); self.assertNotIn('cell', client.strip(L, 'E')); self.assertIn('cell', client.strip(L, 'EF'))


class Mechanics(unittest.TestCase):
    def test_copy_equals_shared_bench(self):
        c = bm.case('smoke', 'mj5208', free=True, iq=3, duration=.05, more={'mech': bm.joint('planetary', .02)['mech']}); os.environ.pop('COMMISSION_PLANT', None)
        a, b = bm.run(c), bm.run(c, exe=build.OUT / 'bm_run'); self.assertTrue(a.ok and b.ok, a.err + b.err)
        for k in ('theta_end', 'theta_out_end', 'speed_end', 'i_peak_a'): self.assertEqual(a[k], b[k])

    def cruise(self, d, N, **k):
        p, w, _ = I.stroke(.3, .5, 12.); L, s = direct(d, I.track(p, w, N), commissioned(d)); D_ = I.Data.of(L, N, d['kt'], False, skip=300); self.assertEqual(L.abort, 0); return D_

    def test_friction_and_sticky_spot_by_hand(self):
        d = plain(f0=.5, f1=.1, grav=0., visc=0.); N = d['N']; D_ = self.cruise(d, N); m = np.abs(np.abs(D_.w) - .5 * N) < .05 * N
        # hand: motor torque = 0.5 N.m / ratio; load viscous 0.01*0.5 N.m on top
        self.assertAlmostEqual(np.mean(D_.tau[m] * np.sign(D_.w[m])) * N, .505 * 1.0, delta=.02)
        d['extra'] = dict(spot=.8, spot_at=.15, spot_w=.05); E = self.cruise(d, N); at = (np.abs(E.q - .15) < .01) & m[:len(E.q)] if len(E.q) == len(m) else np.abs(E.q - .15) < .01
        self.assertAlmostEqual(np.mean(E.tau[at] * np.sign(E.w[at])) * N, 1.30, delta=.08)

    def test_slip_walks_only_above_its_limit(self):
        t = np.concatenate([np.linspace(0, .3, 400), np.full(200, .3), np.linspace(.3, 0, 200)]); P = I.rows(len(t), 2, tau=t, maxt=.52); ends = []
        for limit in (3.5, 1.2):       # 0.3 N.m at the rotor minus 0.3 N.m of friction at the output is 2.1 N.m at 8:1
            d = plain(f0=.3, f1=0., grav=0.); d['extra'] = dict(slip=limit); L, s = direct(d, P, commissioned(d), clamp=True); ends.append(s['theta_end'] / d['N'])
        self.assertLess(ends[0], .012); self.assertGreater(ends[1], .05)


class Known(unittest.TestCase):
    """Estimators on made-up samples with a known answer: no simulator."""
    def data(self, n=12000, f0=.5, f1=.1, N=9, cog=.006, noise=.002, spot=0.):
        g = np.random.default_rng(3); w = g.choice([-1, 1], n) * g.choice([.12, .25, 1., 2.], n) * N; q = g.uniform(-.8, .8, n); wt = (g.random(n) < .4) * 1.; load = 1.2 * np.sin(q) + 1.5 * wt * np.sin(q); phi = (q * N + .7) % I.TAU
        tau = (load + np.sign(w) * (f0 + f1 * np.abs(load) + spot * np.exp(-((q - .3) / .04)**2))) / N + 1e-4 * w + np.where(np.abs(w) < 3, cog * np.sin(42 * phi + .3), 0) + g.normal(0, noise, n)
        return I.Data(dict(q=q, phi=phi, w=w, al=np.zeros(n), tau=tau, wt=wt, iq=tau / .03, t=np.arange(n) * 1e-3, vq=tau, vd=tau, twist=None))

    def test_least_squares_and_nonlinear(self):
        d = self.data()
        for M in (I.Linear, I.NonLinear):
            m = M(9).fit(d); self.assertAlmostEqual(9 * m.friction(np.array([2.]), np.array([9.]))[0], .7, delta=.03); self.assertLess(m.rms * 9, .03)
            x = np.linspace(0, I.TAU, 500); self.assertLess(np.std(m.cogging(x) - .006 * np.sin(42 * x + .3)), 5e-4)
        self.assertAlmostEqual(I.Linear(9).fit(d).facts['weight_out'], 1.5, delta=.02)

    def test_recursive_follows_a_change(self):
        a, b = self.data(), self.data(f0=.8); m = I.Recursive(9).fit(a); m.forget = .999; e = b.tau - m.online(b)
        self.assertGreater(np.std(e[:100]) * 9, .2); self.assertLess(np.std(e[-1500:]) * 9, .06)

    def test_learned_model_fits(self):
        d = self.data(); m = I.Learned(9).fit(d, steps=1500); self.assertLess(m.rms, .35 * d.tau.std())

    def test_strokes_by_hand(self):
        p, v, a = I.stroke(.8, 2., 12.); self.assertAlmostEqual(p.max(), .8, delta=2e-3); self.assertAlmostEqual(p.min(), -.8, delta=2e-3); self.assertAlmostEqual(np.abs(v).max(), 2., delta=.02)
        self.assertAlmostEqual(len(p) * 1e-3, 3.2 / 2 + 3 * 2 / 12, delta=.01)            # distance/speed plus one ramp time per leg


class PastFailures(unittest.TestCase):
    def sweep(self, stretch):
        """Encoder sweep of a 7-pole-pair motor whose rotor ends `stretch` electrical turns further behind the field than it began."""
        out = [b'CAL start 1']; lag = lambda x: stretch * x
        for d, xs in ((1, np.linspace(0, 1, 700)), (2, np.linspace(1, 0, 700))):
            for x in xs: out.append(f'{d} {int((7 * x + lag(x)) * 65536) % 65536} {int(x * 65535) % 65536} i1=0 i2=0 i3=0'.encode())
        ce = I.vendor_fit()
        def fit(**k):
            with contextlib.redirect_stdout(io.StringIO()): return ce.calibrate(ce.parse_file(io.BytesIO(b'\n'.join(out + [b'CAL done']))), **k)
        return fit

    def test_makers_fit_refuses_a_loaded_arm_by_default(self):
        self.assertFalse(self.sweep(.03)().errors); f = self.sweep(.15); self.assertIn('integral', f().errors[0]); r = f(max_remainder_error=.3); self.assertFalse(r.errors); self.assertEqual(r.poles, 14)

    def test_offset_table_is_shifted_as_a_whole(self):
        s = I.Setup.__new__(I.Setup); s.conf = {}; s.offset = 7. + np.linspace(-.5, .5, 64); s.offsets(); v = np.array([s.conf[f'motor.offset.{i}'] for i in range(64)])
        self.assertLess(np.abs(np.diff(v)).max(), .1); self.assertAlmostEqual(v.mean(), 7 - I.TAU, places=6)      # wrapping entries one by one made the firmware raise fault 42

    def test_first_gains_made_the_rotor_rattle_in_its_backlash(self):
        d = plain(f0=.45); N = d['N']; p, w, _ = I.stroke(.15, 1., 12.); c = commissioned(d); r = []
        for kp, kd, hz in ((3., .04, 200), (I.KP, I.KD, 1000)):
            L, _ = direct(d, I.track(p, w, N, kp=kp, kd=kd), {**c, 'servo.pid_dq_hz': hz, 'motor_position.sources.0.pll_filter_hz': hz}); v = L.vel[200:-120]; r.append(np.std(v - np.convolve(v, np.ones(41) / 41, 'same')))
        self.assertGreater(r[0], 3 * r[1])


    def test_choosing_samples_by_measured_current_biases_the_weight(self):
        d = Known.data(None, n=40000, noise=.02); m = I.Linear(9).fit(d); r = []       # weight is really 1.5
        for x in (d.tau, m.predict(d)): k = np.abs(x) < .16; r.append(I.Linear(9).fit(I.Data({a: (None if v is None else v[k]) for a, v in d.__dict__.items()})).facts['weight_out'])
        self.assertLess(r[0], 1.44); self.assertAlmostEqual(r[1], 1.5, delta=.03)

    def test_gate_closes_on_a_crash_or_silent_errors(self):
        z = dict(good=3, refused=0, silent=0, needless=0); k = '+ all, with load cell'; o = {'selection': {'crashed': [], 'outcome': {x: {k: dict(z)} for x in study.DURING}, 'after_setup': {w: dict(caught=3, units=3) for w in study.AFTER}}}
        o['selection']['load'] = {'10': dict(push_true_peak_nm=3.3, stop=2.7, all=3.2)}
        for x in ('+ push on the end stop', '+ clamped output'): o['selection']['outcome']['slip'][x] = dict(z)
        self.assertTrue(all(study.gate(o).values())); o['selection']['load']['10']['all'] = 3.4; self.assertFalse(all(study.gate(o).values())); o['selection']['load']['10']['all'] = 3.2
        o['selection']['outcome']['slip'][k]['silent'] = 2; self.assertFalse(all(study.gate(o).values()))


    def test_weak_cell_can_pass_as_a_sagging_motor(self):
        # Confirmation joint 1: a cell reading 0.57 of the truth was accepted as 0.91, with torque per ampere blamed for the rest.
        # Known answer: at these four pushes the two stories differ by at most 0.16 N.m out of 1.2, mostly a common offset.
        t = np.arange(0, .05, 1e-4); k = .0286 * 9; push = lambda sag, gain, hold: np.array([gain * (k * np.mean(i * (1 - sag * (i / 20)**2)) - hold) for i in (m + 3.4 * np.sin(I.TAU * 20 * t) for m in (8.6, 11., 13.5, 14.8))])
        a, b = push(.09, .57, 1.5), push(.39, .905, 1.5); self.assertLess(np.abs(a - b).max(), .16); self.assertLess(np.std(a - b), .05)

    def test_sound_heavy_arm_is_refused_by_the_fast_stroke(self):
        # Confirmation joint 2, open failure: 45 rad/s2 with no inertia feedforward outruns the 0.45 rad following limit. Two thirds of the acceleration passes, or half the arm inertia.
        d = rig.unit('confirmation', 2); r = []
        for acc in (45., 30.): p, w, _ = I.stroke(.8, 4., acc); P = I.track(p, w, 8); L, _ = direct(d, P[:900], commissioned(d)); n = min(len(L.t), 870); r.append(np.abs(L.pos[150:n] - P[150:n, 1]).max())
        self.assertGreater(r[0], .45); self.assertLess(r[1], .45)


class Local:
    """A joint in this process, so a test can set its truth. Same reply as client.Joint."""
    def __init__(self, d): self.r = rig.Rig(d); self.plate = self.r.nameplate()
    def run(self, prog, *, start=0., window=(-1e9, 1e9), err=1e9, speed=1e9, conf=None, weight=False, clamp=False, sweep_s=0.):
        head = np.array([len(prog), start, window[0], window[1], err, speed] + [0] * 6, float); a, self.s = self.r.run(dict(prog=base64.b64encode(head.tobytes() + np.ascontiguousarray(prog, float).tobytes()).decode(), seconds=len(prog) * 1e-3, conf=conf or {}, weight=weight, clamp=clamp), trace={'decimate': 30})
        x = np.frombuffer(base64.b64decode(a['log'])).reshape(-1, len(client.COLS)); L = client.Log({k: x[:, i].copy() for i, k in enumerate(client.COLS)}); L.abort = int(a['abort']); return L


def after_set_up(d):
    """Setup as it stands when friction, gravity and the constants came out exactly right."""
    s = I.Setup(Local(d)); s.conf, s.kt, s.at = commissioned(d), d['kt'], 0.; m = I.Linear(s.N); m.c = np.zeros(10 + 2 * len(I.COG)); m.c[1], m.c[8], m.c[9] = d['grav'] / s.N, d['f0'] / s.N, d['f1'] / s.N; m.g = m.c[:5].copy(); s.lin = s.bare = m; s.facts.update(direction=1, weight_ratio=1.); return s


class Review(unittest.TestCase):
    """Faults an independent reviewer found in the first round, each cut down to a small case."""
    def test_load_seen_by_the_coupling_by_hand(self):
        s = after_set_up(plain(kt=.028, f0=.4, f1=.1))
        # 8 x 0.028 x 20 A = 4.48 N.m, a quarter lost, less 0.4 fixed friction, shared over 1 + 0.10 + 0.06
        self.assertAlmostEqual(s.through(20.), (4.48 * .75 - .4) / 1.16, places=6); self.assertAlmostEqual(s.push_torque(), 19.8 * .028, places=6)
        self.assertAlmostEqual(study.capability(dict(N=8, kt=.028, drop=.1, f0=.4, f1=.1)), (4.48 * .9 - .4) / 1.1, places=6)

    def test_push_on_the_end_stop_finds_a_slip_without_a_clamp(self):
        d = plain(f0=.4, f1=.1, grav=1.2); s = after_set_up(d); s.stop_push(); self.assertEqual(s.refuse, []); ok = s.facts['proven']['stop']; tr = s.j.s.tr; self.assertLess(abs(s.facts['stop_creep']), 2e-4)
        self.assertLess(ok, I.RATED)                                               # 8:1 at 20 A cannot be shown to carry the rated load, so less is approved
        self.assertGreater(np.abs(tr['tout']).max(), ok)                           # and what is approved really went through
        for clamp in (False, True):                                                # the first round passed joints slipping just below the rated load, clamp or not
            z = after_set_up({**d, 'extra': dict(slip=.97 * ok)}); z.clamp() if clamp else z.stop_push(); self.assertEqual([n for n, _ in z.refuse], ['clamp' if clamp else 'stop'])

    def test_weak_cell_is_not_explained_away_as_torque_loss(self):
        r = []
        for gain in (1., .57): s = after_set_up(plain(f0=.4, f1=.1, grav=1.2, cell_gain=gain)); s.logs = [({'cell': 0}, False, 0.)]; s.cell(); r.append([n for n, _ in s.refuse])
        self.assertEqual(r, [[], ['cell']])

    def test_winding_stays_warm_between_moves(self):
        d = plain(c_wind=30.); r = rig.Rig(d); j = Local(d); j.r = r; P = np.vstack([I.rows(50, 1, x=1.), I.rows(1000, 1, x=10.)]); j.run(P, conf=commissioned(d)); hot = r.heat[0]
        # 1.5 x R x 100 A2 for one second into 30 J/K; the bench adds the 1.2 s it runs on after the program at most
        self.assertGreater(hot - 25, .8 * 1.5 * d['r'] * 100 / 30); self.assertLess(hot - 25, 2.3 * 1.5 * d['r'] * 100 / 30)
        j.run(I.rows(20, 0), conf=commissioned(d)); self.assertAlmostEqual(r.heat[0], hot, delta=.1)
        r.d = {**d, 'cold': True}; j.run(I.rows(20, 0), conf=commissioned(d)); self.assertAlmostEqual(r.heat[0], 25, delta=.05)

    def test_motor_encoder_cannot_tell_whole_turns_apart(self):
        d = plain(grav=0.); L = []
        for turn in (0, 1): j = Local(d); j.r.th = I.TAU * turn; L.append(j.run(I.rows(60, 0), conf=commissioned(d)))
        np.testing.assert_allclose(L[0].enc, L[1].enc, atol=2e-4); np.testing.assert_allclose(L[0].pos, L[1].pos, atol=2e-3)      # 45 degrees apart at the output, same reading


class EndToEnd(unittest.TestCase):
    def test_first_steps_on_a_hidden_joint(self):
        d = rig.unit('development', 0)
        with client.Joint('development', 0) as j:
            s = I.Setup(j).winding().encoder().commutation(); self.assertEqual(s.refuse, [])
            self.assertAlmostEqual(s.R, d['r'] + .005, delta=.04 * d['r']); self.assertEqual(s.pp, 7); self.assertAlmostEqual(s.kt / d['kt'], 1, delta=.04); self.assertLess(abs(s.facts['angle_error_left']), .05)


class Report(unittest.TestCase):
    def test_tracked_results_match_the_reducer_layout(self):
        for f in ('results.json', 'results-second.json'):
            c = json.loads((D / f).read_text())['confirmation']; n = c['units']
            for s, kits in c['outcome'].items():
                for kit, v in kits.items(): self.assertLessEqual(sum(v.values()), n, (s, kit))

    def test_following_error_by_hand(self):
        # Output lag = shaft torque / (ratio^2 x stiffness) + half the gear play + gear twist. With a perfect torque model only play and twist are left.
        r = json.loads((D / 'results-second.json').read_text())['confirmation']['track_healthy_each']; q, v, a = study.held_out_motion()
        for u in range(10, 16):
            d = rig.unit('confirmation', u); N = d['N']; load = d['grav'] * np.sin(q - d['grav0']); out = load + d['J'] * a; T = out + np.sign(v) * (d['f0'] + d['f1'] * np.abs(load)) + bm.MOTORS['mj5208']['rotor_j'] * N * N * a
            hand = lambda kp: 1e3 * float(np.sqrt(np.mean((T / (N * N * kp) + np.sign(out) * d['lash'] / 2 + out / d['K'])[650:]**2)))
            for tag, kp in (('as set up', .5), ('as set up, stiff', 1.2)):
                self.assertAlmostEqual(r[tag]['stock drive'][str(u)][0] / hand(kp), 1, delta=.12); self.assertAlmostEqual(r[tag]['least squares'][str(u)][0] / hand(1e9), 1, delta=.2)

    def test_review_findings_hold_on_new_joints(self):
        c = json.loads((D / 'results-second.json').read_text())['confirmation']; t = c['track_healthy']; m = lambda tag, a: t[tag][a]['median_rms_mrad']
        for tag in ('as set up', 'as set up, stiff'): self.assertLess(abs(m(tag, 'stock drive') / m(tag, 'maker calibration') - 1), .05)       # set-up alone does not improve following
        self.assertGreater(m('as set up', 'stock drive with integrator') / m('as set up', 'least squares'), 1.7); self.assertLess(m('as set up, stiff', 'stock drive with integrator') / m('as set up, stiff', 'least squares'), 1.2)
        self.assertEqual(c['outcome']['slip']['motor side only']['silent'], 6); self.assertEqual(c['outcome']['slip']['+ push on the end stop']['silent'], 0)
        self.assertLess(c['sweep']['ratio']['0.03']['encoder'], 4)                 # open failure: the encoder step misses a 3% ratio error although its alarm is set at 2%
        self.assertLess(*c['wrong_turn_caught'])                                   # open failure: one power-up a motor turn away from home went unnoticed

    def test_heat_and_hold_checks(self):
        for r in json.loads((D / 'checks.json').read_text())['joints']:
            self.assertLess(abs(r['heat carried over']['kt_error_pct'] - r['cold start each move']['kt_error_pct']), .25); self.assertLess(r['hold']['1000 ms'], 17); self.assertGreater(r['hold']['50 ms'], 19.5)

    def test_document_quotes_the_tracked_results(self):
        c = json.loads((D / 'results-second.json').read_text())['confirmation']; text = (bm.TOP.parents[1] / 'docs' / 'independent-commercial' / 'COMMISSIONING.md').read_text(); arm = ('maker calibration', 'stock drive', 'stock drive with integrator', 'least squares')
        for tag, name in (('as set up', 'Soft'), ('as set up, stiff', 'Stiff')):
            row = next(l for l in text.splitlines() if l.startswith(f'| {name}, ')); got = [x.strip(' *') for x in row.split('|')[2:6]]
            self.assertEqual(got, [f"{c['track_healthy'][tag][a]['median_rms_mrad']:.1f}" for a in arm])
        for u, v in c['load'].items(): self.assertIn(f"| {u} | {v['ratio']}:1 | {v['can_deliver_nm']:.1f} | {v['stop']:.1f} | {v['clamp']:.1f} | {v['all']:.1f} |", text)
        for k in ('stop', 'clamp', 'all'): self.assertTrue(all(v[k] <= v['push_true_peak_nm'] for v in c['load'].values()), k)


if __name__ == '__main__':
    unittest.main()
