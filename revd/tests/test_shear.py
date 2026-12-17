import unittest
from dataclasses import replace
import numpy as np
from revd import study,shear,polymer as p


class Rheology(unittest.TestCase):
    def test_causal(self):
        self.assertTrue(np.all(shear.RELAX>0.))
        for layer in shear.LAYERS.values():
            k=layer.stiffness()
            self.assertGreater(k[0],0.)
            self.assertTrue(np.all(k>=0))
            z=layer.dynamic(np.array([0.,1.,25.,1.e12]))
            self.assertAlmostEqual(z[0].real,k[0])
            self.assertAlmostEqual(z[-1].real,k.sum())
            self.assertTrue(np.all(z.imag>=0.))
            self.assertTrue(np.all(np.diff(z.real)>0.))

    def test_combine(self):
        layer=shear.LAYERS['medium']
        s=layer.dynamic(30.)
        self.assertAlmostEqual(1/layer.dynamic(30.,1000.),.001+1/s)
        self.assertLess(layer.dynamic(30.,1000.).imag,.05*s.imag)
        with self.assertRaises(ValueError):
            replace(layer,thick_mm=0.).dynamic(30.)

    def test_data_range(self):
        a=shear.overview()
        self.assertLess(max(a['fits']['silicone']['error']),.03)
        self.assertGreater(max(a['fits']['firm']['error']),.1)
        self.assertGreater(a['required_eta'][1],.6)
        self.assertLess(a['silicone_drag'][1],3.)

    def test_recovery_intervention(self):
        q=study.data('recovery')
        self.assertEqual(len(q),6*96*13)
        self.assertFalse(any('exception' in x for x in q))
        self.assertLess(max(x['balance_J'] for x in q),1.e-8)
        a={x['pair']:x for x in q if x['arm']=='staged' and x['policy']=='old'}
        b={x['pair']:x for x in q if x['arm']=='staged' and x['policy']=='damped'}
        self.assertEqual(sum(x['detected_win'] for x in a.values()),13)
        self.assertEqual(sum(x['detected_win'] for x in b.values()),41)
        self.assertEqual(sum(x['moved'] for x in a.values()),94)
        self.assertEqual([x['drop'] for x in a.values()],[x['drop'] for x in b.values()])

    def test_dynamic_integrity(self):
        ps=p.inputs(0)
        x=p.run(ps,0,'silicone',1.,1)
        y=p.run(ps,0,'silicone',1.,4)
        self.assertGreater(x['artificial_mJ'],0.)
        self.assertGreater(x['heat_mJ'],0.)
        self.assertLess(x['balance_J'],1e-8)
        self.assertLess(y['artificial_mJ'],x['artificial_mJ'])
        with self.assertRaises(ValueError):
            p.F.grip(ps,0,p.SEED,layer=shear.LAYERS['soft'])
