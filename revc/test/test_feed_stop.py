from dataclasses import replace
import math
import unittest

from revc import feed_stop as f
from revc.held import Mismatch


class FeedStop(unittest.TestCase):
    def test_exact_line_oscillation(self):
        # C=200 uF and L=2 uH give 0.1 ohm. Starting 3 V below
        # a 42 V source and 40 A gives 5 V amplitude and 50 A peak.
        u,i = f.tail(39.,39.,0.,200.e-6,200.e-6,0.,0.,0.,40.,2.e-6,42.)
        self.assertAlmostEqual(u,47.,places=10)
        self.assertAlmostEqual(i,50.,places=10)
        y,j = f.tail(45.,45.,0.,200.e-6,200.e-6,0.,0.,0.,40.,2.e-6,42.)
        self.assertAlmostEqual(y,47.,places=10)
        self.assertAlmostEqual(j,40.,places=10)

    def test_no_source(self):
        # 30 V with 2 mJ wire and 5 mJ machine into 100 uF.
        u,i = f.tail(30.,30.,0.,.0001,.0001,.005,35.,.01,20.,10.e-6,0.)
        self.assertAlmostEqual(u,math.sqrt(900.+140.)+.55)
        self.assertEqual(i,20.)

    def test_charge_during_concurrent_delivery(self):
        # Independent energy integration with diode blocking. Ideal motor
        # branch L=100 uH, 40 A, 14 V. Include initial line voltages both sides.
        bound,held = f.tail(38.,45.,14.,576.e-6,1100.e-6,.08,40.,0.,24.,2.e-6,41.)
        for x in (38.,39.,41.,45.):
            for c in (576.e-6,850.e-6,1100.e-6):
                v,a,z = x,40.,24.
                peak = z
                dt = 4.e-8
                for _ in range(6500):
                    a = max(0.,a+dt*(14.-v)/100.e-6)
                    z = max(0.,z+dt*(41.-v)/2.e-6)
                    peak = max(peak,z)
                    v += dt*(a+z)/c
                    if not (a or z):break
                self.assertEqual(a+z,0.)
                self.assertLessEqual(v,bound+.004)
                self.assertLessEqual(peak,held+.04)

    def test_original_voltage_model(self):
        for n,g in f.b.SCOPE:
            s = f.b.Robot(cells=n,gear=g)
            for k in f.JOBS:
                u = 30.9 if n==9 else 34.8
                x = f.Exposure('alone')
                prev = f.v.Scenario('separate',u,pf=1500.,duration_ns=100.,downstream_us=5.)
                model = f.v.cut.Storage(k,s.reduction(k),n)
                a = f.v.analyze(prev,model,s.store(k)['installed']-s.missing,g)
                y = f.screen(s,k,x,u,1500.)
                self.assertAlmostEqual(y['after_V'],a['original_V'],delta=1.e-6)
                self.assertAlmostEqual(y['first_room_V'],a['early_room_V']+
                    a['estimated_mean_V']-y['mean_V'],delta=1.e-6)

    def test_separate_stresses(self):
        s = f.b.Robot()
        x = f.Exposure('fed')
        a = f.screen(s,'H',x,30.9,3300)
        b = f.screen(s,'H',replace(x,mode='divert'),30.9,3300)
        self.assertEqual(a['first_room_V'],b['first_room_V'])
        self.assertGreater(a['after_V'],b['after_V'])
        self.assertGreater(a['interruption_100ns_V'],480.)
        self.assertGreater(a['wire_mJ'],.59)
        self.assertLess(a['wire_mJ'],.60)
        self.assertEqual(a['active'],7)
        self.assertEqual(a['status'],'window')

    def test_longer_wire_event(self):
        for cells in (9,10):
            s = f.b.Robot(cells=cells)
            self.assertEqual(f.best(s,f.Exposure('fed'))[0]['inside'],7)
            self.assertEqual(f.best(s,f.Exposure('fed',stress=2.))[0]['inside'],0)
            self.assertEqual(f.combined(s,0)['inside'],0)
            self.assertGreater(f.combined(s,1)['inside'],0)

    def test_rotation(self):
        r = f.screen(f.b.Robot(),'H',f.Exposure('fed',heavy_speed=4.),30.9,3300)
        self.assertEqual(r['status'],'unsupported speed')
        self.assertEqual(r['after_V'],'')
        self.assertEqual(r['minimum_V'],'')
        with self.assertRaises(Mismatch):
            f.conditions(f.b.Robot('buy'))
        with self.assertRaises(Mismatch):
            f.tail(42.,43.,5.,.001,.001,.1,40.,.01,-1.,1.e-6,40.)
