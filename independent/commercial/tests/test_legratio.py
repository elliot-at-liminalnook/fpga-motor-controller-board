"""Hand calculations, planted faults and document checks for studies/legratio. SPDX-License-Identifier: MIT"""
import json, re, sys, unittest
from math import sqrt
from pathlib import Path
import numpy as np
TOP = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(TOP))
from studies.legratio import checks, ease, land, parts, plant, stick, sweep
from studies.package import sweep as P
D = TOP / 'studies/legratio'; DOC = TOP.parents[1] / 'docs/independent-commercial/topics/LEGRATIO.md'
S, E, L, K, C = (json.loads((D / f'{n}.json').read_text()) for n in ('sweep', 'ease', 'land', 'stick', 'checks'))
TWO = 'two-stage planetary'


class Sums(unittest.TestCase):
    def test_hold_current_by_hand(self):
        # 12:1, two stages: load share .0965 + .0204 x 1.0965 = .1189, fixed .6086. Motor 0.0827 N.m/A, taken from the catalogue. Saturation adds under 1%.
        kt = P.MOTORS['M8325s']['kt']
        for name, torque in (('expected | motor pays all', 17.28 * 1.1189 + .6086), ('expected | load only', 17.28), ('bad day | motor pays all', 17.28 * 1.2377 + 1.2171), ('bad day | load only', 17.28)):
            amps = torque / 12 / kt / (.9 if 'bad' in name else 1); self.assertAlmostEqual(S['by_ratio']['12'][TWO][name]['hold_A'] / amps, 1., delta=.015, msg=name)

    def test_standing_heat_margin_by_hand(self):
        # rise per cold watt that ends at 110 C from 40 C, one phase carries all: margin = allowed amps / amps - 1
        m = P.MOTORS['M8325s']; a = .0039; k = 70 / (1 + a * 15 + a * 70); allowed = sqrt(k / (1.5 * m['r'] * 1.3 * 2 * m['rth'])); r = S['by_ratio']['12'][TWO]['bad day | motor pays all']
        self.assertAlmostEqual(allowed / r['hold_A'] - 1, r['heat'], delta=.01)

    def test_how_close_easing_must_get(self):
        n = S['how close must easing get']; F = 2 * (.1189 * 17.28 + .6086); self.assertAlmostEqual(n['12:1, 9 cells']['friction_Nm'], F, delta=.02)
        # heat margin at the load alone is the room left for extra torque
        self.assertAlmostEqual(n['12:1, 9 cells']['motor_over_load'], 1 + S['by_ratio']['12'][TWO]['bad day | load only']['heat'], delta=.01)
        self.assertAlmostEqual(n['12:1, 9 cells']['sway_motor_over_load'], sqrt(17.28**2 + F**2) / 17.28, delta=.001)

    def test_reflected_inertia(self): self.assertAlmostEqual(S['by_ratio']['12']['reflected_inertia']['our_rotor'], 5.33e-4 * 144, delta=3e-4)

    def test_planets(self): self.assertEqual([parts.planets(n) for n in (6, 9, 12, 13, 14, 16)], [3, 3, 3, 2, 2, 2])

    def test_belt(self): self.assertAlmostEqual(parts.belt(34.56), 34.56 / .06 / 712, places=6)

    def test_verdicts(self):
        r = S['by_ratio']; self.assertGreater(r['12'][TWO]['expected | motor pays all']['least'], .15); self.assertLess(r['12'][TWO]['bad day | motor pays all']['least'], 0); self.assertGreater(r['12'][TWO]['bad day | load only']['least'], .05)
        self.assertGreater(r['15'][TWO]['bad day | motor pays all']['least'], 0); self.assertLess(r['14'][TWO]['bad day | motor pays all']['least'], 0)

    def test_planted_worse_friction_fails(self):
        g = sweep.gear(TWO); d = next(x for x in sweep.DRIVES if x[2] == 20000); j = lambda f: P.joint('heavy', P.MOTORS['M8325s'], 15., 9, d, {**P.BAD, 'friction': f, 'rest': 1.}, gear=g)['ok']; self.assertTrue(j(2.)); self.assertFalse(j(3.))


