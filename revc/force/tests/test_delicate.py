"""Small changes need both an absolute reading and a matching control."""
import unittest

import numpy as np

from revc.held import Mismatch
from .. import GF
from ..finger import INPUT,TRACE,FS
from ..strength import Test as PressureFixture
from ..delicate import LABELS,compare,replay,sequence,totals


class AdjustmentTest(unittest.TestCase):
    def test_one_change_at_each_load(self):
        q=PressureFixture("test",10.5).design()
        u,moves,p=sequence(q,.00038)
        _,b,c,d,e,n=p.marks()
        self.assertEqual(len(u),n)
        for m,start,base,height in zip(moves,(.44,b/FS+.3,d/FS+.4),(GF,10.5,GF),
                                         (.25,1.,.25),strict=True):
            a=m["at"]
            self.assertEqual(a,round(start*FS))
            self.assertEqual(m["count"],FS//5)
            self.assertAlmostEqual(u[a-1,0],base)
            self.assertAlmostEqual(u[a,0],base+GF*height)
            self.assertAlmostEqual(u[a+3999,0],base+GF*height)
            self.assertAlmostEqual(u[a+4000,0],base)
        self.assertTrue(np.all(u[e:,list(INPUT).index("withdraw")]==1.))
        with self.assertRaises(Mismatch): sequence(q,.001,steps=(1.,1.))

    def test_spontaneous_pressure_change_and_false_reading(self):
        a=1200
        f=np.zeros(3*a,[(k,'f8') for k in TRACE]).view(np.recarray)
        f.least[:]=GF
        f.request[:]=GF
        f.actual[:]=GF
        blank=f.copy()
        f.request[a:2*a]+=GF
        f.estimated=f.request
        args=dict(place="before",at=a,count=a,step_gf=1.)
        d=compare(f,blank,**args)
        self.assertEqual(d["signal_only"],1)
        self.assertEqual(d["step"],0)
        f.actual[a:2*a]+=GF
        d=compare(f,blank,**args)
        self.assertEqual(d["both"],1)
        self.assertEqual(d["first90_ms"],0.)
        # The pressure changed, but it would have changed anyway.
        blank.actual[a:2*a]+=GF
        d=compare(f,blank,**args)
        self.assertEqual(d["wrong_credit"],1)
        self.assertEqual(d["causal"],0)
        self.assertIsNone(d["first90_ms"])
        blank.amps[a-1]=.01
        with self.assertRaises(Mismatch): compare(f,blank,**args)

    def test_keep_failures_together_on_one_physical_unit(self):
        q=PressureFixture("test",4.).design()
        _,out=replay(2,q,hold=.08)
        self.assertEqual([m["place"] for m in out],list(LABELS))
        data=[dict(name="trial",**m) for m in out]
        data[0]["step"]=data[0]["both"]=0
        second=[dict(m,i=3,step=1,both=1,cycle_ok=1,space=0) for m in data]
        for d in totals(data+second):
            self.assertEqual(d["n"],2)
            self.assertEqual(d["all_force"],1)
            self.assertEqual(d["complete"],0)
        with self.assertRaises(Mismatch): list(totals(data+data))
        with self.assertRaises(Mismatch): list(totals(data[:-1]))


if __name__=="__main__":
    unittest.main()
