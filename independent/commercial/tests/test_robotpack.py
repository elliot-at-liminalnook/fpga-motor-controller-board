"""The recommended parts on the whole robot: hand answers, the supply against an older independent program, planted errors, and the report's numbers. About 40 s."""
import json, math, re, sys, unittest
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
from independent.commercial.studies.robotpack import pack as P, runs as R               # noqa: E402
D = {p.stem: json.loads(p.read_text())['results'] for p in R.OUT.glob('*.json')}; DOC = ROOT / 'docs/independent-commercial/topics/ROBOTPACK.md'


class Robot(unittest.TestCase):
    def test_mass(self):
        """Leg: four heavy balls of 1.67 and one of .83 replace .6 .8 .9 .4 .3. Arm: five of .83 replace .5 .5 .5 .25 .15."""
        heavy, arm = .84 + .45 + .08 + .30, .23 + .45 + .05 + .10; hand = 30 + 2 * (4 * heavy + arm - 3.0) + 2 * (5 * arm - 1.9)
        self.assertAlmostEqual(R.body().mass, hand, delta=.01); self.assertAlmostEqual(hand, 43.52, delta=.01)

    def test_stand(self):
        """Weight on the floor, knee torque from the lever arm, current from the motor's torque constant."""
        b = R.body(); pl, F = R.plan(b, 'still', R.still, .1); r = P.Run(pl, b, limits=R.LIM['wide'], trace=20); r.go(0); r.zero(); r.go(2.); x = r.rows(); self.assertAlmostEqual(np.mean(x['fz'][-500:]), 43.52 * 9.81, delta=2.); self.assertLess(r.state()['down'], 0)
        lean = -pl[0, 4, 0]; below = P.MASS['heavy'] + P.MASS['arm'] + .9 + .5      # shin, ankle motors and foot hang below the knee
        hand = 43.52 * 9.81 / 2 * (.35 * math.sin(lean) - P.COP) - below * 9.81 * .35 * math.sin(lean) * .75; self.assertAlmostEqual(abs(F[0, 3]), hand, delta=.12 * hand)       # .75: rough middle of those masses

    def test_ankle_stiffness(self):
        """Upright needs more than m g h, h = .735 m sole to weight centre. Two ankles at 200 N.m/rad behind gears of 1,614, on a floor of 1,296 (our estimate), give 279: a push that beats gear friction must fell the robot. At 300 they give 365: it must not."""
        b = R.body(); need = 43.52 * 9.81 * .735; soft = 2 / (1 / 200 + 1 / 1614); firm = 2 / (1 / 300 + 1 / 1614); floor = 1296; s = lambda k: 1 / (1 / k + 1 / floor); self.assertLess(s(soft), need); self.assertGreater(s(firm), need)
        pl, _ = R.plan(b, 'still', R.still, .1)
        for kp, up in ((200., False), (300., True)):
            r = P.Run(pl, b, limits=R.LIM['wide'], joints=dict(ankle_pitch=dict(kp=kp))); r.push(.1, 5., 0.); r.go(6., True); self.assertEqual(r.state()['down'] < 0, up, kp)

    def test_one_motor_turn_out(self):
        """A drive that does not know which motor turn it is on is 2 pi / 14 = 25.7 degrees out: beyond the half-turn error limit, so it must switch off (fault 49)."""
        b = R.body(); pl, _ = R.plan(b, 'still', R.still, .1); pl = pl.copy(); r = P.Run(pl, b, limits=R.LIM['wide']); self.assertAlmostEqual(math.degrees(math.tau / 14), 25.7, delta=.05)
        bad = np.ascontiguousarray(r.plan.copy()); bad[:, 3, 0] += math.tau / 14; r.L.rp_plan(r.h, bad, len(bad), 1e-3, 0); r.go(2., True); self.assertEqual(r.joints()['left_knee']['fault'], 49); self.assertGreaterEqual(r.state()['down'], -1.)
        self.assertTrue(r.state()['down'] >= 0 or r.state()['rate'] == 0)

    def test_false_stop(self):
        """Gear wind-up alone is torque over stiffness: 35 / 1614 = .022 rad, past the watcher's .02. The crouch must be stopped at .02 and pass at .08."""
        self.assertGreater(35 / P.FRAME['k'], .02); b = R.body(); fn, T = R.crouch(1.)
        a = R.go(b, 'c1', fn, T, 'first'); self.assertFalse(a['up']); self.assertEqual({s['why'] for s in a['stops']}, {'cross'}); c = R.go(b, 'c1', fn, T, 'wide'); self.assertTrue(c['up'] and c['plan_done'] and not c['stops'])
        self.assertEqual(a, {**D['ground']['crouch 1.0 s, first']}); self.assertEqual(c, {**D['ground']['crouch 1.0 s, wide']})       # the tracked numbers come back


