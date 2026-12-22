"""Force can estimate vertical speed only if the rest of the load path is known."""
import unittest
import numpy as np
from .test_balance import json,EVIDENCE,manifest,rows
from ..lab import descent as d


class Falling(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.f,_=d.native()

    def input(self):
        a=np.ones((96,6))
        a[:,0]=2.
        a[:56,4]=0.
        a[56:,0]=1.
        return a

    def test_exact_impulse(self):
        for factor in (.6,1.,1.7):
            a=self.input()
            a[:,0]*=factor
            result=d.evaluate(self.f,a)
            self.assertFalse(result.available[:56].any())
            self.assertTrue(result.available[56:].all())
            span=np.arange(1,41)
            np.testing.assert_allclose(result.speed[56:],-d.G*.5*span,atol=.0003)
            np.testing.assert_allclose(result.displacement[56:],-d.G*.25*span**2,atol=.006)
            np.testing.assert_allclose(result.extrapolation[56:],-d.G*.25*(span+1)**2,atol=.006)
            self.assertTrue((result.alarm<=result.fast).all())
        # The same thrust on a floor produces no downward motion at all.
        self.assertEqual(result.alarm[78],1)

    def test_last_point_uses_two_ends(self):
        a=self.input()
        a[:,5]=0.
        z=d.evaluate(self.f,a)
        self.assertAlmostEqual(z.speed[56],-.25*d.G,places=5)
        self.assertAlmostEqual(z.speed[57],-.75*d.G,places=5)
        self.assertAlmostEqual(z.ahead[57],-1.25*d.G,places=5)

    def test_refuse_incomplete_record(self):
        for i,j,v in [(58,0,np.nan),(38,0,2.1),(56,1,2),(60,2,0),(63,3,0),(20,4,1),
                      (79,4,0),(60,5,0),(81,0,-10.),(48,0,float('inf'))]:
            a=self.input()
            a[i,j]=v
            z=d.evaluate(self.f,a)
            self.assertFalse(z.available[max(i,56):].any())
            self.assertTrue((z.reject[max(i,56):]>0).all())
        a=np.vstack([self.input(),self.input()[-1]])
        self.assertEqual(d.evaluate(self.f,a)[-1].reject,4)

    def test_panel(self):
        record=json.loads((EVIDENCE/'descent.json').read_text())
        for key in ('inputs','outputs'):self.assertEqual(manifest(record[key]),record[key])
        pairs=rows('descent-roster')
        ordinary=[a for a in pairs if a['set']=='ordinary']
        self.assertEqual(len(ordinary),144)
        self.assertEqual(sum(int(a['trigger']) for a in ordinary),52)
        self.assertEqual(sum(int(a['moved']) for a in ordinary),55)
        stored=rows('descent-events')
        self.assertEqual(len(stored),6*sum(int(a['trigger']) for a in pairs))
        for a in stored:
            if a['stress']!='external':self.assertLess(float(a['unbalanced']),1.e-7)
            if not int(a['usable']):continue
            self.assertEqual(int(a['fast']),float(a['measured_mms'])< -15.)
            self.assertEqual(int(a['guarded']),float(a['upper'])< -15.)
            self.assertLessEqual(float(a['lower']),float(a['measured_mms']))
            self.assertGreaterEqual(float(a['upper']),float(a['measured_mms']))
        for delay in ('8','14','22'):
            batch=[a for a in stored if a['set']=='ordinary' and int(a['usable']) and
                    a['channel']=='interval' and a['ms']==delay]
            self.assertEqual(len(batch),51)
            self.assertEqual(sum(int(a['floor']) for a in batch),12)
            self.assertEqual(sum(int(a['inside']) for a in batch),39)
            self.assertEqual(sum(int(a['guarded'])>int(a['true_fast']) for a in batch),12)
            self.assertTrue(all(int(a['inside'])!=int(a['floor']) for a in batch))