class WhatCouldOverturnIt(unittest.TestCase):
    """Added after the review of 2026-12-22."""
    def test_checks_come_back(self):
        for n in ('12', '15'):
            for c in checks.CASES: self.assertEqual(checks.least(float(n), c), C['by_job']['synthetic leg'][n][c]); self.assertAlmostEqual(C['by_job']['synthetic leg'][n][c][0], S['by_ratio'][n][TWO][c.replace(', pays all', ' | motor pays all').replace(', load only', ' | load only')]['least'], delta=.001)

    def test_the_robots_knee_by_hand(self):
        # 53.55 N.m, doubled two-stage friction, a motor 10% weak. 12:1 asks (53.55 x 1.2377 + 1.217) / 12 = 5.62 N.m, more than .9 of what 60 A gives; 14:1 asks 4.82
        m = P.MOTORS['M8325s']; can = .9 * P.gf.torque(m, m['imax']); need = lambda n: (53.55 * 1.2377 + 1.2171) / n; self.assertGreater(need(12.), can * .99); self.assertLess(need(14.), can)
        r = C['by_job']['robot knee, fast crouch, stands easy']; self.assertEqual(r['12']['bad day, load only'][1], 'motor torque'); self.assertLess(r['12']['bad day, load only'][0], 0)
        h = C['by_job']['robot knee, holds a half crouch']; self.assertLess(h['12']['expected, load only'][0], 0); self.assertGreater(h['15']['expected, pays all'][0], 0); self.assertTrue(all(v['bad day, load only'][0] < 0 for v in h.values()))

    def test_torque_lost_at_high_current(self):
        r = C['torque lost at high current like the small U8']; self.assertLess(r['12']['expected, load only'][0], 0); self.assertGreater(r['15']['expected, pays all'][0], 0); self.assertTrue(all(v['bad day, load only'][0] < 0 for v in r.values()))

    def test_cooling_moves_the_margin(self):
        # heat margin goes with 1 / sqrt(heat path): 1.084 / sqrt(1.1) = 1.033, 1.084 / sqrt(1.2) = .989
        h = C['motor heat path, times the estimate']; base = 1 + h['1']['12:1 eased'][0]
        for x in ('1.1', '1.2'): self.assertAlmostEqual(1 + h[x]['12:1 eased'][0], base / sqrt(float(x)), delta=.004)


class Landing(unittest.TestCase):
    def one(self, **k):
        p = dict(body=8., foot=.35, reflected=2., floor=6e4, damper=0., drag=0., entry=0., speed=1., push=0., nominal=1., rate=1., damping=0., offset=0.)
        return plant.land({a: np.array([float(b)]) for a, b in p.items()}, dt=2e-6, T=.012, **k)

    def test_peak_and_gear_force_by_hand(self):
        r = self.one(); hand = plant.hand_peak(8., .35, 2., 6e4, 1.); self.assertAlmostEqual(r['peak'][0] / hand, 1., delta=.08)
        # The gear carries what the inertia ties to the body: body x J / (J + M), of the foot's stop.
        tied = 2 * 8 / 10.; self.assertAlmostEqual(r['gear'][0] / (hand * tied / (.35 + tied)), 1., delta=.12)

    def test_soft_foot_is_springs_in_series(self):
        a = self.one(foot=3e4)['peak'][0]; self.assertAlmostEqual(a / self.one()['peak'][0], sqrt((3e4 / 9e4)), delta=.05)

    def test_copy_gives_the_published_figures(self):
        import csv; self.assertEqual([L['plain'][n]['worst_N'] for n in ('8', '12', '14')], [466, 627, 698])
        self.assertEqual(land.landing(12., land.OURS), L['heavier_rotor']['12'])


class Stick(unittest.TestCase):
    def test_pause_finder(self):
        q = np.r_[np.linspace(0, 1, 100), np.full(60, 1.), np.linspace(1, 0, 100)]; p = [x for x in stick.pauses(q, .01, .25)]; self.assertEqual(len(p), 1); self.assertAlmostEqual(p[0][0], 99, delta=2)
        self.assertEqual(stick.pauses(np.linspace(0, 1, 200), .01, .25), [])

    def test_lifting_rests_high_and_lowering_rests_low(self):
        for m, r in K['servos'].items(): self.assertGreater(r['lifting']['s_median'], .5, m); self.assertLess(r['lowering']['s_median'], -.5, m)


def jt_end(s): return ease.jt.T0 + 1.5          # when the slow lift's command stops


