from dataclasses import replace
import unittest
import math
import numpy as np

from ..lab import precheck as p
from ..controller import identify


class Precheck(unittest.TestCase):
    def test_caps(self):
        for key,stage in p.MODELS:
            h,b=p.lab.external(key,stage,True)
            w=p.ds.allowed(h,32)
            t=p.pc.schedule(h,w,2)
            self.assertTrue(all(x>h.gap_s+200e-9 for x in t.widths))
            self.assertTrue(all(np.diff(t.widths)>0))
            self.assertLessEqual(w.duration+t.extra_time,h.approved.duration_s)
            self.assertLessEqual(w.energy+t.extra_energy,h.approved.energy_J)
            other=replace(h,approved=replace(h.approved,duration_s=w.duration))
            self.assertEqual(len(p.pc.schedule(other,w,2).widths),3)
            with self.assertRaises(identify.Refusal):
                p.pc.schedule(h,replace(w,duration=.1),2)

    def test_stop(self):
        h,b=p.lab.external('M83','S',True)
        w=p.ds.allowed(h,32)
        neutral=p.pc.EXCITE-p.pc.EXCITE.mean(axis=1,keepdims=True)
        fit=np.repeat(neutral[:,None,:],4,axis=1)
        width=w.lengths[0]
        self.assertFalse(p.pc.warning(h,width,fit,.05))
        for bad in (fit*9.,fit*.01,-fit,fit+.5):
            self.assertTrue(p.pc.warning(h,width,bad,.05))
        with self.assertRaises(identify.Refusal):
            p.pc.warning(h,width,fit[:5],.05)
        with self.assertRaises(identify.Refusal):
            p.pc.warning(h,width,fit*float('nan'),.05)

    def test_loss_at_zero_and_finite_R(self):
        for H,V in ((8.e-6,36.),(10.e-6,12.)):
            d=p.tolerance(H,V,12.,9.,.2)
            self.assertAlmostEqual(9.+.4+d*(2*V/3)/H,12.)
            for r in (.001,.01,.05,.2):
                before=9.4
                equilibrium=2*V/3/r
                after=equilibrium+(before-equilibrium)*math.exp(-d*r/H)
                self.assertTrue(before<after<12.)
            self.assertLess(p.tolerance(H,V,12.,11.5,.3),0.)

    def test_prior_fault(self):
        h,b=p.lab.external('D50','S',True)
        w=p.ds.allowed(h,32)
        for part in ('verified_support','separate_veto','independently_stopped'):
            bad=replace(h,approved=replace(h.approved,**{part:False}))
            with self.assertRaises(identify.Refusal):p.pc.schedule(bad,w,0)
            with self.assertRaises(identify.Refusal):p.pc.warning(bad,1e-6,np.zeros((6,4,3)),.01)
