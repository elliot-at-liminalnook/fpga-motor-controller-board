"""Hand calculations and failure cases for studies/tasks. SPDX-License-Identifier: MIT"""
import json, math, subprocess as sp, unittest
import numpy as np
from independent.commercial.studies.tasks import tasks as T, study as S, tables as B, drives as D, recheck as R
from independent.commercial.bench import bm
G = 9.80665


def setUpModule():
    if not (T.OUT / 'sim.so').exists(): sp.run([str(T.HERE / 'build.sh')], check=True, capture_output=True)


def clean(task, joint, **k):
    x = T.unit(task, joint, level=0.); x.update(cog1=0., cog2=0., **k); return x


class Fast(unittest.TestCase):
    def test_free_impact_peak(self):  # mass hitting a spring with no drive: peak = v sqrt(k m)
        x = clean('wall', 'direct', wc=0., gap=0.); p = T.law('wall', 'direct', x=x); p.update(K=0., D=0., fhold=0., vapp=0., thr=1e9); v = .12
        r = T.ideal(x, p, w0=v / x['arm'], T=.05); m = x['J'] / x['arm']**2
        self.assertAlmostEqual(r['peak'] / (v * math.sqrt(25000 * m)), 1, delta=.005)

    def test_current_bias_becomes_force(self):  # 20 mA x 0.02 N.m/A x 10 / 35 mm = 114 mN with no sensor, about 0 with one
        for sensor, hand in ((None, .02 * .02 * 10 / .035), ('perfect', 0.)):
            x = clean('force', 'cable', f1=0.); p = T.law('force', 'cable', sensor=sensor, loop_hz=100000)
            f = [T.ideal(x, p, bias=b)['F'][3500] for b in (0., .02)]
            self.assertAlmostEqual(f[1] - f[0], hand, delta=.002)

    def test_friction_becomes_force(self):  # tendon, 1 N: fixed 2.88 mN.m plus 1.28% of the load, over 35 mm, is missing while pressing harder
        x = clean('force', 'tendon'); r = T.ideal(x, T.law('force', 'tendon', loop_hz=100000)); f = r['F'][(r['t'] > 1.6) & (r['t'] < 1.65)].mean()
        self.assertAlmostEqual(f, (1 * .035 - .00288) / 1.0128 / .035, delta=.004)

    def test_play_hides_from_a_motor_encoder(self):  # output is free inside the gap: half of 5.76 mrad each way, plus the spring's wind-up
        x = clean('hold', 'planetary', f0=0., f1=0.); p = T.law('hold', 'planetary', x=x, loop_hz=100000, kscale=2.5, igain=3., dgain=.5, fv=3000.); r = T.ideal(x, p, T=1.5)
        self.assertAlmostEqual(r['q'][-1], .00576 / 2 + x['text'] / 1614, delta=1e-4)

    def test_slide_distance(self):  # grip lost for good: a = g - 2 mu F / m, then nothing stops it; and a grip that arrives in time
        t = np.arange(0, .56, 1e-4); mu = .33
        r = dict(err='', t=t + T.T0, F=np.where(t < .41, 1.5, 3.), q=t * 0, peak=3.); s = T._score('slip', None, r)
        a1 = G - 2 * mu * 1.5 / .15; a2 = 2 * mu * 3 / .15 - G; v = a1 * .012; self.assertAlmostEqual(s['err'], 1e3 * (.5 * v * .012 + v * v / 2 / a2), delta=.02)

    def test_balance_equivalent_matches_the_wheeled_body(self):  # the reduced pendulum against the full linear two-body equations
        mb, l, r, M = 3., .25, .06, .5; ml, Mt, I = mb * l, mb + M, mb * l * l * 4 / 3; x = clean('balance', 'direct'); th, tau = .03, .2
        # [Mt, ml; ml, I][x'', th''] = [-tau/r, m g l th + tau], tau = reaction on the body
        acc = np.linalg.solve([[Mt, ml], [ml, I]], [-tau / r, ml * G * th + tau])[1]
        self.assertAlmostEqual(acc, (-x['grav'] * th + tau) / x['Jl'], delta=1e-9)

    def test_landing_blow_gives_the_drop_speed(self):  # 0.1 m drop: sqrt(2 x 9.80665 x 0.1) = 1.400 m/s on a 0.2 m lever = 7.0 rad/s, delivered after the drives are awake
        x = T.unit('land', 'planetary8', level=0.); u = x['text'] * (x['tx1'] - x['tx0']) / x['Jl']; self.assertAlmostEqual(u / 7.0, 1, delta=.101); self.assertGreaterEqual(x['tx0'], .06)

    def test_step_size(self):
        for task, j in (('force', 'tendon'), ('wall', 'planetary'), ('land', 'planetary8')):
            x = T.unit(task, j, 'development', 1); p = T.law(task, j, sensor='perfect' if task != 'land' else None, x=x, igain=.3)
            a, b = (T.score(task, x, T.ideal(x, p, h=h, dec=1e-4 / h)) for h in (1e-5, 2.5e-6)); self.assertAlmostEqual(a['err'], b['err'], delta=.02 * abs(b['err']) + .01); self.assertAlmostEqual(a['peak'] / b['peak'], 1, delta=.01)

    def test_planted_wrong_way_force_correction_is_caught(self):
        x = T.unit('force', 'cable', 'development', 0); p = T.law('force', 'cable', sensor='perfect', loop_hz=100000)
        self.assertTrue(T.score('force', x, T.ideal(x, p))['ok']); p['ki'] = -p['ki']; self.assertFalse(T.score('force', x, T.ideal(x, p))['ok'])

    def test_host_sums_force_error_at_the_right_speed(self):  # once 20 times too slow: a 1 kHz host reading a 20,000/s pad added 1/20,000 s per 1 ms step
        # 20 mA of error is 114.3 mN; an integral of 10/s must leave 114.3 exp(-10 x 0.2) = 15.5 mN after 0.2 s, wherever the law runs. The old sum left 103.
        x = clean('force', 'cable', f1=0., s_gain=0., s_off=0.)
        for where, delay in ((0, 0.), (1, .001), (2, .001)):
            p = T.law('force', 'cable', sensor='perfect', loop_hz=100000, where=where, delay=delay); p['ki'] = 10.
            f = [np.interp(T.T0 + .2, *(lambda r: (r['t'], r['F']))(T.ideal(x, p, bias=b))) for b in (0., .02)]
            self.assertAlmostEqual(f[1] - f[0], .02 * .02 * 10 / .035 * math.exp(-2), delta=.0015, msg=f'where={where}')

    def test_a_brief_slip_outside_the_band_fails_with_a_good_mean(self):  # the rule TASKS.md first left out: no moment further off than 2.5 times the mean limit
        t = np.arange(0, 2.0, 1e-4) + T.T0; F = np.zeros_like(t)
        for k, (f, _) in enumerate(T.LEVELS): F[t - T.T0 > .4 * k + .06] = f
        r = dict(err='', t=t, F=F, q=t * 0, peak=1.); self.assertTrue(T._score('force', None, r)['ok'])
        F[np.abs(t - T.T0 - .38) < .0005] += .013; s = T._score('force', None, r); self.assertFalse(s['ok']); self.assertTrue(s['mean_ok']); self.assertAlmostEqual(s['means'][0], .013 * .001 / .045, delta=4e-5)

    def test_nudge_score(self):  # PROTOCOL.md job 3 on made-up records: exact, 0.2 gf short (pass), 0.3 gf short (fail), and right steps with too much shake
        t = np.arange(0, .86, 1e-4) + T.T0; on = (t - T.T0 >= .45) & (t - T.T0 < .65)
        def go(short, shake=0.): r = [dict(t=t, q=t, F=4.5 + s * (1 - short) * T.GF * on + shake * T.GF * np.sin(2 * math.pi * 200 * t), peak=4.6) for s in (0, 1, -1)]; return T._score('nudge', None, dict(r[0], trials=r))
        self.assertTrue(go(0)['ok']); self.assertTrue(go(.2)['ok']); self.assertAlmostEqual(go(.2)['err'], .2 * 9.80665, delta=.03); self.assertFalse(go(.3)['ok']); self.assertFalse(go(0, 1.1)['ok']); self.assertTrue(go(0, .9)['ok'])

    def test_wave_score(self):  # job 10: a finger that never follows the +-0.1 N wave is off by 0.1/sqrt 2 = 70.7 mN RMS; one 0.03 rad late by 2.1 mN
        t = np.arange(0, 1.3, 1e-4) + T.T0; w = 10 * math.pi
        still, late = (T._score('wave', None, dict(t=t, F=1 + F, q=t * 0, peak=1.1)) for F in (0 * t, .1 * np.sin(w * (t - T.T0 - .3) - .03)))
        self.assertAlmostEqual(still['err'], 70.71, delta=.05); self.assertFalse(still['ok']); self.assertAlmostEqual(late['err'], 100 * 2 * math.sin(.015) / math.sqrt(2), delta=.01); self.assertTrue(late['ok'])

    def test_wave_and_nudge_are_asked_for(self):  # the law's request, seen through a stiff frictionless joint with a perfect source
        x = clean('wave', 'cable', f1=0.); p = T.law('wave', 'cable', loop_hz=100000); s = T._score('wave', x, T.ideal(x, p)); self.assertTrue(s['ok'])
        # what is left is the law's own damping: D x the joint's speed, over the 35 mm lever
        self.assertAlmostEqual(s['err'], 1e3 * p['D'] * (.1 / x['wk'] / .035 * 10 * math.pi) / .035 / math.sqrt(2), delta=1.)
        x = clean('nudge', 'cable', f1=0.); s = T.trial('nudge', x, T.law('nudge', 'cable', loop_hz=100000), lambda x, p, free: T.ideal(x, p)); self.assertTrue(s['ok']); self.assertLess(s['err'], .1)

    def test_comparison_arithmetic(self):
        self.assertEqual(B.sign_test([1] * 10 + [0, 1], [0] * 10 + [0, 1]), (10, 0, 2 / 1024)); self.assertEqual(B.sign_test([1, 0], [0, 1])[2], 1.)
        one = lambda v: dict.fromkeys(B.NAMES, v); self.assertTrue(B.saturated(one([1] * 12))); self.assertTrue(B.saturated(one([0] * 12))); p = one([1] * 12); p['ideal'] = [0] * 6 + [1] * 6; self.assertFalse(B.saturated(p))
        p = {('hold', 'cable', 'none'): dict(a=[1] * 12, b=[0] * 12), ('slip', 'cable', 'pad'): dict(a=[1] * 12, b=[1] * 12), ('slip', 'tendon', 'pad'): dict(a=[1] * 12, b=[1] * 12)}; m, ci, _ = B.gap(p, 'a', 'b')
        self.assertEqual((m, ci), (50., (50., 50.)))   # two families count equally although one has two pairs

    def test_sensor_average_is_late_by_half_its_window(self):  # ramp of force: 50 ms mean lags 25 ms, so detection at 20 mm/s on 2,500 N/m comes about 25 ms late
        x = clean('detect', 'direct', gap=.0008 / .035); d = []
        for s in ('perfect', 'hx711_80'):
            p = T.law('detect', 'direct', sensor=s, loop_hz=100000); p['s_noise'] = 0.; r = T.ideal(x, p); d.append(r['tdet'] - r['tc'])
        self.assertGreater(d[1] - d[0], .008); self.assertLess(d[1] - d[0], .025 + .0125)


