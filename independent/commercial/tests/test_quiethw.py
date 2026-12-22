"""Quiet-current study: simulator against hand sums, unchanged behaviour with the new options off, planted mistakes, and report tables.
From the repository root: independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_quiethw"""
import json, unittest
import numpy as np
from independent.commercial.studies.quiethw import build, core as Q, hand as H, options, report, robust

T = Q.T


def setUpModule():
    if not all((build.OUT / f).exists() for f in ('sim.so', 'task_moteus.so')): build.OUT.mkdir(parents=True, exist_ok=True); build.main()


def swing(act, kp=0, igain=0, sensor=None):
    """RMS force difference between a noisy and a clean run, 1 N hold, no friction or cogging, eight seeds."""
    v = []
    for i in range(8):
        x = T.unit('force', 'x_bare', 'development', i, level=0.); x['seed'] = 100 + i; lw = dict(dgain=1., fv=1000., loop_hz=30000, kp=kp, igain=igain, **({'sensor': sensor} if sensor else {}))
        p = Q.law('force', 'x_bare', lw, x); a, b = Q.quick(x, p, **act), Q.quick(x, p); t = a['t'] - T.T0; s = (t > 1.3) & (t < 1.6); v.append(np.mean((a['F'] - b['F'])[s]**2))
    return float(np.sqrt(np.mean(v))), p


class Hand(unittest.TestCase):
    def test_white(self): self.assertAlmostEqual(swing(dict(white=.02))[0] / H.force_noise(.02, 30000), 1, delta=.15)
    def test_slow(self): self.assertAlmostEqual(swing(dict(slow=.0025))[0] / H.slow_noise(.0025), 1, delta=.15)
    def test_steady(self): self.assertAlmostEqual(swing(dict(bias=.001))[0] / (.001 * H.newton_per_amp(.02, 10)), 1, delta=.02)

    def test_fast_sensor_loop(self):
        s, p = swing(dict(white=.04), 6, 1., 'button_4k'); h = H.force_noise(.04, 30000, kp=6, ki=p['ki'], lag=.0005)
        self.assertAlmostEqual(s / h, 1, delta=.2); self.assertGreater(H.force_noise(.04, 30000) / s, 3)     # the loop removes more than two thirds of it

    def test_separate_sensor_removes_steady_error(self): self.assertLess(swing(dict(bias=.01, ext_hz=60.))[0], .03 * .01 * H.newton_per_amp(.02, 10))

    def test_board_numbers(self):
        self.assertAlmostEqual(H.usable(20), .82, 6); self.assertAlmostEqual(H.usable(40), .70, 6); self.assertAlmostEqual(H.short_volts(.02), 1.92, 6); self.assertAlmostEqual(H.short_volts(.02, delay=2e-6), .96, 6); self.assertAlmostEqual(H.span(.02, 40), 1.75, 6)
        self.assertAlmostEqual(H.code(.002, 20) * 1e3, 20.14, 1); self.assertAlmostEqual(H.code(.01, 20) * 1e3, 4.03, 1); self.assertAlmostEqual(H.span(.01, 20), 7.0, 2)
        self.assertAlmostEqual(H.drift(.002) * 1e3, 5, 6); self.assertAlmostEqual(H.trip(.01), 25, 6); self.assertAlmostEqual(H.heat(.01, 5), .1875, 6)


    def test_revision_e_averages_75_readings_of_each_lead(self):
        """Review: the study used 25. The adapter takes N = 75 groups of all three leads per update."""
        src = (build.TOP / 'adapters/reve/reve_adapter.c').read_text(); self.assertIn('enum { N = 75', src); self.assertIn('samples(const int32_t (*code)[3], int n)', src); self.assertEqual(options.LEAD, 75)
        a, codes = robust.CASES['Revision E sensing'][1:]; self.assertAlmostEqual(1e3 * a * codes, 2.1 * 4.8828 / 75**.5, 3); self.assertAlmostEqual(1e3 * Q.CODE[20] / 20 * 2.1, 2.11, 2)


