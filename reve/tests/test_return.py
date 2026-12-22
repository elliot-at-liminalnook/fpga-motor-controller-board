"""Keep the moving reference, independent charge balance and commercial variant distinct."""
from .test_hot import rows,match,unittest
from .test_feed import number,chosen
from ..lab import damped_cost as shop,package_damping as p


class ReturnPath(unittest.TestCase):
    def test_minimum_is_not_the_source(self):
        match('shared_gate')
        raw=rows('shared_gate-edges')
        self.assertEqual(len(raw),170)
        self.assertEqual(number(rows('shared_gate-compared'),disagree=''),20)
        self.assertEqual(number(raw,tick=50.,action='plain',issues='output'),5)
        self.assertEqual(number(raw,tick=50.,action='pad',issues='output'),5)
        self.assertEqual(number(raw,tick=50.,action='power',inside=1),30)
        for r in raw:
            self.assertAlmostEqual(float(r['driver_V']),float(r['pin_min_V']),places=5)
            self.assertLess(abs(float(r['gate_diff_V'])),.001)
            self.assertLess(abs(float(r['check_V'])),.0024)
        a=chosen(raw,tick=50.,action='plain',amps=-72.,outer=.8,share=.23)[0]
        self.assertLess(float(a['shift_V']),-1.78)
        self.assertGreater(float(a['driver_V']),-.47)
        self.assertLess(float(a['driver_V']),-.46)
        self.assertGreater(float(a['gate_V']),-4.)

    def test_pulse_is_not_a_rating(self):
        match('package_damping')
        self.assertEqual(len(set(p.trials())),240)
        self.assertEqual(number(rows('package_damping-pairs'),issue=''),30)
        x=rows('package_damping-results')
        self.assertEqual(len(x),240)
        self.assertEqual(number(x,label='match',inside=1),30)
        tests=[v for v in x if v['label']!='match'and float(v['step'])==50.]
        self.assertEqual(number(tests,numerical_screen=1),152)
        self.assertEqual(number(tests,label='motor',issues='output'),19)
        self.assertEqual(number(tests,label='brake',issues='output'),9)
        self.assertGreater(max(float(a['instant_W'])for a in tests),520.)
        self.assertLess(max(float(a['res_W'])for a in tests),.182)
        for v in tests:
            self.assertAlmostEqual(float(v['instant_W']),float(v['R_ohm'])*float(v['res_A'])**2)
            self.assertLess(float(v['energy_residual_nJ']),.052)
            self.assertLess(float(v['charge_residual_nC']),.0023)

    def test_damped_bill(self):
        match('damped_cost')
        self.assertEqual(shop.offer().stock,811)
        x=rows('damped_cost-costs')
        self.assertEqual(number(x,gate='hold'),90)
        y=chosen(x,axes=24,scenario='basis')[0]
        self.assertAlmostEqual(float(y['assembled_drive']),271.46,places=2)
        a=chosen(rows('price_drivers-costs'),design='small',axes=24,scenario='basis')[0]
        self.assertAlmostEqual(float(y['assembled_drive'])-float(a['assembled_drive']),2.84,places=2)
