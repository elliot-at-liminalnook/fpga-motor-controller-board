import math
import unittest
from revc.held import Mismatch
from revc.stage import CHOICES,Conditions,budget,losses,thermal_graph,thermal_prediction


class StageTests(unittest.TestCase):
    def test_no_load_capacitance(self):
        # With no current both edges dissipate C V^2 for a matched half bridge.
        for s in CHOICES.values():
            r=losses(s,50,40000,0.)
            self.assertAlmostEqual(r['cap_W'],6*50*s.sw['Qoss_nC']*1.e-9*s.parallel*40000)
            self.assertAlmostEqual(r['bridge_W'],r['gate_W']+r['cap_W'])

    def test_known_device_site(self):
        r=losses(CHOICES['gan36'],50,40000,30,angle=0.)
        # 30, -15, -15 A. Hard charge of one 90 nC switch each period per leg.
        self.assertAlmostEqual(r['cap_W'],.54)
        self.assertAlmostEqual(r['overlap_W'],.60)
        self.assertAlmostEqual(r['on_W'],1350*.00075*1.64*(1-2*55.555556e-9*40000))
        self.assertAlmostEqual(r['bank_mA'],4.08)
        self.assertAlmostEqual(r['unit100_USD'],36.1806)

    def test_gate_drive_screen(self):
        for name in ('large','twin'):
            self.assertEqual(losses(CHOICES[name],48.,100000,30.)['charge_review'],'exceeds')
        self.assertEqual(losses(CHOICES['large'],48.,40000,30.)['charge_review'],'inside_at_10V')
        self.assertAlmostEqual(losses(CHOICES['large'],48.,100000,30.)['bank_mA'],45.9)
        self.assertAlmostEqual(budget(CHOICES['gan36'],20000,.95)['nC'],503.375)
        for d in (0.,1.,1.02):
            with self.assertRaises(Mismatch):
                budget(CHOICES['gan23'],20000,d)
        with self.assertRaises(Mismatch):
            budget(CHOICES['large'],20000,.5)

    def test_zero_phase_and_stationary(self):
        s=CHOICES['large']
        x=losses(s,48.,40000,30.,angle=math.pi/2)
        r=losses(s,48.,40000,30.)
        self.assertAlmostEqual(x['on_W'],r['on_W'])
        self.assertAlmostEqual(x['recovery_W'],r['recovery_W']*2/3)
        self.assertGreater(x['max_phase_W'],r['max_phase_W'])
        with self.assertRaises(Mismatch):
            losses(s,48.,40000,30.,Conditions(dead_scale=100.))

    def test_published_temperature_check(self):
        prediction=list(thermal_prediction())
        self.assertEqual([p['heatsink'] for p in prediction if p['result']=='disagreement'],['no']*3)
        self.assertEqual(sum(p['result']=='fit' for p in prediction),10)
        self.assertTrue(all(r['interpolated_K']=='outside' for r in thermal_graph() if r['Arms']>40))
        self.assertEqual(len(thermal_graph()),16)