class Review(unittest.TestCase):
    """Added after the review of 2026-12-22."""
    def test_twist_rule(self):
        """The crouch passes at the watcher's own .02 once the twist is taken off. What is left by hand: friction (.41 + .0965 x 39) / 1614 = .0026, half the play .0029, stiffness 10% wrong .0024: .008."""
        b = R.body(); a = R.go(b, 'c1', *R.crouch(1.), **R.TWIST); self.assertTrue(a['up'] and a['plan_done'] and not a['stops']); self.assertAlmostEqual(a['seen_cross'], .0079, delta=.002)
        t = [x for n in range(6) for k, x in D[f'twist-{n}'].items() if 'twist measured' in k]; self.assertEqual(len(t), 60); self.assertLess(max(x['cross_heavy'] for x in t), P.LIMITS['heavy']['cross'][0] * .7); self.assertLess(max(x['cross_arm'] for x in t), P.LIMITS['arm']['cross'][1] * .7)

    def test_wrong_ratio(self):
        """Knees really 13:1 while the host believes 14:1. Standing at .4 rad the sensors differ by .4 x (1 - 13/14) = .0286 rad: past .02, not past .08. The wide limit must miss it and the robot falls; the twist rule must stop it before the plan starts."""
        self.assertTrue(.02 < .4 / 14 < .08); b = R.body(); k = dict(joints=dict(knee=dict(ratio=13.)), believe=R.KNEES)
        w = R.go(b, 'still2', R.still, 1.5, 'wide', **k); self.assertFalse(w['up']); self.assertEqual(w['stops'], [])
        t = R.go(b, 'still2', R.still, 1.5, **(R.TWIST | k)); self.assertTrue(t['up']); self.assertEqual({s['why'] for s in t['stops']}, {'cross'}); self.assertLess(max(s['t'] for s in t['stops']), 0.)
        for n in (13, 15): self.assertEqual(R.count(D, f'all four, knees really {n}:1, stand')[0], 12); self.assertTrue(all(D[f'fresh-{i}'][f'all four, knees really {n}:1, stand']['stops'] for i in range(36, 48)))

    def test_setup_ratio(self):
        """1 rad at the joint is n rad at the motor. Play (5.8 mrad) and twist may add about 1%, never the 7% between 13 and 14."""
        for n in (13., 14.): self.assertAlmostEqual(R.setup_ratio(n)['found'], n, delta=.012 * n)
        x = [abs(D[f'fresh-{i}'][f'set-up check, really {n}:1']['found'] - n) for i in range(36, 48) for n in (13, 14, 15)]; self.assertLess(max(x), .18); self.assertGreater(max(x), .17)

    def test_which_change_cures_what(self):
        c = lambda how, job: R.count(D, f'{how}, {job}'); crouch, lifts, hung = 'crouch 1.0 s', 'three lifts of 1 kg', 'hung knee lowering'
        self.assertEqual([c(h, crouch)[1] for h in ('twist rule only', 'twist rule, ankles 600', 'twist rule, shared wire', 'twist rule, strong brakes', 'all four')], [6] * 5)
        self.assertGreater(c('twist rule, ankles 600', lifts)[1], c('twist rule only', lifts)[1] + 5); self.assertEqual((c('twist rule, shared wire', hung)[0], c('twist rule, strong brakes', hung)[0]), (12, 0))
        for i in range(36, 48):                                                      # the deep crouch is a matter of the softer knee gear
            soft = min(P.unit(('confirmation', i))['stiff'][[3, 9]]) * P.FRAME['k']; x = D[f'fresh-{i}']['all four, crouch 1.0 s']; ok = x['up'] and x['plan_done'] and not x['stops']; self.assertEqual(ok, soft > 1270); self.assertTrue(ok or soft < 1140)
            for job in (crouch, lifts, 'shallow crouch'): s = sorted(D[f'fresh-{i}'][f'all four, {job}']['stops'], key=lambda s: s['t']); self.assertFalse(s and s[0]['why'] == 'cross')

    def test_arm_brake(self):
        """12.5 N.m of load, less gear friction of .41 + .0965 x 12.5 = 1.6: the brake must give 10.9 N.m. 10 slips, 11 holds."""
        b = {n: D['brake'][f'1 kg held in front, shoulder drive hangs, brake {n} N.m'] for n in (7, 10, 11, 14)}; load = b[11]['planned_arm_nm']; need = load - .4057 - .0965 * load; self.assertTrue(10 < need < 11, need); self.assertGreater(b[10]['worst_err'][1], 5); self.assertLess(b[11]['worst_err'][1], 1.5)

    def test_clamp_is_hardly_used(self):
        z = D['clamps']; self.assertLess(max(x['robot_volts'] for x in z.values()) - min(x['robot_volts'] for x in z.values()), .2); self.assertGreater(z['3 ohm']['bound_volts'], 46); self.assertLess(z['1 ohm']['bound_volts'], 46)

    def test_ratio_on_this_robot(self):
        """Standing current goes with one over the ratio, a little more for the motor's lost torque."""
        a = {n: D['gear'][f'{n}:1, hold a half crouch']['knee']['amps_rms_peak_phase'] for n in (12, 14, 15)}; self.assertAlmostEqual(a[12] / a[14], 14 / 12, delta=.03); self.assertAlmostEqual(a[14] / a[15], 15 / 14, delta=.02)
        self.assertAlmostEqual(R.still_end(10.)[0], R.warm('left_knee', [50.] * 3)['phases share heat']['end_C'], delta=.01)


