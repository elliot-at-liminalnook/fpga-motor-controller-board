"""Fast-loop study: hand checks, the 60 kHz adapter, and the numbers quoted in FASTLOOP.md. SPDX-License-Identifier: MIT
    bin/light python3 -m unittest tests.test_fastloop"""
import json
import math
import unittest
import numpy as np
from bench import bm
from studies.fastloop import build, model as m, study, tables, waves

HERE = bm.TOP / 'studies' / 'fastloop'
TAU = 2 * math.pi


def setUpModule():
    if not (m.O / 'fl_reve.so').exists():
        build.build()


class Hand(unittest.TestCase):
    def one_mass(self, jn, law, wall, gap=0., duration=.3, h=2e-6):
        """Second solver, written from the equations: one inertia, a wall and a perfect motor under the same law, whose speed
        reading passes the law's own 400 Hz filter a^2 s/(s+a)^2. Returns wall force every h seconds."""
        j = m.joint(jn)
        g = dict(kp=0., kd=0., v0=0., q1=1e9, ff=0., step=0., ts=1e9)
        g.update(law)
        J, k, c, top, a = j['J'], wall * j['arm']**2, 18 * j['arm']**2, .97 * j['M']['i_max_a'] * j['M']['kt_nm_a'], TAU * 400
        x = w = e1 = e2 = 0.
        out = np.empty(int(duration / h))
        for i in range(len(out)):
            t = i * h
            f = max(0., k * (x - gap) + c * w) if x > gap else 0.
            q, v = min(g['v0'] * max(0., t - .02), g['q1']), g['v0'] if 0 < g['v0'] * (t - .02) < g['q1'] else 0.
            tau = g['kp'] * (q - x) + g['kd'] * (v - e2) + g['ff'] + (g['step'] if t >= g['ts'] else 0.)
            w += h * (min(max(tau, -top), top) - f) / J
            x += h * w
            e1 += h * a * (w - e1)
            e2 += h * a * (e1 - e2)
            out[i] = f / j['arm']
        return out

    def test_impact(self):
        """A mass J at speed w meeting a spring k: contact lasts about pi*sqrt(J/k) = 2.55 ms, whatever the drive does. Peak from the second solver."""
        law, kw = m.TESTS['crash']('dd_light')
        r, j = m.run(m.case('dd_light', 'ideal', law, **kw)), m.joint('dd_light')
        self.assertAlmostEqual(r['peak'] / self.one_mass('dd_light', law, 250000., kw['gap'], kw['duration']).max(), 1, delta=.02)
        i = int(np.argmax(r['F'] > 0))
        n = int(np.argmax(r['F'][i + 5:] <= 0)) + 5
        self.assertAlmostEqual(n / 60000 / (math.pi * math.sqrt(j['J'] / (250000. * .05**2))), 1, delta=.05)

    def test_press_overshoot(self):
        """The textbook overshoot for this damping, 45 %, is not reached: the speed filter delays the damping. The second solver has it."""
        law, kw = m.TESTS['press_hard']('dd_light')
        want = self.one_mass('dd_light', law, 250000.)[75000:].max()
        for d, tol in (('ideal', .01), ('Rev E 60 kHz fast', .02), ('Rev E revised 20 kHz', .02)):
            r = m.run(m.case('dd_light', d, law, **kw))
            self.assertAlmostEqual(r['F'][9000:].max() / want, 1, delta=tol, msg=d)

    def test_filter_of_torque_errors(self):
        """waves.plant(): steady torque passes one to one; 417 Hz through a joint far above resonance falls as 1/(J w^2)."""
        Jm, k, arm = 4.6e-4, 25000., .05
        sys, n, f = waves.plant(Jm, None, .3, arm, k)
        t = np.arange(60000) / 60000
        self.assertAlmostEqual(waves.respond(sys, np.ones_like(t))[-1], 1 / arm, delta=1e-3 / arm)
        J, w = 1.3 * Jm, TAU * 417
        y = waves.respond(sys, np.sin(w * t))[30000:]
        kc, c = k * arm**2, 18 * arm**2
        self.assertAlmostEqual(np.abs(y).max() / (abs((kc + 1j * w * c) / (kc - J * w * w + 1j * w * c)) / arm), 1, delta=.01)
        self.assertAlmostEqual(f, math.sqrt(kc / J) / TAU, delta=.02 * f)
        geared, n, _ = waves.plant(Jm, 'planetary', 1., .4, 250000.)
        self.assertAlmostEqual(waves.respond(geared, np.ones(120000))[-1], 9 / .4, delta=.05)

    def test_shaker_torque(self):
        """Forcing M83 through the 417 Hz test takes J*w*v = 5.9 N.m peak, more than its 60 A torque of 4.98."""
        a = np.abs(waves.acceleration('vibrate', 144., 0., np.arange(6000) / 60000)).max()
        self.assertAlmostEqual(a * bm.MOTORS['M83']['rotor_j'], 5.895, delta=.01)
        x = np.arange(0, .11, 1e-6)                      # the slowdown must add up to 85 % of the speed
        self.assertAlmostEqual(np.trapezoid(waves.acceleration('collision', 144., 0., x), x) / 144, -.85, delta=.001)

    def test_first_peak_is_momentum(self):
        """Found in review: the first peak of a hit cannot tell good loops apart: speed times sqrt(stiffness * mass) plus the press
        gives it. A stock n1 does land 8 % higher."""
        j, r = m.joint('dd_light'), {x['drive']: x for x in json.loads((HERE / 'results.json').read_text())['grid'] if (x['joint'], x['test']) == ('dd_light', 'hit')}
        want = math.sqrt(250000. * j['J'] / j['arm']**2) + j['F']
        for d in ('Rev E 60 kHz fast', 'Rev E revised 20 kHz', 'moteus n1 60 kHz, fast settings'):
            self.assertAlmostEqual(r[d]['peak_n'] / want, 1, delta=.03, msg=d)

    def test_light_motor_contact(self):
        """Found in review: a real light-rotor motor was left out in direct drive. sqrt(k arm^2 / J) / 2 pi = 378 and 306 Hz, near 417."""
        for jn, J, arm, want in (('dd_mj', 7.1e-5, .04, 377.8), ('dd_mj_short', 6.1e-5, .03, 305.7)):
            self.assertAlmostEqual(math.sqrt(250000 * arm**2 / J) / TAU, want, delta=.1)
            self.assertAlmostEqual(m.contact(jn, 250000.)['f_hz'], want, delta=.1)

    def test_one_rotor_value(self):
        """Found in review: the two tests used different inertias for the same motor."""
        self.assertEqual(waves.ROTOR['M83'], bm.MOTORS['M83']['rotor_j'])
        self.assertEqual(waves.ROTOR['MJ'], bm.MOTORS['mj5208']['rotor_j'])


