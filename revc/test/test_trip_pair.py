import math
from dataclasses import replace
from itertools import product
import unittest
from revc import trip_pair as t
from revc.held import Mismatch


class TripPair(unittest.TestCase):
    def test_fixed_output_center(self):
        # 10k and 2k give 4166.67 mV and 833.33 mV. A 5 nA input
        # sees 1.667k Thevenin resistance at either threshold.
        p,q,u,w = t.thresholds(10.,2.,0.,0.)
        self.assertAlmostEqual(p,5000./3.-.005*5./3.)
        self.assertAlmostEqual(q,5000./3.+.005*5./3.)
        self.assertAlmostEqual(u,p)
        self.assertAlmostEqual(w,q)
        low,high,other,opposite = t.thresholds(10.,2.,.002,0.)
        self.assertAlmostEqual(p-low,8.+1./3.)
        self.assertAlmostEqual(high-q,8.+1./3.)
        self.assertAlmostEqual(u-other,5./3.)
        self.assertAlmostEqual(opposite-w,5./3.)
        # Scaling only the 1.667 V excursion would allocate just 3.33 mV.
        self.assertGreater(high-q,2.*.002*q)

    def test_divider_corners(self):
        a,b = 11.5,2.37
        p,q,u,w = t.thresholds(a,b,.002,.003)
        for ra,rb,vr,bias in product((.997,1.003),(.997,1.003),(4990.,5010.),(-.005,.005)):
            high,low = a*ra,b*rb
            # Inject comparator input current at the divider and solve KCL.
            h = (vr/low+bias)/(1./low+1./high)-2500.
            l = 2500.-(vr/high+bias)/(1./low+1./high)
            self.assertTrue(p<=h<=q)
            self.assertTrue(u<=l<=w)

    def test_lag(self):
        c = t.Case()
        self.assertAlmostEqual(c.pulse,25.*(1.-math.exp(-100./85.)))
        self.assertAlmostEqual(c.delay,.790)
        self.assertAlmostEqual(c.rate,((55.+.088*144)*2./3.+.07*72.)/8.8)
        self.assertAlmostEqual(replace(c,filt=0.).pulse,25.)
        self.assertEqual(replace(c,width=0.).pulse,0.)

    def test_actual_sensor_delay_needed(self):
        for n,g in t.f.b.SCOPE:
            for base,k in [(50,60),(63,60),(62,100)]:
                c = t.Case(n,g,base,k)
                r = t.score(c)
                self.assertEqual(r['trial_count'],443)
                lag = r['sensor_room_ns']
                self.assertGreater(lag,1.)
                self.assertTrue(t.score(replace(c,sensor=lag-.1))['inside'])
                self.assertFalse(t.score(replace(c,sensor=lag+.1))['inside'])

    def test_exposure_closes(self):
        c = t.Case(sensor=150)
        self.assertEqual(t.score(c)['inside'],4)
        self.assertFalse(t.score(replace(c,ref=.05))['inside'])
        self.assertFalse(t.score(replace(c,width=200.))['inside'])
        self.assertFalse(t.score(replace(c,sensor=500))['inside'])
        self.assertTrue(t.score(replace(c,sensor=500,L=16.))['inside'])
        self.assertGreater(t.score(replace(c,normal=50,sensor=500))['inside'],200)

    def test_joint_failure(self):
        cases = [t.Case(sensor=150),t.Case(),t.Case(normal=50)]
        rows = list(t.joined([dict(study='comparison',**t.score(c)) for c in cases]))
        self.assertEqual([r['combined'] for r in rows],
            ['candidate','voltage conflict','no current interval','no current interval','candidate','candidate'])
        self.assertEqual(rows[0]['threshold_A'],rows[1]['threshold_A'])
        self.assertEqual(rows[0]['upper_k'],rows[-1]['upper_k'])

    def test_fail_closed(self):
        with self.assertRaises(Mismatch):t.Case(normal=72.)
        with self.assertRaises(Mismatch):t.Case(width=25000.)
        with self.assertRaises(Mismatch):t.Case(L=0.)
        with self.assertRaises(Mismatch):t.thresholds(2.,10.,.002,.003)