class Easing(unittest.TestCase):
    def test_live(self):
        w = lambda **k: ease.way('slow lift', extra=1.0, **k)
        r = ease.run([w(law=dict(on=0)), w(law=dict(rate=12.)), w(guess=.6, law=dict(rate=12.)), ease.way('slow lift', extra=2., guess=1.4), w(law=dict(rate=40., slip=.2, floor=0., shove=1.))])
        for x in r: self.assertNotIn('error', x)
        kt = P.MOTORS['M8325s']['kt']
        for x in r[:4]:
            self.assertAlmostEqual(x['iq_a'], x['joint_nm'] / 12 / kt, delta=.03 * x['iq_a']); self.assertLess(x['first_s'], 1.25)          # hand: current = torque / ratio / kt
        self.assertGreater(r[0]['s'], .6); self.assertFalse(ease.good(r[0]))                                   # nothing eases it: it stays high in the band
        self.assertAlmostEqual(r[1]['joint_nm'], 17.28, delta=.35); self.assertTrue(ease.good(r[1]))           # eased to the load
        self.assertLess(r[2]['joint_nm'], 17.28); self.assertLess(r[2]['sag_mrad'], 4.)                       # load underestimated: stops at the slip
        self.assertLess(r[3]['joint_nm'], 17.28 * 1.083); self.assertGreater(r[3]['sag_mrad'], -4.)            # overestimated: stops at the climb
        self.assertFalse(ease.good(r[4]))                                                                      # planted: a law that ignores the slip is caught

    def test_last_settling_movement_is_not_a_slip(self):
        """The reviewer's joint: friction 1.67 times one stage, 370 N.m/rad, sticky 1.22, slow lift, estimate 0.926. The first law began to ease at 1.76 s, took a last settling movement for a slip
        34 ms later, put 8% back and left the motor at 1.31 times the load. The law of today must end below the load it was told."""
        s = dict(friction=1.67, sticky=1.22, stiff=370., guess=.926, stages=1); r = ease.run([ease.way('slow lift', extra=2.6, law=law, **s) for law in (ease.FIRST, {})])
        self.assertGreater(r[0]['joint_nm'] / 17.28, 1.25); self.assertLess(r[0]['back_t'] - r[0]['ease_t'], .05); self.assertLess(r[1]['joint_nm'] / 17.28, 1.); self.assertGreater(r[1]['ease_t'] - jt_end(s), .14)

    def test_fresh_joints(self):
        """Repair chosen on the reviewer's joints, then run once on fresh ones."""
        a, b = E['repair'], E['confirm']; bad = lambda w: sum(v['over'] for k, v in a.items() if k.startswith(w + ' |')); self.assertGreater(bad('first law'), 5); self.assertEqual(bad('both'), 0); self.assertGreater(bad('wait 150 ms') * bad('slip limit 2 mrad'), 0)
        e = {k: v for k, v in b.items() if 'not eased' not in k}; self.assertEqual((sum(v['joints'] for v in e.values()), sum(v['over'] + v['errors'] + v['codes'] for v in e.values())), (288, 0)); self.assertLess(max(v['worst'] for v in e.values()), 1.08 + .005)

    def test_wrong_load_with_double_friction_runs_hot(self):
        """A joint told of far too much load climbs, so it stands near the top of its band; 8% comes off. Hand: (1 + .31) x .92 = 1.20 times the load, past the 1.083 allowed."""
        w = E['wrong']; self.assertAlmostEqual(w['slow lift | friction doubled | believes 1.5 of the load']['joint_nm'] / 17.28, 1.308 * .92, delta=.03); self.assertLess(max(abs(v['sag_mrad']) for v in w.values()), 3.)

    def test_friction_is_the_recommended_gears(self):
        # .6086 + .1189 x 17.28 = 2.66 N.m, 15% of the load; doubled, 31%
        f = ease.FRICTION[2]; band = f[0] + f[1] * 17.28; self.assertAlmostEqual(band, 2.66, delta=.01); self.assertAlmostEqual(band / 17.28, .154, delta=.001)

    def test_law_in_the_record_is_the_law_in_the_code(self): self.assertEqual(E['law'], ease.LAW)

    def test_confirmation(self):
        a, b = E['check']['as is'], E['check']['eased to the load']; self.assertEqual((a['units'], b['units'], b['errors'], b['codes']), (48, 48, 0, 0)); self.assertLessEqual(b['falls'], a['falls']); self.assertLess(b['motor_over_load_worst'], 1.1); self.assertGreater(a['motor_over_load_worst'], 1.15)


