import itertools
import math
import unittest
from dataclasses import replace
import numpy as np
from revc import voltage_veto as v
from revc.held import Mismatch


class VoltageCheck(unittest.TestCase):
    def setUp(self):
        self.s=v.Scenario(pf=1500.,duration_ns=100.,downstream_us=5.)
        self.m=v.cut.Storage()

    def test_exact_divider_corners(self):
        for name,d in v.DEVICES.items():
            s=replace(self.s,family=name,upper_k=v.DIVIDERS[name,9][2])
            early,late,od,short,long=s.limits()
            actual=[]
            times=[]
            for high,low,c,err,leak in itertools.product([-1,1],repeat=5):
                a=s.upper_k*(1+high*s.leg)
                b=s.bottom_k*(1+low*s.leg)
                r=a*b/(a+b)
                threshold=d.ref+d.error_mV*err*.001
                # Solve (bus-threshold)/a = threshold/b + input leakage.
                actual.append(a*(threshold/b+d.bias_nA*1e-6*leak)+threshold)
                times.append(.001*s.pf*(1+s.tolerance*c)*r)
            self.assertLessEqual(early,min(actual)+1.e-9)
            self.assertAlmostEqual(late,max(actual))
            self.assertGreater(od,late)
            self.assertAlmostEqual(min(times),short)
            self.assertAlmostEqual(max(times),long)

    def test_chosen_direction(self):
        self.assertEqual(v.DEVICES['TPS3701'].delay_us,28.1)
        self.assertEqual(v.DEVICES['TLV4051R1'].od_mV,100.)
        self.assertAlmostEqual(v.DEVICES['separate'].od_mV,20.)

    def test_impulses(self):
        # Exact holds under arbitrary switching. Move three pulse fragments
        # around on a 24-slot periodic ring and compare to a single block.
        tau=.8
        decay=math.exp(-.1/tau)
        limit=v.interference(8.,.3,2.4,tau)
        maxima=[]
        for pos in itertools.combinations(range(24),3):
            duty=np.zeros(24)
            duty[list(pos)]=8.
            state=0.
            for i in range(15*24):
                state=state*decay+duty[i%24]*(1.-decay)
                if i>=14*24:maxima.append(state)
        self.assertAlmostEqual(max(maxima),limit,places=10)
        self.assertEqual(v.interference(8.,0.,1.,tau),0.)
        self.assertEqual(v.interference(8.,1.,1.,tau),8.)
        with self.assertRaises(Mismatch):v.interference(8.,2.,1.,tau)

    def test_filter_bound_on_ramp(self):
        tau=self.s.limits()[4]
        slew=.125
        t=np.linspace(0.,50.,2001)
        vc=38.+slew*t
        y=38.+slew*(t-tau*(1.-np.exp(-t/tau)))
        self.assertLessEqual(max(vc-y),slew*tau)
        self.assertGreater(max(vc-y),.999*slew*tau)

    def test_ripple_bound(self):
        # A triangle saturates the peak-mean separation on a periodic slope.
        slew=72/576.
        period=1000./60.
        t=np.arange(1024)*period/1024.
        u=slew*np.minimum(t,period-t)
        self.assertAlmostEqual(u.max()-u.mean(),slew*period/4.)

    def test_recommendation(self):
        d=v.analyze(self.s,self.m,6)
        self.assertEqual(d['status'],'model window')
        self.assertAlmostEqual(d['early_room_V'],.4416,places=4)
        self.assertAlmostEqual(d['late_room_V'],.43791,places=4)
        self.assertLess(d['static_late_V'],d['capacitor_ceiling_V'])
        self.assertEqual(v.analyze(replace(self.s,duration_ns=300.),self.m,6)['status'],'both miss')
        self.assertEqual(v.analyze(self.s,replace(self.m,speed=2.),6)['status'],'late')
        self.assertEqual(v.analyze(self.s,replace(self.m,speed=4.),6)['status'],'no passive bound')

    def test_added_storage(self):
        for family,pf,upper,qty in [('separate',1500,30.9,112),('TLV4051R1',2200,66.5,176),
                                   ('TPS3701',4700,200.,144)]:
            best=v.options(9,12,family,pf,upper,'challenge')
            self.assertEqual(best['total_24'],qty)
            self.assertGreater(best['minimum_V'],0.)

    def test_balance(self):
        m=list(v.choose(v.explore(100.,5.),'challenge'))
        one,=[r for r in m if r['cells']==9 and r['gear']==12 and r['detector']=='separate']
        self.assertEqual((one['pF'],one['upper_k'],one['inside']),(1500,30.9,5))
        self.assertTrue(all(not r['inside'] for r in m if r['detector']!='separate'))
        with self.assertRaises(Mismatch):list(v.common(list(v.explore())[:-1]))
