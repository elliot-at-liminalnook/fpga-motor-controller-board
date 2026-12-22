"""studies/falsestop against hand calculations, planted failures, and the report against its files. SPDX-License-Identifier: MIT. OUR SIMULATION, no measurements.

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_falsestop      from the repository root"""
import hashlib, json, math, re, subprocess as sp, sys, tempfile, unittest
from pathlib import Path
import numpy as np
from independent.commercial.studies.falsestop import rates as Q
DOC = Q.TOP.parents[1] / 'docs/independent-commercial/topics/FALSESTOP.md'; PROGRAMS = 'life life_original duty_arm winding onebad'.split()


def setUpModule():
    if not all((Q.WORK / p).exists() for p in PROGRAMS): sp.run([str(Q.HERE / 'build.sh')], check=True, capture_output=True)
def run(name, *a): return sp.run([str(Q.WORK / name), *map(str, a)], check=True, capture_output=True, text=True).stdout


class Kit:
    """Run a block with the other arm's numbers."""
    def __init__(self, name): self.k = name
    def __enter__(self): self.old = {a: getattr(Q, a) for a in ('R', 'KT', 'PP', 'L', 'IMAX', 'SHUNT', 'PSI', 'FLOOR', 'N', 'RESID')}; [setattr(Q, a, Q.KITS[self.k][a]) for a in self.old if a in Q.KITS[self.k]]; Q.PSI = Q.KT / 1.5 / Q.PP; Q.FLOOR = .06 * 150 * Q.PSI if self.k == 'old' else Q.FLOOR; Q.RESID = dict.fromkeys(('own', 'sensor', 'learned'), (.04, .006)) if self.k == 'old' else Q.RESID
    def __exit__(self, *a): [setattr(Q, x, v) for x, v in self.old.items()]


class Winding(unittest.TestCase):
    """A joint at steady current and speed, 20 s, no noise unless planted."""
    def go(self, i, w, **k):
        z = dict(r=.1, psi=.00476, l=1e-4, imax=30, r_err=0, psi_err=0, l_err=0, dead=0, rise=0, gain=0, offset=0, noise=0, ang=0, seconds=20) | k
        with tempfile.NamedTemporaryFile(dir=Q.WORK, suffix='.f32') as f:
            (np.minimum(np.arange(20001) / 2000, 1)[:, None] * np.array([i, w] * 3)).astype('f4').tofile(f)      # two seconds to get there, so the check's own speed filter is not what is tested
            f.flush(); return json.loads(run('winding', f.name, 1, *(f'{a}={b}' for a, b in z.items())))
    def test_resistance_error_by_hand(self):
        r = self.go(20., 100., r_err=-.25)      # set-up 0.075, assumed 0.09: 0.01 ohm x 20 A / 0.00476 V s = 42 rad/s. Room 150 + 0.25 x 0.09 x 20 / 0.00476 = 244.5
        self.assertAlmostEqual(r['top'], .01 * 20 / .00476 / (150 + .25 * .09 * 20 / .00476), delta=.012); self.assertEqual(r['why'], 0)
    def test_magnet_error_by_hand(self): r = self.go(.01, 800., psi_err=-.2, emf=150, mid=1); self.assertAlmostEqual(r['top'], .2 / .8 * 800 / 150, delta=.05); self.assertGreater(r['why'], 0)      # 200 rad/s against 150: it must stop
    def test_the_formula_agrees(self):
        with Kit('old'): self.agrees()
    def agrees(self):
        i, w = 20., 300.; D = dict(hi=np.full((1, 1, 1, 3, 30), -1e9), lo=np.full((1, 1, 1, 3, 30), 1e9)); k = 19; D['hi'][..., 1, k] = D['lo'][..., 1, k] = w; o = np.ones((1, 3)); z = np.zeros((1, 1), int)
        m = dict(r=o * 1.5, psi=o * 1.05, l=o, dead=o * 0, ang=o * 0, t0=o * 25); f = Q.share(D, m, np.full((1, 1, 1, 3), 25.), 'own', Q.WIDE, (z, z), 0.)[0, 0, 1]
        s = self.go(i, w, r=.15, r_err=-1 / 3, psi=Q.PSI[1] * 1.05, psi_err=1 / 1.05 - 1); self.assertAlmostEqual((f - .06) / 1.05, s['top'], delta=.03)
    def test_a_resistance_twice_the_set_up_value_stops_a_healthy_joint(self): self.assertGreater(self.go(28., 100., r=.2, r_err=-.5)['why'], 0)
    def test_learning_finds_the_resistance_and_does_not_learn_a_fault_away(self):
        with tempfile.NamedTemporaryFile(dir=Q.WORK, suffix='.f32') as f:
            t = np.arange(240001) * 1e-3; z = np.stack([18 * np.sin(1.1 * t), 250 * np.sin(.7 * t)] * 3, 1).astype('f4'); z.tofile(f); f.flush(); a = [f.name, 1, 'r=.1', 'psi=.00476', 'l=1e-4', 'imax=30', 'dead=0', 'gain=0', 'offset=0', 'ang=0', 'rise=0', 'seconds=240', 'mode=2', 'r_err=-.15']
            r = json.loads(run('winding', *a)); self.assertAlmostEqual(r['r_learned'], .1, delta=.002); self.assertEqual(r['why'], 0)
            s = json.loads(run('winding', *a, 'fault=1', 'size=.8', 't_fault=200')); self.assertEqual(s['why'], 2); self.assertGreaterEqual(s['at'], 200); self.assertLess(s['at'], 205)
    def test_three_currents(self):
        a, b, c = (self.go(20., 100., offset=x, seed=4) for x in (0., 1., 2.)); self.assertLess(a['sum_top'], 1e-3); self.assertGreater(b['sum_top'], .1); self.assertAlmostEqual(c['sum_top'] / b['sum_top'], 2, delta=.05)
        self.assertEqual(self.go(20., 100., offset=.99 * 4.5 / b['sum_top'], seed=4)['why'], 0); self.assertEqual(self.go(20., 100., offset=1.05 * 4.5 / b['sum_top'], seed=4)['why'], 3)      # 0.15 x 30 A = 4.5 A is where it must start to stop


