"""Check load-independent reasoning and retain a false confirmation."""
from dataclasses import replace
import unittest
import numpy as np

from ..support_test import amplitude,run,DIRECT,LIGHT,ACTIVE,FILTER,NEW
from ..support_drift import motion,judge


class SupportEvidence(unittest.TestCase):
    def test_cosine_response_rejects_constant_load(self):
        p=2400
        t=np.arange(1,2*p+1)*2.*np.pi/p
        a,b=amplitude(3.61+.018*np.cos(t)-.011*np.sin(t),p)
        self.assertAlmostEqual(a,.018)
        self.assertAlmostEqual(b,-.011)

    def test_optical_drift_fit(self):
        t=np.arange(-.424,.966,.008)
        z=.000316+8.e-6*t+.00003*motion(t)
        z[t>.57]-=.000305
        z[-2:]+=np.array([4.e-6,-4.e-6])
        ok,x,rate,limit,_=judge(t,z,.970,3.)
        self.assertTrue(ok)
        self.assertAlmostEqual(x,.000305)
        self.assertAlmostEqual(rate,8.e-6)
        self.assertAlmostEqual(limit,.00015)
        self.assertFalse(judge(t,np.full_like(t,.000316),.970,3.)[0])
        self.assertFalse(judge(t[:-5],z[:-5],.970,3.)[0])

    def test_low_force_and_single_reset(self):
        s=FILTER.scene(0,NEW)
        true=run(s,FILTER,LIGHT)
        self.assertTrue(true["completed"])
        direct=run(s,FILTER,DIRECT,1500.,"single")
        self.assertTrue(direct["unsupported"])
        self.assertGreater(direct["present_um"],1000.)
        held=run(s,FILTER,LIGHT,1500.,"single")
        self.assertTrue(held["retained"])
        self.assertFalse(held["contact"] or held["allowed"])

    def test_resonance_can_look_like_table(self):
        s=FILTER.scene(4,NEW)
        slow=run(s,FILTER,ACTIVE,1500.,"step")
        fast=run(s,FILTER,replace(ACTIVE,period=600),1500.,"step")
        self.assertTrue(slow["ready"] and fast["ready"])
        self.assertTrue(slow["retained"])
        self.assertLess(slow["stiffness"],0.)
        self.assertGreater(fast["stiffness"],20000.)
        self.assertTrue(fast["unsupported"])
        self.assertGreater(fast["later_uJ"],1500.)
