"""Check the actual recharge recurrence and its speed implications."""
import unittest
from dataclasses import replace
import math
from revc import refresh as r
from revc.held import Mismatch


class Restore(unittest.TestCase):
    def test_linear_limit(self):
        for resistance in (.4,2.,12.):
            for nf in (50.,470.,2200.,10.e6):
                path=r.Path(((0.,.35,resistance),),.25)
                q,t,bias=160.,1120.,.00085
                initial,end=path.cycle(bias,q,nf,t)
                swing=q/nf
                expect=.35+bias*resistance+swing/(-math.expm1(-t/(nf*resistance)))
                self.assertAlmostEqual(initial,expect,places=9)
                self.assertAlmostEqual(initial-end,swing,places=11)

    def test_inversion(self):
        for part in (r.BAT,r.PMEG):
            for knee in (0.,.5,1.):
                for upper in (False,True):
                    z=r.curve(part,upper,.4,knee)
                    previous=0.
                    for i in (.00001,.0001,.005,.01,.05,.1,.25,.4,.5,.7,1.):
                        self.assertAlmostEqual(z.iv(z.vi(i)),i)
                        self.assertGreater(z.vi(i),previous)
                        previous=z.vi(i)
                    self.assertEqual(z.iv(-.1),0.)
        self.assertAlmostEqual(r.curve(r.BAT,False,.4,0).vi(.05),.435)
        self.assertAlmostEqual(r.curve(r.PMEG,True,.4,1).vi(.5),.91)

    def test_recharge_against_time_integration(self):
        # A fixed-step midpoint solution does not seek the knee times.
        for test in r.challengers():
            point=test.result()
            path=test.path
            x=point['source_V']-point['low_V']
            dt=point['recharge_ns']/8000
            def fall(xx):return dt/test.nf*(path.iv(xx)-test.use.bias_mA*.001)
            for _ in range(8000):x-=fall(x-.5*fall(x))
            self.assertAlmostEqual(point['source_V']-x,point['high_V'],places=7)

    def test_changes_and_bounds(self):
        high=r.uses()[3]
        task=r.Pulse(high)
        a=task.result()
        self.assertTrue(a['past_curve'] and a['below'])
        self.assertFalse(a['shortage'])
        # Reversing winding current changes headroom by twice I*R.
        self.assertAlmostEqual(replace(task,current=60.).result()['low_V']-a['low_V'],.24)
        b=replace(task,hz=1.e5,nf=2200.).result()
        self.assertTrue(b['below'] and b['shortage'] and not b['past_curve'])
        c=replace(task,hz=6.e4,nf=1000.,part=r.PMEG,knee=1.)
        self.assertGreater(c.result()['low_V'],3.8)
        self.assertLess(c.result()['low_V'],3.82)
        self.assertLess(replace(c,hz=4.e4).result()['low_V'],3.8)
        self.assertGreater(replace(c,use=r.uses()[4]).result()['low_V'],4.)
        for p in (c,task):
            d=r.duty_bound(p)
            self.assertGreaterEqual(replace(p,duty=d).result()['headroom_V'],0.)
            self.assertLess(replace(p,duty=d+1.e-7).result()['headroom_V'],0.)
        self.assertRaises(Mismatch,replace(task,hz=1.e6,duty=.99).result)
        self.assertRaises(Mismatch,replace(task,nf=0).result)
        self.assertRaises(Mismatch,r.curve,'other',False,.4,0.)

    def test_charge_conservation(self):
        for p in r.challengers():
            a=p.result()
            T,t,high,q,source=p.conditions()
            self.assertAlmostEqual(a['high_V']-a['low_V'],q/p.nf)
            self.assertAlmostEqual(t*a['mean_mA']*.001,q+t*p.use.bias_mA*.001)
            self.assertLess(a['low_V'],a['infinite_C_V'])
            self.assertGreater(a['high_V'],a['infinite_C_V'])
            self.assertLess(t+high,T)
            self.assertAlmostEqual(a['source_V'],source)

    def test_trickle_can_stall(self):
        trial=lambda u,p,n:r.startup(r.BAT,u,1.,p,n,.85)
        high=r.uses()[3]
        self.assertLess(trial(high,0.,470.)['limit_V'],3.8)
        self.assertEqual(trial(high,0.,470.)['time_to_3p8_ms'],'')
        a=trial(r.uses()[4],0.,1000.)
        self.assertEqual(a['reaches_floor'],1)
        b=trial(r.uses()[4],0.,470.)
        self.assertAlmostEqual(b['time_to_3p8_ms'],.47*a['time_to_3p8_ms'],places=6)
        self.assertEqual(trial(r.uses()[4],.5,470.)['reaches_floor'],0)