@unittest.skipUnless((T.OUT / 'task_smoke.so').exists(), 'run studies/tasks/build.sh')
class Bench(unittest.TestCase):
    def test_fast_simulator_agrees_with_the_switched_bench(self):  # same law, same joint, a plain current loop at 1.1 kHz
        # the smoke loop's invented 0.5 mohm shunt gives 80 mA per code, so the finger case gets a 5 mohm one
        for task, j, kw in (('force', 'cable', dict(sensor='perfect', igain=.3)), ('wall', 'direct', dict(sensor='perfect', igain=.1)), ('land', 'planetary8', {})):
            x = T.unit(task, j, 'development', 0); p = T.law(task, j, x=x, fv=200., loop_hz=30000, **kw)   # at 1,000 Hz, 14-bit steps on a gearless joint make both chatter, not alike
            a = T.ideal(x, p, bm=14, bw=1100, calc=1); b = T.bench('smoke', x, p, more={'board': {'shunt_ohm': .005}} if task == 'force' else None); sa, sb = T.score(task, x, a), T.score(task, x, b)
            self.assertAlmostEqual(sb['peak'] / sa['peak'], 1, delta=.04, msg=task); self.assertAlmostEqual(sb['err'], sa['err'], delta=.1 * T.SCALE[task], msg=task)

    @unittest.skipUnless((T.OUT / 'task_moteus_x1.so').exists(), 'moteus not built')
    def test_moteus_is_awake_before_the_leg_lands(self):  # once failed 6 of 12: it spends its first 25 ms or so measuring its current zeros
        x = T.unit('land', 'planetary10', 'development', 0); p = T.law('land', 'planetary10', x=x, dgain=1, fv=1000., kscale=2.5, native=1, loop_hz=20000); r = T.bench('moteus_x1', x, p, stage='moteus_x1', dead=875e-9, more={'options': {'servo.fet_junction_hot_start': 0}})
        self.assertLess(abs(r['i'][r['raw'].tr['t'] < .015]).max(), .5); self.assertTrue(T.score('land', x, r)['ok'])

    @unittest.skipUnless((T.OUT / 'task_moteus.so').exists() and (T.OUT / 'task_reve_small.so').exists(), 'drives not built')
    def test_who_measures_its_own_zero(self):  # the first heat test gave Revision E a 25 C zero at 60 C while moteus measured its own at 60 C
        x = T.unit('force', 'x_bare', 'development', 0); short = {'duration_s': .25}; got = {}
        for n in (R.R5, R.LOCAL):
            lib, place, kw, _, rate = D.setup(n, 'force', 'x_bare'); p = T.law('force', 'x_bare', x=x, comp=1, dgain=2, fv=1000., loop_hz=rate, **place)
            for w in (25, 60): kw2 = {**kw, 'span': D.SPAN.get(n, 82.5), 'more': bm.merge(bm.merge(kw['more'], short), bm.merge(D.WARM, {'sense': {'cal_temp_c': w}}))}; r = T.bench(lib, x, p, **kw2); got[n, w] = float(r['F'][r['t'] > T.T0 + .12].mean())
        self.assertGreater(abs(got[R.R5, 25] - got[R.R5, 60]), .005); self.assertEqual(got[R.LOCAL, 25], got[R.LOCAL, 60])

    def test_options_reach_the_drive_and_bad_ones_are_refused(self):
        x = T.unit('land', 'planetary8', level=0.); p = T.law('land', 'planetary8', x=x); r = T.bench('smoke', x, p, more={'duration_s': .02, 'options': {'t_nonsense': 1.}}); self.assertIn('t_nonsense', r['err'])