class Loop(unittest.TestCase):
    def shaken(self, variant, **options):
        more = bm.merge(m.REVE, {'options': {'variant': variant, **options}, 'mech': {'speed_amp': 7.2, 'speed_hz': 417}, 'sense': {'bandwidth_hz': 1.06e6}})
        r = bm.run(bm.case(str(m.O / 'fl_reve.so'), 'M83', speed=14.4, iq=15, duration=.06, more=more), trace=True)
        self.assertTrue(r.ok and not r['tele_fault'], r.err)
        e = r.tr['torque'][r.tr['t'] > .03] / 1.245 - 1
        return 100 * float(np.sqrt(np.mean(e**2)))

    def test_same_as_the_project(self):
        """The shared bench must rank the three loops like Revision E's own simulator, whose medians for M83 are 1.05, 3.02 and 11.79 %."""
        fast, late, slow = (self.shaken(v) for v in (1, 2, 0))
        self.assertLess(fast, 1.2)
        self.assertAlmostEqual(late, 3.02, delta=.4)
        self.assertAlmostEqual(slow, 11.79, delta=1.2)

    def test_steady(self):
        for v in (0, 1, 2):
            r = bm.run(bm.case(str(m.O / 'fl_reve.so'), 'H-low', speed=192., iq=30, duration=.06, more=bm.merge(m.REVE, {'options': {'variant': v}, 'windows': [{'t0': .03, 't1': .06}]})))
            self.assertAlmostEqual(r.win()['iq'], 30, delta=.03)

    def test_current_through_zero_is_not_a_stop(self):
        """Found while building: the VESC releases its bridge whenever the request passes 50 mA. That was first counted as a shutdown."""
        law, kw = m.TESTS['hit']('dd_light')
        r = m.run(m.case('dd_light', 'VESC 6, as detected', law, **kw))
        self.assertEqual((r['err'], r['off'], r['fault']), ('', None, 0))

    def test_build_names_do_not_collide(self):
        """Found by bin/check: a second reve_small.so under build/ stopped tests.test_bench_reve from finding its adapter."""
        ours = {p.name for p in m.O.glob('*.so')}
        others = {p.name for p in (bm.TOP / 'build').glob('*/*.so') if p.parent.name != 'fastloop'}
        self.assertEqual(ours & others, set())

    def test_units_start_off_the_wall(self):
        """Found in the first run of `units`: a random start angle put unit 1 inside the wall, 1,547 N before anything moved."""
        law, kw = m.TESTS['press_hard']('dd_light')
        dev = bm.device('confirmation', 1, 100.)
        self.assertGreater(abs(dev['motor']['theta0_rad']), .1)
        wrong = m.run(m.case('dd_light', 'Rev E 60 kHz fast', law, **{**kw, 'more': dev}))
        right = m.run(m.case('dd_light', 'Rev E 60 kHz fast', law, **{**kw, 'more': study.on_joint(dev)}))
        self.assertGreater(wrong['peak'], 1000)
        self.assertLess(right['peak'], 60)

    def test_strong_shake_separates_the_loops(self):
        """Found in review: the first report said no verdict changes. It does under a 3.4 N.m, 417 Hz shake on a hard wall."""
        law, kw = m.TESTS['shake_strong']('dd_light')
        ref = m.run(m.case('dd_light', 'ideal', law, **kw))
        ok = {d: m.score('shake_strong', 'dd_light', m.run(m.case('dd_light', d, law, **kw)), ref)['task'] for d in ('Rev E 60 kHz fast', 'Rev E revised 20 kHz', 'moteus n1 60 kHz, fast settings', 'VESC 6, tuned')}
        self.assertEqual(list(ok.values()), [True, False, True, True])

    def test_ladder_is_fine_enough(self):
        """Found in review: 1.4x steps hid that one late pulse keeps most of the stiffness gain. At 200 Hz late holds and 20 kHz hums."""
        self.assertLess(max(b / a for a, b in zip(study.LADDER, study.LADDER[1:])), 1.065)
        best = [study.stiff('dd_light', d, freqs=(200,))['best_hz'] for d in ('Rev E 60 kHz fast', 'Rev E 60 kHz delayed', 'Rev E revised 20 kHz')]
        self.assertEqual(best, [200, 200, 0])

    def test_noise_reaches_the_drive(self):
        """Found in review: n1 ran at 0.6 code where the maker's plots show about 2. A simulated unit must not reset it either."""
        law, kw = m.TESTS['press']('dd_light')
        for more in ({}, bm.device('confirmation', 1, 165.)):
            for d, want in (('moteus n1 60 kHz', 2.06), ('moteus x1 15 kHz', 4.5), ('VESC 6, tuned', .6), ('ideal', 0)):
                if d != 'ideal' or not more:
                    self.assertEqual(m.case('dd_light', d, law, **{**kw, 'more': more})['sense']['noise_codes'], want)

    def test_score_sees_a_bad_drive(self):
        """Planted fault: a drive that delivers 15 % too little must fail both verdicts."""
        law, kw = m.TESTS['press']('dd_light')
        ref = m.run(m.case('dd_light', 'ideal', law, **kw))
        bad = m.run(m.case('dd_light', 'Rev E 60 kHz fast', {**law, 'ff': .85 * law['ff'], 'step': .85 * law['step']}, **kw))
        s = m.score('press', 'dd_light', bad, ref)
        self.assertEqual((s['ok'], s['screen'], s['task']), (True, False, False))