class Counting(unittest.TestCase):
    def test_original_order_age_mistake_is_the_only_change(self):
        a = 'hours=.2 unit0=3000 units=2 arm=1 stream=14 loss=.03'.split(); old = run('life_original', *a); strip = lambda x: [{k: v for k, v in json.loads(l).items() if k not in ('own_age',)} for l in x.splitlines() if l]
        self.assertEqual(strip(old), strip(run('life', *a, 'own_age=0'))); self.assertNotEqual(strip(old), strip(run('life', *a, 'own_age=1')))
        o = (Q.HERE / 'snap/watcher/life.cpp').read_text(); self.assertEqual(len(re.findall(r'\bdouble cp\[3\].*\bca = 0', o)), 1); self.assertIn('ca[3]', (Q.HERE / 'life.cpp').read_text())
    def test_the_copies_are_unchanged(self):
        for l in (Q.HERE / 'snap/SHA256SUMS').read_text().splitlines():
            m = re.match(r'([0-9a-f]{64})\s+\*?(\S+)', l)
            if m: p = Q.HERE / 'snap' / m[2]; p = p if p.exists() else Q.HERE / m[2]; self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), m[1], m[2])
    def test_supply_rail_by_energy(self):
        v = list(map(float, run('duty_arm', 'arm=1', 'rail_w=100').split())); self.assertAlmostEqual(v[3], math.sqrt(36**2 + 2 * 100 * .01 / 2.4e-3), delta=.05); self.assertLess(v[1], 38.5); self.assertLess(v[0], 36.01); self.assertGreater(v[3], 44)      # the last one would trip the 8 V check


class OneReading(unittest.TestCase):
    def test_revision_e_latches_on_one_and_the_jump_check_on_ten(self):
        g = lambda *a: json.loads(run('onebad', *a, 20)); self.assertEqual(g('angle', 1, .5)['reve_code'], 64); self.assertEqual(g('angle', 1, .1)['reve_code'], 0); self.assertEqual([g(k, 1, 0)['reve_code'] for k in ('parity', 'flag', 'missing')], [2, 4, 512]); self.assertEqual([g('angle', n, .5)['jump_check'] for n in (1, 9, 10)], [0, 0, 1])
    def test_revision_e_reads_20000_times_a_second(self):
        """Failure kept: the first table used 10,000. By hand: 500 h x 3600 s x 20,000 x 1e-9 = 36."""
        self.assertIn('20 kHz, one transfer per tick', (Q.HERE / 'snap/reve/track.h').read_text()); G = Q.load('glitch'); self.assertAlmostEqual(next(r for r in G['rows'] if r['chance_per_reading'] == 1e-9)['revision_e_per_joint_500h'], 36, delta=.01); self.assertAlmostEqual(1 / G['largest_chance_for_0632_per_branch']['revision_e'] / 1e9, 4 * 500 * 3600 * 2e4 / .632 / 1e9, places=3)