class Document(unittest.TestCase):
    def test_repair_counts(self):
        """The counts quoted for the first law and for each half of the repair, on seeds 5511 to 5513."""
        t = DOC.read_text(); n = lambda w: sum(E['repair'][f'{w} | seed {s}']['over'] for s in (5511, 5512, 5513)); worst = max(E['repair'][f'first law | seed {s}']['worst'] for s in (5511, 5512, 5513))
        self.assertIn(f"{n('first law')} of 144 joints did, the worst at {worst:.2f} times the load", t); self.assertEqual((n('wait 150 ms'), n('slip limit 2 mrad'), n('both')), (1, 1, 0)); self.assertIn('each still failed on 1 of 144', t)

    def test_tables_match_the_json(self):
        t = DOC.read_text(); body = lambda k: [[c.strip(' *') for c in l.strip('|\n').split('|')] for l in t.split(f'<!-- {k} -->')[1].split('<!-- end -->')[0].strip().splitlines()[2:]]
        pc = lambda v: 'fails' if v < 0 else f'{100 * v:.0f}%'
        for row in body('ratio'):
            n = row[0].split(':')[0]; r = S['by_ratio'][n]; k = r[TWO]; h = L['heavier_rotor'][n]
            self.assertEqual(row[1:], [pc(k[x]['least']) for x in ('expected | motor pays all', 'expected | load only', 'bad day | motor pays all', 'bad day | load only')] + [f"{h['worst_N']} N", f"{h['gear_Nm']:.0f} N·m", f"{r['reflected_inertia']['our_rotor']:.3f}", f"{k['backdrive_Nm']:.1f} N·m"], n)
        for row, key in zip(body('check'), ('as is', 'eased to the load', 'searching for the slip')):
            c = E['check'][key]; o = [r['joint_nm'] / float(re.search(r'load ([\d.]+)', r['way'])[1]) for r in c['rows']]
            self.assertEqual(row[1:], [f"{c['motor_over_load_mean']:.2f}", f"{c['motor_over_load_worst']:.2f}", f'{sum(x > 1.083 for x in o)} of 48', f"{c['sag_worst']:.1f} mrad"], key)
        T = C['by_job'] | {'lossy': C['torque lost at high current like the small U8']}; p2 = lambda v: 'fails' if v[0] < 0 else f'{100 * v[0]:.0f}%'
        rows = (('synthetic leg', 'expected, pays all'), ('synthetic leg', 'bad day, load only'), ('synthetic leg', 'bad day, pays all'), ('lossy', 'expected, pays all'), ('lossy', 'bad day, load only'), ('robot knee, fast crouch, stands easy', 'expected, pays all'), ('robot knee, holds a half crouch', 'expected, pays all'), ('robot knee, holds a half crouch', 'bad day, load only'))
        for row, (j, c) in zip(body('conditions'), rows, strict=True): self.assertEqual(row[1:], [p2(T[j][n][c]) for n in ('12', '14', '15', '16')], (j, c))
        for row, x in zip(body('cooling'), ('0.9', '1', '1.1', '1.2'), strict=True): self.assertEqual(row[1:], [p2(C['motor heat path, times the estimate'][x][k]) for k in ('12:1 eased', '15:1 not eased', '15:1 eased')], x)
        g = E['confirm']; one = lambda keys: (sum(g[k]['joints'] for k in keys), sum(g[k]['over'] for k in keys), max(g[k]['worst'] for k in keys), max(g[k]['most_A'] for k in keys))
        groups = ([f'12:1, seed {n}' for n in (7101, 7102, 7103)], [f'12:1, bad-day motor, seed {n}' for n in (7104, 7105)], ['15:1, seed 7106'], ['12:1, seed 7101, not eased'])
        for row, k in zip(body('confirm'), groups, strict=True): n, o, w, a = one(k); self.assertEqual(row[1:], [f'{o} of {n}', f'{w:.2f}', f'{a:.1f} A'], k)
        for row, m in zip(body('stick'), ('xm430', 'xm540', 'xh540')):
            q = K['servos'][m]; self.assertEqual(row[1:], [f"{q[w]['s_median']:+.2f} ({q[w]['pauses']})" for w in ('lifting', 'lowering')], m)

    def test_ends_with_limits_and_links_resolve(self):
        t = DOC.read_text(); self.assertEqual([l for l in t.splitlines() if l.startswith('## ')][-1], '## What this does not show')
        for u in re.findall(r'\]\((?!http)([^)#]+)', t): self.assertTrue((DOC.parent / u).exists(), u)


if __name__ == '__main__': unittest.main()
