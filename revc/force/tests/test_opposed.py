"""Coupled-axis equilibria, causal control and explicit pickup faults."""
import unittest

import numpy as np

from revc.held import Mismatch
from ..finger import FS,DT
from ..opposed import COORDINATED,settled,trial
from ..pickup import Example,PILOT,pickup,example,grade
from ..pickup_study import LIGHT
from ..transfer import smooth,time


class PairedTest(unittest.TestCase):
    def test_mean_and_difference_obey_two_equations(self):
        item=example(15)
        t=time(1.35)
        target=.02+3.98*smooth(t/.12)
        g=trial(item,target,COORDINATED,.03*(t>=.5),dict(gain=1.002,zero=.0007))
        a,b,o=g
        mean,bias,x=settled(4.,.03,COORDINATED,ga=1.002,za=.0007)
        self.assertAlmostEqual((mean-.015)*1.002+.0007,4.-bias)
        self.assertAlmostEqual(mean+.015,4.+bias)
        tail=slice(-round(.1*FS),None)
        self.assertAlmostEqual(np.mean(.5*(a.actual+b.actual)[tail]),mean,delta=.0002)
        self.assertAlmostEqual(np.mean(o.split_N[tail]),bias,delta=.00055)
        self.assertAlmostEqual(np.mean(o.separation[tail]),x,delta=3.e-6)
        np.testing.assert_allclose(o.grip_goal,target,rtol=0.,atol=1.e-14)
        np.testing.assert_allclose(o.grip_goal,.5*(a.request+b.request),atol=1.e-14)
        self.assertLessEqual(max(abs(o.split_N)),.180000001)
        self.assertTrue(np.all(abs(o.split_N)<=.12*target+1.e-12))

    def test_equal_squeeze_can_conceal_drift(self):
        item=example(15)
        t=time(.9)
        target=.02+3.98*smooth(t/.12)
        a,b,o=trial(item,target,{})
        p,q,v=trial(item,target,COORDINATED)
        for z in (a,b,p,q):
            self.assertAlmostEqual(np.mean(z.actual[-2000:]),4.,delta=.0002)
        j=round(.35*FS)
        self.assertGreater(abs(o.center[j]-o.center[-1]),.0005)
        self.assertLess(abs(v.center[j]-v.center[-1]),.00002)
        # Motor centering alone does not restore the object to its origin.
        self.assertGreater(abs(v.center[-1]),.002)

    def test_tactile_readings_are_delayed_and_do_not_reveal_ground_truth(self):
        e=Example()
        a=pickup(e,tactile=dict(sample=20.,wait=3.))
        indices=np.flatnonzero(np.diff(a.block.fresh,prepend=0.))
        np.testing.assert_array_equal(indices,np.arange(80,len(a.block),20))
        np.testing.assert_allclose(a.block.taken[indices],(indices-60)*DT,atol=1.e-15)
        # With both measurement streams frozen, a change in mass and
        # friction may change the forces but cannot change the plan.
        blind=dict(seized=.175,blind=.175)
        p=pickup(e,tactile=blind)
        r=pickup(Example(mass=.125,mus=(1.,1.)),tactile=blind)
        for x,y in ((p.left.request,r.left.request),(p.right.request,r.right.request),
                    (p.block.lift,r.block.lift),(p.block.stage,r.block.stage)):
            np.testing.assert_array_equal(x,y)
        self.assertGreater(max(abs(p.block.height-r.block.height)),.001)
        self.assertEqual(r.block.stage[-1],-1.)
        self.assertFalse(p.block.lost[-1])  # fresh packets can lie

    def test_sensor_loss_stops_arm_and_never_restarts(self):
        p=pickup(Example(),stage=LIGHT,tactile=dict(cut=.26))
        q=p.block
        stop=np.flatnonzero(q.lost)
        self.assertAlmostEqual(stop[0]*DT,.271,delta=DT)
        self.assertTrue(np.all(q.stage[stop[0]:]==-1))
        self.assertEqual(q.lift[-1],q.lift[-300])
        self.assertLess(q.lift[-1],.0004)
        self.assertGreater(q.lift[-1],0.)

    def test_patch_contact_and_mismatch(self):
        e=Example()
        p=pickup(e,stage=PILOT|dict(reserve=1.12))
        f=pickup(e.replace_pad(mismatch=1.55),stage=PILOT|dict(reserve=1.12))
        self.assertTrue(grade(e,p)["neat"])
        self.assertAlmostEqual(f.block.height[-1],0.)
        self.assertEqual(f.block.stage[-1],-1.)
        self.assertGreater(max(abs(f.block.slip_a)),.001)
        np.testing.assert_allclose(p.block.normal_a,.12*p.left.actual,atol=1.e-12)
        self.assertTrue(np.all(abs(p.block.strip_a)<=.5*p.block.normal_a+1.e-11))
        missed=pickup(e.replace_pad(share=0.),stage=PILOT|dict(limit=3.))
        self.assertTrue(missed.block.missing[-1])
        self.assertTrue(missed.block.clipped[-1])
        self.assertLessEqual(max(missed.left.request),3.)
        self.assertGreaterEqual(min(np.diff(missed.left.request)),-1.e-12)
        self.assertLessEqual(max(np.diff(missed.left.request)),75.*DT+1.e-12)

    def test_incoherent_plans_rejected(self):
        for changes in (dict(wait=129.),dict(sample=.5),dict(combined=-1.)):
            with self.assertRaises(Mismatch):
                pickup(Example(),tactile=changes)
        for changes in (dict(style=1.1),dict(center=-1.),dict(arm=9.),dict(limit=.7)):
            with self.assertRaises(Mismatch):
                pickup(Example(),stage=PILOT|changes)