class Statistics(unittest.TestCase):
    def test_limits_by_hand(self):
        self.assertAlmostEqual(Q.share_limit(0, 1400), 1 - .05**(1 / 1400), places=9); self.assertAlmostEqual(Q.poisson_limit(0, 2369), .632, delta=.001); self.assertAlmostEqual(Q.zero_limit(1e6, 100, 100), 3.0 * 500 / 1e4, delta=.001)
        self.assertAlmostEqual((1 + Q.zero_limit(.5, 10, 100) / 500 * 100 / .5)**(-.5 * 10), .05, places=6)      # the promise itself: no stop on ten machines has a 5 % chance at the limit
    def test_shared_duty_widens_the_range(self):
        """Failure kept: 16,000 arms reused 95 duties, and all stops came from two of them. A range that redraws arms alone is then far too narrow. By hand: 40 stops on 2 of 100 duties. Redrawing duties, their number is Poisson(2), so the total has sd 40 / sqrt 2 = 28. For free arms, redrawn twice (as duties and as machines), sqrt 80 = 9. The skewed tails take some of that 3 away."""
        g = np.random.default_rng(2); d = np.repeat(np.arange(100), 40); w = np.zeros(4000, int); c = np.zeros(4000, int); c[:20] = 1; c[40:60] = 1; f = lambda x: np.diff(Q.redraw_shared(c, 10, x, w))[0]; lone = f(np.arange(4000)); self.assertGreater(f(d), 2 * lone)
    def test_ranges_say_how_often_they_hold(self): c = Q.load('coverage')['cases']; [self.assertGreater(x['shared_duty_and_warmth_first'], .93) for x in c.values()]; [self.assertLess(x['machines_as_if_independent'], .92) for x in c.values()]
    def test_clusters_widen_the_range(self):
        even = np.zeros((300, 5), int); even[:20, 0] = 1; lump = np.zeros((300, 5), int); lump[:4] = 1; w = lambda y: np.diff(Q.redraw(y, 1, 1000))[0]; self.assertEqual(even.sum(), lump.sum()); self.assertGreater(w(lump), 1.35 * w(even))      # same 20 stops, on 20 machines or on 4. By hand, sd of the total: sqrt(20 x 1.8) = 6 against sqrt(4 x 25) = 10, so 1.67 times wider
    def test_shape_recovers_a_known_spread(self): g = np.random.default_rng(3); y = g.poisson(g.gamma(.3, 1 / .3, 20000) * 2); self.assertAlmostEqual(Q.shape(y[y > 0], 20000), .3, delta=.03)
    def test_a_check_that_should_trip_does(self):
        with Kit('old'): self.trips()
    def trips(self):
        g = np.random.default_rng(1); D = dict(hi=np.full((1, 1, 6, 3, 30), 300.), lo=np.full((1, 1, 6, 3, 30), -300.)); z = np.zeros((500, 1), int); T = np.full((500, 1, 6, 3), 60.); s = {w: Q.summary(Q.share(D, Q.motors(g, w, 500), T, w, Q.WIDE, (z, z)))['bad_machines'] for w in ('maker', 'learned')}; self.assertGreater(s['maker'], 10); self.assertLess(s['learned'], s['maker'] / 10)
    def test_sum_limit_by_hand(self):
        """Shoulder at its highest current i, elbow likewise: gains and shunts +4, -4, -4 % at the worst angle give 2 x 4 % x i, three drifts of 10 uV/K x 50 K / 0.5 mohm = 1 A each give 3 A."""
        c = Q.load('currents'); [self.assertAlmostEqual(c['who']['moteus']['sum_by_hand_a'][j], .08 * c['highest_current_a'][j] + 3., places=6) for j in range(3)]; self.assertAlmostEqual(.08 * 13.9 + 3, 4.1, delta=.02)      # the reviewer's elbow: over 20 % of 20 A
        b = c['who']['moteus']['limits']; self.assertGreater(b['15% of peak']['bad'], 20 * max(1, b['6 A']['bad'])); self.assertGreater(b['20% of peak']['bad'], b['6 A']['bad']); self.assertGreater(b['3 A']['bad'], b['4 A']['bad'])


