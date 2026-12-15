from dataclasses import replace
import math
import unittest
from revc import referee as r,sentry
from revc.held import Mismatch


class RefereeCases(unittest.TestCase):
    @staticmethod
    def sample(grant=30.,q=30.,d=0.,count=0,sign=1.):
        a=7*math.tau*count/4096
        u=d*math.cos(a)-q*math.sin(a)
        v=d*math.cos(a-math.tau/3)-q*math.sin(a-math.tau/3)
        return dict(x=u,y=v,u=sign*u,v=sign*v,count=count,q=q,d=d,valid=1,grant=grant,
                    amplitude=math.hypot(q,d))

    def test_reverse_equal_strength(self):
        for k in (0,1,512,585,1024,2075,3017,4095):
            expected=self.sample(q=-30.,count=k)
            self.assertEqual(r.reference(expected,[30.]*5,80.),(4,4))
            self.assertEqual(r.reference(self.sample(count=k),[30.]*5,80.),(0,0))
            self.assertEqual(r.reference(self.sample(count=k,sign=-1.),[30.]*5,80.),(1,1))

    def test_stored_grant_lasts_six_windows(self):
        history=[30.]*5
        zero=self.sample(grant=0.,q=30.)
        for _ in range(5):self.assertEqual(r.reference(zero,history,80.),(0,0))
        self.assertEqual(r.reference(zero,history,80.),(6,6))

    def test_fail_closed_and_two_successive_updates(self):
        x=self.sample()
        self.assertEqual(r.reference(dict(x,valid=0),[],80.),(0,8))
        self.assertEqual(r.reference(dict(x,count=4096),[],80.),(0,8))
        self.assertEqual(r.reference(dict(x,grant=81.),[],80.),(0,8))
        x=dict(x,u=1.25,warning=1,immediate=0,latched=0,
               active=1,applied=0,stop=0,hard=0)
        windows=[x,dict(x,latched=1),dict(x,latched=1,applied=1)]
        self.assertEqual(r.audit(windows,80.,1,1)['report'],1)
        windows[-1]['applied']=0
        with self.assertRaises(Mismatch):r.audit(windows,80.,1,1)

    def test_unphysical_fields_and_corrupted_reports(self):
        with self.assertRaises(Mismatch):
            r.reference(dict(self.sample(),d=1.),[0.]*5,80.)
        with self.assertRaises(Mismatch):
            r.read('a',0,'a 0 '+' '.join(['1']*5+['nan']+['1']*(len(r.FIELDS)-8)))
        trial=r.setup('H7','test',fault='wrong')
        for change in (dict(skew=7.),dict(midpoint=4),dict(pairs=1),dict(jump=65),
                       dict(enabled=8),dict(reference=.70)):
            with self.assertRaises(Mismatch):replace(trial,**change).line()

    def test_trigger_classification(self):
        test=lambda q,d:r.rotor_cause([self.sample(q=q,d=d)]*6,5)
        self.assertEqual(test(-30.,0.),'opposing current')
        self.assertEqual(test(12.,0.),'shortfall')
        self.assertEqual(test(60.,0.),'above allowance')
        self.assertEqual(test(30.,23.),'d component')

    def test_fixed_point_ranges(self):
        # Independent bound on mean quantization for 25 valid words.
        worst=0.
        for total in range(-25*4093,25*4093+1):
            value=(total*5243+8192)//16384
            self.assertLess(abs(total*5243+8192),2**31)
            worst=max(worst,abs(value-8*total/25))
        self.assertLess(worst,1.26)
        ch=16800
        beta=math.ceil((3*ch*18919+16384)/32768)
        self.assertLess(3*ch*18919+16384,2**31)
        self.assertLess(ch*ch+beta*beta,2**31)
        self.assertLess((ch+beta)*16384+8192,2**31)

    def test_fixed_inputs(self):
        batch=list(sentry.cases())
        self.assertEqual(len(batch),176)
        self.assertEqual(len({t.name for t in batch}),len(batch))
        for trial in batch:
            self.assertTrue(trial.pairs==25 and trial.midpoint and trial.enabled==7)
            self.assertTrue(trial.line().endswith('\n'))