class Supply(unittest.TestCase):
    def bus(self, x, watts, t=.02): o = np.zeros(8); P.lib().rp_bus_only(x, np.array(watts, float), 0., t, o); return o[::2], o[1::2]

    def test_against_regen(self):
        """studies/regen/bus.c, checked there against ngspice: four branches, a clamp on each, joints that return a constant 1294 W because their flywheels are huge."""
        x = P.supply_of(R.MIXED, tvs=0); own_n = 4.; c0, cb, ohm = x[3], x[13], x[14]; w, i, kt, rr = 200., 40., .1, .03; watts = 2 * (kt * i * w - 1.5 * rr * i * i); x[16::4] = own_n
        d = P.regen.robot(37.8, c0=c0, cb=cb, clamp_on=x[6], clamp_off=x[7], clamp_r=ohm, clamp_delay=x[8], clamp_at_branch=1, own_n=own_n, own_vbr=x[11], own_rd=x[12], nh=2., kth=kt, rph=rr, lph=0., ih=i, jh=1e9, wh0=w, na=0., tend=.02); r = P.regen.run(d); v, j = self.bus(x, [watts] * 4)
        self.assertAlmostEqual(v[0], r['branch_peak'], delta=.05); self.assertAlmostEqual(j.sum(), r['clamp_J'], delta=.02 * r['clamp_J']); self.assertGreater(r['clamp_J'], 50)

    def test_energy(self):
        """1294 W for 20 ms on four branches is 103.5 J; the clamps take it all but what the capacitors keep."""
        x = P.supply_of(R.MIXED); v, j = self.bus(x, [1294.] * 4); c = x[3] + sum(x[13::4]); kept = .5 * c * (40.3**2 - 37.8**2); self.assertAlmostEqual(j.sum(), 4 * 1294 * .02 - kept, delta=2.)

    def test_dead_clamps(self):
        """With every clamp dead the voltage settles where the diodes take all the power."""
        x = P.supply_of(R.MIXED, dead=(0, 1, 2, 3)); v, j = self.bus(x, [1294.] * 4); vbr, rd, ovbr, ord_ = x[9:13]; n, o = x[15], x[16]; lo, hi = 40., 60.
        for _ in range(60): m = (lo + hi) / 2; w = m * (max(0, n * (m - vbr) / rd) + max(0, o * (m - ovbr) / ord_)); lo, hi = (m, hi) if w < 1294 else (lo, m)
        self.assertAlmostEqual(v[0], m, delta=.1); self.assertEqual(j.sum(), 0)

    def test_planted_weak_clamp(self):
        """A 10 ohm resistor takes 170 W: the voltage must pass the 46 V at which the drives let go."""
        v, _ = self.bus(P.supply_of(R.MIXED, clamp=10.), [1294.] * 4); self.assertGreater(v.max(), 46); v, _ = self.bus(P.supply_of(R.MIXED), [1294.] * 4); self.assertLess(v.max(), 46)