class Records(unittest.TestCase):
    def test_tracked_results_are_complete(self):
        for name in ('removal.json', 'drives.json', 'recheck.json'):
            f = T.HERE / name
            if not f.exists(): self.skipTest(name)
            rows = json.loads(f.read_text())['rows']; keys = [json.dumps([r.get(k) for k in ('task', 'joint', 'group', 'label', 'set', 'drive', 'cell')]) for r in rows]
            self.assertEqual(len(keys), len(set(keys))); self.assertTrue(all(r['ok'] == sum(r['per']) and len(r['per']) == r['n'] for r in rows))

    def test_recheck_covers_every_cell_with_fresh_units_where_it_says_so(self):
        rows = {r['cell']: r for r in json.loads(R.OUT.read_text())['rows']}; self.assertEqual(set(rows), set(R.CELLS))
        for n, r in rows.items():
            self.assertEqual(r['units'], R.CELLS[n]['units'])
            if 'same search' in n or n.startswith(('noise-retuned', 'nudge', 'wave', 'grip')): self.assertGreaterEqual(min(r['units']), 12, n)

    def test_quoted_numbers(self):  # every table row of TASKS.md that compares drives, rebuilt from the tracked files
        doc = (T.bm.TOP.parents[1] / 'docs/independent-commercial/TASKS.md').read_text(); say = lambda *t: [self.assertIn(x, doc) for x in t]
        d = {(r['task'], r['joint'], r['set'], r['drive']): r for r in B.load('drives.json')}; c = {r['cell']: r for r in B.load('recheck.json')}; ok = lambda n: c[n]['ok']
        both = lambda n: B.tendon(B.TENDON[n]); L, S_, R4, G = R.LOCAL, R.STOCK, R.R4, R.LOCAL + ', gain 40'
        a, b = both(f'all 48 units, {L}'); _, g = both(f'all 48 units, {G}'); _, s = both('moteus as sold'); ideal = d['force', 'tendon', 'pad', 'ideal']['ok'] + ok('tendon/same search/ideal')
        say(f'| Tendon, pad, 48 units | {ideal} of 30 tried | **{sum(a)}** | {sum(b)} | {sum(g)} | {sum(s)} of 30 tried |'); self.assertEqual((B.sign_test(a, b)[1], B.sign_test(a, g)[1]), (0, 0)); self.assertAlmostEqual(B.sign_test(a, b)[2], .0002, delta=5e-5); self.assertAlmostEqual(B.sign_test(a, g)[2], .016, delta=5e-4)
        for label, j, t in (('Cable 10:1, pad', 'cable', 'pad'), ('Gearless, no sensor', 'direct', 'none'), ('Cable 10:1, no sensor', 'cable', 'none')):
            v = [d['force', j, t, n]['ok'] for n in ('ideal', R4, L, S_)]; say(f'| {label}, 12 units | {v[0]} | {v[1]} | {v[2]} | not run | {v[3]} |')
        v = [ok(f'nudge/cable/{n}') for n in ('ideal', R4, L, G, S_)]; say('| 1 gram-force steps on 4.5 N, cable, pad, 12 units | ' + ' | '.join(map(str, v)) + ' |')
        v = [ok(f'wave/cable/{n}') + ok(f'wave/tendon/{n}') for n in ('ideal', R4, L, G, S_)]; say('| 5 Hz force wave, cable and tendon, pad, 24 units | ' + ' | '.join(map(str, v)) + ' |')
        for k in (2.1, 4.5): say(f'| {k} codes | ' + ' | '.join(str(ok(f'noise/{j}/{k}/{n}')) for j in ('cable', 'tendon') for n in (R4, L, G)) + ' |')
        say(f"| 0.6 codes, assumed so far | {d['force', 'cable', 'pad', R4]['ok']} | {d['force', 'cable', 'pad', L]['ok']} | not run | {d['force', 'tendon', 'pad', R4]['ok']} | {d['force', 'tendon', 'pad', L]['ok']} | {sum(c[f'tendon/recorded gains/{G}']['per'][:12])} |")
        self.assertEqual([ok(f'noise-retuned/cable/2.1/{n}') for n in (L, G)], [0, 4]); self.assertEqual([ok(f'nau7802/{n}') for n in (f'cable/{R4}', f'cable/{S_}', 'tendon/ideal', f'tendon/{R4}', f'tendon/{L}', f'tendon/{S_}')], [12, 10, 7, 5, 1, 0])
        tot = lambda tasks, n: sum(r['ok'] for k, r in d.items() if k[0] in tasks and k[3] == n and not k[1].startswith('x_')); cols = ('ideal', R4, L, S_, R.VESC)
        for label, t in (('Slip, 2 fingers', ('slip',)), ('Touch detection, 3 cases', ('detect',)), ('Arm meets a wall, 5 cases', ('wall', 'soft')), ('Balance on a wheel', ('balance',)), ('Landing, 2 gear ratios', ('land',)), ('Holding a dropped load', ('hold',))): say(f'| {label} | ' + ' | '.join(str(tot(t, n)) for n in cols) + ' |')
        self.assertEqual({tuple(c[f'track/same search/{n}']['per']) for n in ('ideal', R4, R.R5, L, S_, 'VESC, local loop')}, {tuple(c['track/same search/ideal']['per'])}); self.assertEqual(ok('track/same search/ideal'), 10)
        p = B.pairs(B.load('drives.json')); self.assertEqual((len(p), sum(B.saturated(v) for v in p.values())), (19, 14))
        self.assertEqual([ok(f'place/{n}') for n in ('hold/VESC, local loop', 'hold/Revision E, torque from host', 'force cable/VESC, local loop', 'force tendon/VESC, local loop', 'force direct/VESC, local loop', 'force tendon/Revision E, pad on 1 kHz host')], [12, 0, 0, 0, 7, 12])
        self.assertEqual([d['force', j, t, R.VESC]['ok'] for j, t in (('cable', 'pad'), ('tendon', 'pad'), ('direct', 'none'))], [0, 1, 8]); self.assertEqual([ok(f'heat/zero at {w} C/{n}') for n in (R.R5, L) for w in (25, 60)], [1, 12, 0, 0]); self.assertEqual([ok(f'cogging/{k} mN.m/{R4}') for k in (.01, .02, .05)], [12, 8, 0])
        for n, k, e in ((R4, 12, 3.1), (S_, 0, 21.7), ('moteus, stock, gain 40', 3, 12.0)): r = d['force', 'x_bare', 'none', n]; self.assertEqual(r['ok'], k); self.assertAlmostEqual(r['err50'], e, delta=.051)
        self.assertEqual([d['force', 'x_lowl', s, n]['ok'] for n in (R.R5, L) for s in ('none', 'pad')], [11, 7, 0, 0]); self.assertEqual([round(5000 * d['force', 'tendon', 'pad', n]['buzz50'], 1) for n in (R.VESC, L, R4)], [23.5, 3.6, .4])

    def test_quoted_thresholds(self):
        th = B.thresholds(B.load('removal.json')); fine = [('force', 'direct', 'pad'), ('force', 'cable', 'pad'), ('force', 'tendon', 'pad'), ('nudge', 'cable', 'pad'), ('wave', 'cable', 'pad'), ('force', 'direct', 'none')]
        for k in fine: self.assertEqual((th[k]['noise'], th[k]['bandwidth']), (.02, None), k)
        self.assertTrue(all(v.get('rate') is None for v in th.values())); self.assertEqual({k for k, v in th.items() if v.get('bandwidth') and k[0] != 'track' and v['ideal']['ok']}, {('detect', 'cable', 'pad')})
        host = lambda g, ms: {k[:2] for k, v in th.items() if v.get(g) == ms and k[0] != 'track'}
        self.assertEqual(host('host_outer', .001), set()); self.assertEqual(host('host_outer', .005), {('wall', 'harmonic'), ('wave', 'cable')}); self.assertLessEqual({('force', 'tendon'), ('nudge', 'cable'), ('slip', 'cable')}, host('host_outer', .01)); self.assertEqual(host('host_all', .001), {('hold', 'cable'), ('wall', 'harmonic'), ('wall', 'cable')})
        self.assertTrue(all(th[k][g] is None for g in ('host_outer', 'host_all') for k in (('balance', 'direct', 'none'), ('soft', 'planetary', 'pad'))))


if __name__ == '__main__': unittest.main()