class Files(unittest.TestCase):
    def test_reproduction(self):
        r = json.loads((HERE / 'repro.json').read_text())
        self.assertEqual((r['rows'], r['verdicts_differing']), (1344, 0))
        self.assertLess(r['worst_relative_difference'], 1e-6)
        self.assertEqual({k: r['committed_full'][k] for k in r['committed_full']}, dict(before1=821, rapid1=704, late_full=765, fast_full=958))

    def test_quoted_verdicts(self):
        """The counts in FASTLOOP.md. Joints that exist, without the full-speed stop; the stop; confirmation units; the strong shake on fresh units."""
        r = json.loads((HERE / 'results.json').read_text())
        real = [x for x in r['grid'] if x['joint'] != 'dd_extreme']
        v = tables.verdicts([x for x in real if x['test'] != 'crash'])
        names = ('Rev E 60 kHz fast', 'Rev E 60 kHz delayed', 'Rev E revised 20 kHz', 'moteus n1 60 kHz, fast settings', 'moteus n1 20 kHz, as calibrated', 'VESC 6, tuned', 'VESC 6, as detected')
        three = lambda t: [(t[k]['task'], t[k]['screen'], t[k]['run']) for k in names if k in t]
        self.assertEqual(three(v), [(67, 58, 68), (67, 57, 68), (67, 56, 68), (65, 43, 68), (66, 23, 68), (67, 49, 68), (65, 18, 68)])
        c = tables.verdicts([x for x in real if x['test'] == 'crash'])
        self.assertEqual([c[k]['task'] for k in names], [10, 10, 10, 10, 7, 9, 2])
        self.assertEqual(three(tables.verdicts(r['units'])), [(72, 66, 72), (72, 62, 72), (72, 54, 72), (72, 62, 72), (66, 22, 72), (72, 43, 72)])
        for part in (real, r['units']):
            self.assertEqual(tables.flips(part), ([], []))
        light = [x for x in r['strong'] if x['joint'] in ('dd_light', 'dd_low')]
        self.assertEqual({x['unit'] for x in light}, set(range(6, 12)))
        self.assertEqual([t[0] for t in three(tables.verdicts(light))], [12, 6, 0, 12, 12, 12])
        self.assertEqual(tables.verdicts(light)['moteus n1 30 kHz']['task'], 2)
        self.assertEqual(len(tables.excited([x for x in real if x['test'] != 'crash'])), 7)
        hard = lambda d: [x for x in r['units'] if x['test'] == 'press_hard' and x['joint'] in ('dd_light', 'dd_low', 'dd_mj') and x['drive'] == d]
        self.assertEqual([sum(x['screen'] for x in hard(d)) for d in names[:4]], [13, 9, 0, 10])
        self.assertEqual([round(max(x['force_max'] for x in hard(d) if x['joint'] != 'dd_mj'), 1) for d in (names[0], names[2])], [5.1, 8.2])

    def test_quoted_sweep(self):
        """Where the verdict changes, where it changes the other way, and how easily the case goes away."""
        r = json.loads((HERE / 'results.json').read_text())
        ok = {(x['joint'], round(x['shake_nm'], 1), x['drive']): bool(x.get('task')) for x in r['sweep']}
        split = lambda a, b: sorted((j, t) for j, t, d in ok if d == a and ok[j, t, a] and not ok[j, t, b] and not j.startswith(('dd_mj', 'dd_finger')))
        a, b = 'Rev E 60 kHz fast', 'Rev E revised 20 kHz'
        self.assertEqual(split(a, b), [(j, t) for j in ('dd_light', 'dd_low') for t in (2.5, 2.9, 3.4, 3.8)])
        self.assertEqual(split(b, a), [('dd_arm', 3.6)])
        self.assertEqual(split(a, 'moteus n1 60 kHz, fast settings') + split(a, 'VESC 6, tuned'), [])
        lost = [x['lost_ideal'] for x in r['sweep'] if x['joint'] == 'dd_light' and x['drive'] == a and 2.4 < x['shake_nm'] < 3.9]
        self.assertEqual((round(min(lost), 2), round(max(lost), 2)), (.32, .44))
        v = {(x['change'], x['drive']): bool(x.get('task')) for x in r['vary'] if x['joint'] == 'dd_light'}
        self.assertEqual(len({c for c, _ in v}), 14)
        self.assertEqual({c for c, d in v if d == a and v[c, a] and not v[c, b]}, {'as is', 'wall 1000 kN/m'})

    def test_quoted_extras(self):
        r = json.loads((HERE / 'results.json').read_text())
        hit = {(x['joint'], x['drive']): x for x in r['grid'] if x['test'] == 'hit' and x['ok']}
        a, b = (hit['dd_light', d] for d in ('Rev E 60 kHz fast', 'Rev E revised 20 kHz'))
        for x, second, settle, hand in ((a, .007, 2.8, 67), (b, .038, 12.8, 308)):
            self.assertAlmostEqual(x['second_n'] / x['second_ideal_n'] - 1, second, delta=.002)
            self.assertAlmostEqual(x['settle_ms'] - x['settle_ideal_ms'], settle, delta=.6)
            self.assertAlmostEqual(x['hand_um'], hand, delta=2)
        best = {(x['joint'], x['drive']): x['best_hz'] for x in r['stiff']}
        gain = lambda j, d: (best[j, d] / best[j, 'Rev E revised 20 kHz'])**2
        direct = ('dd_light', 'dd_low', 'dd_mj', 'dd_finger')
        self.assertEqual([round(gain(j, 'Rev E 60 kHz fast'), 1) for j in direct], [1.8, 1.8, 1.4, 1.8])
        for j in direct:                                 # one late pulse keeps a third to two thirds of the gain
            kept = (gain(j, 'Rev E 60 kHz delayed') - 1) / (gain(j, 'Rev E 60 kHz fast') - 1)
            self.assertTrue(.32 < kept < .67, (j, kept))
        n = [sum(bool(x.get('task')) for x in r['noise'] if x['codes'] == c and x['test'] != 'shake_strong' and 'fast' in x['drive']) for c in (.6, 2.06, 4.7)]
        self.assertEqual(n, [59, 59, 51])
        p = json.loads((HERE / 'repro.json').read_text())['scores']
        self.assertEqual(sum(p['fast_full'][k] - p['rapid1'][k] for k in ('collision', 'vibrate')), 71)
        w = m.contact('dd_light', 250000.)['f_hz']
        self.assertAlmostEqual(w, math.sqrt(625 / 4.125e-4) / TAU, delta=.1)

    def test_quoted_filtering(self):
        w = json.loads((HERE / 'waves.json').read_text())
        n = {(x['joint'], x['wall'], x['mode']): x['passed'] for x in w['counts'] if x['rotor_scale'] == 1}
        row = lambda j, wall: [n[j, wall, k] for k in ('fast_full', 'late_full', 'before1', 'rapid1')]
        self.assertEqual(row('motor torque', ''), [105, 85, 89, 80])
        self.assertEqual(row('direct, light link', 'hard damped'), [111, 97, 103, 86])
        self.assertEqual(row('direct, light link', 'wall damped'), [112, 112, 112, 97])
        self.assertEqual(row('cable 6:1', 'hard damped'), [112, 112, 112, 97])
        self.assertEqual(row('planetary 9:1', 'hard damped'), [112, 112, 112, 101])
        self.assertEqual(row('direct, arm', 'hard damped'), [110, 91, 99, 84])
        s = tables.shaker(w['rows'])
        for motion, low, high in (('vibrate', 1.8, 20), ('collision', 7.8, 87)):
            x = [v[1] for k, v in s.items() if k[0] == motion]
            self.assertAlmostEqual(min(x), low, delta=.1)
            self.assertAlmostEqual(max(x), high, delta=.5)


if __name__ == '__main__':
    unittest.main()