class Power(unittest.TestCase):
    """Failure seen (studies/stepping, 2026-12-22): the drives' power was taken from the volts before dead time took its share."""
    def stand(self, true):
        """Joules drawn in 2 s of standing by the sum asked for, the current of every motor, and the board and motor values."""
        b = R.body(); pl, _ = R.plan(b, 'still', R.still, .1); L = P.lib(); L.rp_true_power(int(true)); r = P.Run(pl, b, limits=R.LIM['wide']); r.go(1.); s = np.zeros(2); L.rp_sums(s.ctypes); r.go(3.); L.rp_sums(s.ctypes); L.rp_true_power(1); return s, r

    def test_by_hand(self):
        """A robot that stands still does no work, so all it draws is heat. The knee: 1.5 x R x I^2 with R = .024 + .0017 + .0014 ohm, plus switching. Both knees and ankles alone cannot reach what the old sum says."""
        s, r = self.stand(True); old, new = s / 2.; j = r.joints(); heat = 0.
        for n, x in j.items():
            m = P.MOTORS['M8325s' if P.kind(n) == 'heavy' else 'be8108']; heat += 1.5 * (m['r'] + .0031) * x['a'] ** 2                       # peak current of the run, copper only
        self.assertGreater(new, .5 * heat); self.assertLess(new, 2.5 * heat); self.assertGreater(old, 2 * new)                                  # 2.5: switching heat on 24 boards comes on top of the copper

    def test_supply_runs_use_the_true_sum(self):
        """The branch volts and amps must follow the switch. Planted: the old sum."""
        a = [sum(self.stand(t)[1].supply()['a_1ms']) for t in (True, False)]; self.assertGreater(a[1], 1.5 * a[0]); x = D['nominal']['stand']; self.assertLess(max(x['amps_1ms']), .4)

    def test_dead_clamps_make_the_drives_let_go(self):
        """All four clamps dead, battery cut: every drive must trip, fault 34. One dead clamp: none."""
        z = D['limit']; self.assertEqual(len(z), 8); w = D['swing']['folding 0.4 s, battery cut, all clamps dead']; self.assertEqual(max(w['volts_top']), max(z['46 V, cooldown 256, all clamps dead']['volts_top']))
        for k, x in z.items():
            self.assertEqual(set(x['drive_faults'].values()), {34} if 'all' in k else set(), k); self.assertEqual(len(x['drive_faults']), 24 if 'all' in k else 0, k); self.assertLess(max(x['volts_top']), 54.); self.assertGreater(x['drawn_j']['old'], 1.4 * x['drawn_j']['true'])
        for v in ('46', '47.8'): self.assertTrue(0 < max(z[f'{v} V, cooldown 64, all clamps dead']['volts_top']) - float(v) < .5)                       # lets go at once
        x = P.supply_of(); vbr, rd = x[9:11]; self.assertAlmostEqual(max(z['46 V, cooldown 256, all clamps dead']['volts_top']), vbr, delta=.1)           # by hand: the diodes start at 52.08 V and 48 of them take 770 W with .004 V more

    def test_winding_energy_left_out(self):
        """What the model drops when a drive lets go at once: 1.5 x half L I^2 in eight heavy motors at 60 A, into 2.5 mF at 46 V."""
        m = P.MOTORS['M8325s']; j = 8 * 1.5 * .5 * m['ld'] * 60. ** 2; self.assertLess(j, .4); x = P.supply_of(); c = x[3] + sum(x[13::4]); self.assertAlmostEqual(c, 2.5e-3, delta=1e-4); self.assertLess(math.sqrt(46. ** 2 + 2 * j / c) - 46., 3.)


class Heat(unittest.TestCase):
    def test_lump(self):
        """10 A peak-phase turning: 1.5 * .024 * 100 = 3.6 W. End: 40 + R P (1 + .0039 * 15) / (1 - R P .0039)."""
        m = P.MOTORS['M8325s']; o = R.warm('left_knee', [50., 50., 50.])['phases share heat']; self.assertAlmostEqual(o['watts'], 3.6, delta=.05); rp = 1.273 * 3.6; self.assertAlmostEqual(m['rth'], 1.273, delta=.01)
        self.assertAlmostEqual(o['end_C'], 40 + rp * 1.0585 / (1 - rp * .0039), delta=.2); self.assertAlmostEqual(R.warm('left_knee', [100., 25., 25.])['hottest phase alone']['watts'], 2 * o['watts'], delta=.05)

    def test_hold(self):
        """Holding the deep crouch: planned torque less gear friction, over ratio and torque constant, is the current the run used."""
        j = D['heat-2']['hold the deep crouch']; t = j['planned_nm']['left_knee']; i = j['joints']['left_knee']['amps_rms_peak_phase']; self.assertLess(t / 1.2 / 14 / .083, i); self.assertGreater(t * 1.1 / 14 / .083, i)