class Page(unittest.TestCase):
    def test_the_page_quotes_the_results(self):
        from independent.commercial.studies.falsestop import page
        d = DOC.read_text(); self.assertNotIn('@', d); [self.assertIn(v, d, k) for k, v in page.facts().items()]; self.assertTrue(d.split('\n## ')[-1].startswith('What this does not show'))
    def test_the_formula_is_not_far_below_the_real_check(self):
        T = Q.load('windings')['parts']; x = np.array([y[1:] for p in T.values() for v in p['formula_against_15_khz'].values() for y in v]); self.assertEqual(len(x), 30); self.assertLessEqual((x[:, 1] - x[:, 0]).max(), Q.LOW + .005)      # LOW is carried through the results as the pessimistic column
    def test_recount_reproduces_the_watcher_page(self): r = Q.load('recount')['rows']; self.assertEqual([r[k]['the_machines_of_watcher_md']['drops'] for k in ('arm_loss.01_age0', 'heavy_loss.01_age0')], [9, 2])
    def test_development_arms_are_kept_out_of_the_result(self): self.assertNotEqual(Q.KITS['package']['dev'], Q.KITS['package']['conf']); self.assertEqual(Q.load('winding')['duty_machines'], 200)
    def test_the_arm_is_the_recommended_one(self):
        """Failure kept: 0.06 was counted on 8:1 gears and 7 pole pairs, which nobody recommends. spec.py and catalog.py must agree with what is simulated here."""
        sys.path[:0] = [str(Q.TOP), str(Q.TOP / 'studies/gearing')]; from catalog import MOTORS; from studies.package import spec
        self.assertEqual(Q.load('winding')['kit'], 'package'); c = re.search(r'PACK = \{3, (.*)\};', (Q.HERE / 'duty.cpp').read_text())[1]; z = [[float(x) for x in g.split(',')] for g in re.findall(r'\{([^{}]*)\}', c)]
        for j, (kind, m) in enumerate((('heavy', 'M8325s'), ('arm', 'be8108'), ('arm', 'be8108'))):
            J, M = spec.JOINT[kind], MOTORS[m]; self.assertEqual((J['motor'], J['ratio'], J['i_max']), (m, Q.N, Q.IMAX[j])); self.assertEqual((M['pp'], M['r'], M['lq']), (Q.PP[j], Q.R[j], Q.L[j])); self.assertAlmostEqual(M['kt'], Q.KT[j], places=4); self.assertAlmostEqual(z[4][j], M['j'] + 1e-5, delta=2e-6); self.assertEqual((z[6][j], z[8][j], z[13][j]), (Q.IMAX[j], spec.KP[kind], Q.R[j]))
    def test_a_limit_in_electrical_speed_is_tighter_on_more_poles(self):
        """By hand: the same 1 rad/s of joint speed is 56 electrical rad/s on the first arm (7 x 8) and 294 on the package's elbow (21 x 14), 5.25 times more. So 150 stood for 2.7 rad/s at the joint and stands for 0.5."""
        self.assertAlmostEqual(21 * 14 / 56, 5.25); w = Q.load('winding')['ways']; self.assertGreater(w['learned, guard']['per_500_arm_h'], 50 * max(.05, w['learned, volts']['per_500_arm_h']))
    def test_first_hour_gate_misses_what_learning_leaves(self):
        """Failure kept: the page once said 0 where the file said 1. Both numbers of the row are now built from the file (page.py)."""
        from independent.commercial.studies.falsestop import page
        w = Q.load('winding')['ways']; f = page.facts()['GATE']; [self.assertIn(f"{w[k + ', volts']['if_the_first_hour_stayed_below']['0.7'][x]:,}", f) for k in ('own', 'learned', 'maker') for x in ('machines_passed', 'of_those_stopped_later')]


if __name__ == '__main__': unittest.main()