class Drive(unittest.TestCase):
    def one(self, **kw):
        x = T.unit('force', 'cable', 'development', 0); p = Q.law('force', 'cable', dict(sensor='ads1220_1k', dgain=.5, fv=200., igain=.12), x); x['T'] = .7; return x, p, Q.drive('moteus', x, p, .6, **kw)

    def test_new_options_off_change_nothing(self):
        x, p, r = self.one(); lib, _, kw, _, _ = Q.D.setup('moteus, own task loop', 'force'); kw['more'] = Q.bm.merge(kw['more'], dict(options=dict(csa_gain=20), sense=dict(noise_codes=.6)))
        q = {k: v for k, v in p.items() if k != 'kp'}; s = T.bench(lib, x, {**q, 'native': 1}, **kw); np.testing.assert_array_equal(r['F'], s['F'])

    def test_resistor_change_needs_the_setting(self):
        """Planted mistake: 10 mOhm fitted, firmware still told 2 mOhm. It sees five times the current, so it makes a fifth. (Slow 200 Hz loop: at full speed the fivefold loop gain shakes instead.)"""
        x, p, _ = self.one(); p = {**p, 'sens': 0, 'prof': 1}; load = lambda **k: float(np.mean((lambda r: r['i'][(r['t'] > .45) & (r['t'] < .6)])(Q.drive('moteus', x, p, .6, **Q.bm.merge(dict(more=dict(config=dict(current_bw_hz=200))), k)))))
        told, untold = load(shunt=.01), load(more=dict(options=dict(w_shunt_untold=.01))); self.assertAlmostEqual(told, 4.5 / H.newton_per_amp(.02, 10), delta=.06); self.assertAlmostEqual(told / untold, 5, delta=.4)


class Objects(unittest.TestCase):
    def test_hard_object_needs_finer_current(self):
        """Known answer from robust.json: on an 8 N/mm object the c1 as sold shakes and 20 mOhm does not. Eight units, stored gains."""
        def swing(name, a):
            g = next(r['gains'] for r in json.loads(robust.FILE.read_text())['rows'] if r['option'] == name and r['code'] == 'fast simulator'); lw = {**options.LAW, 'loop_hz': 30000, **g}; v = []
            for i in range(8): x = T.unit('force', 'cable', 'selection', i, hard=8000.); v.append(T.trial('force', x, Q.law('force', 'cable', lw, x), lambda x, p, free: Q.quick(x, p, **robust.noisy(a)))['wobble'])
            return np.median(v)
        self.assertGreater(swing('stock', Q.CODE[20]) / swing('shunt20 gain40', Q.CODE[20] / 20), 1.8)


class Report(unittest.TestCase):
    def test_tables_match(self): t = report.DOC.read_text(); self.assertEqual(t, report.fill(t))

    def test_every_cell_ran_all_units(self):
        r = json.loads(options.FILE.read_text())['rows']; self.assertTrue(all(z['n'] == 12 and len(z['per']) == 12 and sum(z['per']) == z['ok'] for z in r)); self.assertEqual({z['option'] for z in r}, set(options.OPT))

    def test_stored_unit_repeats(self):
        z = next(r for r in json.loads(options.FILE.read_text())['rows'] if (r['option'], r['task'], r['joint'], r['codes']) == ('shunt10', 'force', 'cable', 2.1)); x = T.unit('force', 'cable', 'confirmation', 60)
        s = Q.score('force', x, Q.law('force', 'cable', {**options.OPT['shunt10']['b'], **Q.PLACE['local'], 'loop_hz': 30000, **z['gains']}, x), lambda x, p: Q.drive('moteus', x, p, 2.1, shunt=.01)); self.assertEqual(int(s['ok']), z['per'][0])


if __name__ == '__main__': unittest.main()