class Report(unittest.TestCase):
    def test_sources(self):
        """Every number in the report that carries a {file: key: field} line below must be the tracked one."""
        text = DOC.read_text(); self.assertIn('What this does not show', text); self.assertTrue(text.rstrip().splitlines()[0].startswith('# '))
        for said, value in R.quoted(D): self.assertIn(said.format(value), text, said)

    def test_tables(self):
        text = DOC.read_text(); body = lambda k: [[c.strip(' *') for c in l.strip('|').split('|')] for l in text.split(f'<!-- {k} -->')[1].split('<!-- end -->')[0].strip().splitlines()[2:]]; c = lambda how, job: R.count(D, f'{how}, {job}'); of = lambda n: f'{n} of 12'
        for row, how in zip(body('cures'), ('as recommended', 'twist rule only', 'twist rule, ankles 600', 'twist rule, shared wire', 'twist rule, strong brakes', 'all four'), strict=True): self.assertEqual(row[1:], [of(c(how, 'crouch 1.0 s')[1]), of(c(how, 'three lifts of 1 kg')[1]), of(c(how, 'hung knee lowering')[0])], how)
        for row, how in zip(body('twist'), ('not taken off', 'catalogue', 'measured'), strict=True): x = [v for n in range(6) for k, v in D[f'twist-{n}'].items() if f'twist {how},' in k]; self.assertEqual(row[1:], [f"{max(v[q] for v in x):.3f} rad" for q in ('cross_heavy', 'cross_arm')], how)
        for row, job in zip(body('faults')[:3], ('crouch 1.0 s', 'shallow crouch', 'three lifts of 1 kg'), strict=True): u, f, n = c('all four', job); self.assertEqual(row[1], f'{u} of {n}, {f} finished', job)
        f = body('faults')[3:]; hip = sum(c('all four', f'left_{j}_pitch sensor freezes lowering')[0] for j in ('hip', 'ankle')); want = [of(c('all four', j)[0]) for j in ('hung knee lowering', 'leg bus lost lowering fast', 'left_knee sensor freezes lowering')] + [f'{hip} of 24'] + [of(c('all four', f'knee sensor slips {j}')[0]) for j in ('half a turn', 'half a turn back', 'a quarter turn', 'a quarter turn back')]; self.assertEqual([r[1] for r in f], want)
        for row, n in zip(body('ratio'), (13, 15), strict=True):
            x = lambda how, nm: D['wrong'][f'really {n}:1, counts matched at joint zero, {how}, {nm}']
            for how in ('first limits', 'twist rule'): self.assertTrue(x(how, 'crouch')['up'] and max(s['t'] for s in x(how, 'crouch')['stops']) < 0)
            self.assertEqual(x('wide limits', 'stand')['stops'], []); self.assertFalse(x('wide limits', 'crouch')['up'])
        self.assertAlmostEqual(D['wrong']['really 13:1, counts matched at joint zero, wide limits, stand']['fell_s'], 2.2, delta=.05)
        g = D['gear']; done = lambda x: 'finished' if x['up'] and x['plan_done'] and not x['stops'] else 'stopped'; ns = (12, 14, 15); six = lambda job: [f"{sum(done(D[f'gearfresh-{i}'][f'{n}:1, {job}']) == 'finished' for i in range(36, 42))} of 6" for n in ns]; amp = lambda n, bad: g[f"{n}:1{bad}, hold a half crouch"]['knee']['amps_rms_peak_phase']; end = lambda n, bad, w: '{:.0f} to {:.0f} °C'.format(*R.still_end(amp(n, bad), w))
        want = [[done(g[f'{n}:1, crouch 0.5 s']) for n in ns], six('crouch 0.5 s'), [done(g[f'{n}:1, bad day, crouch 1.0 s']) for n in ns], six('shallow crouch'), [f"{amp(n, ''):.1f} A" for n in ns], [end(n, '', 1.) for n in ns], [end(n, ', bad day', 1.3) for n in ns]]
        self.assertEqual([r[1:] for r in body('gears')], want)


if __name__ == '__main__': unittest.main()
