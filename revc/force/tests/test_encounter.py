"""Contact peaks precede force conversions. A zero target need not open."""
import unittest

import numpy as np

from revc.held import Mismatch
from ..finger import run,schedule,balance
from ..encounter import SKINS,GF,settled,seconds,specimen,SEED,approach
from ..backoff import OPEN,REACH,attempt
from ..hunt import FIRST
from ..impact import check,free
from ..unseen import spectrum


class ApproachTest(unittest.TestCase):
    def test_inertial_contact_and_wall_convergence(self):
        f,t=free(.01,.01,1.e4)
        self.assertAlmostEqual(f,.1)
        self.assertAlmostEqual(t,np.pi/2000.)
        for m in (.00004,.0004):
            for k in (1.e4,2.5e5):
                a,b=list(check(m,k,(1,8)))
                self.assertLess(abs(b["peak_error_pct"]),.1)
                self.assertLess(abs(b["peak_error_pct"]),abs(a["peak_error_pct"]))
                if m==.00004 and k==2.5e5:
                    self.assertLess(b["peak_us"],50.)
                    self.assertIsNone(b["position_nm"])

    def test_positive_and_negative_storage(self):
        # With no contact, flow through the dashpot dissipates energy,
        # and the internal forces cannot change total momentum.
        for d in (0.,.2):
            w=dict(face_mass=.00015,face_dash=d,face_spring=120.,face_stiff=1.e4,
                   face_curve=1.e6,face_knee=1.e-6,series=800.,extension=.00013,
                   magnet=0.,viscous=0.,load_mass=.012,inertia=.000002,
                   radius=.04,ratio=4.)
            z=run(schedule(.04,surface=.01),w,dict(drive=0.))
            self.assertEqual(max(z.actual),0.)
            self.assertGreater(max(z.carrier-z.finger),w["face_knee"])
            self.assertLess(min(z.carrier-z.finger),0.)
            momentum=.02*z.v+.012*z.carrier_speed+.00015*z.speed
            self.assertLess(max(abs(momentum)),1.e-10)
            self.assertLess(max(abs(balance(z))),1.e-11)
            self.assertTrue(np.all(np.diff(z.layer_J)>=0.))
            self.assertEqual(z.layer_J[-1]>0.,d>0.)

    def test_settling_requires_full_interval(self):
        self.assertIsNone(settled(np.array([0,1,0,1],bool),2))
        self.assertEqual(settled(np.array([1,1,0,1],bool),2),0)
        self.assertEqual(settled(np.array([1,0,1,1],bool),2),2)

    def test_release_and_unknown_gap(self):
        i=5
        gap,w=specimen(i,SKINS["gentle"])
        a=run(approach(gap=gap),w,FIRST,spectrum(i,True,SEED))
        b,score=attempt(i,SKINS["gentle"],OPEN)
        c,fast=attempt(i,SKINS["gentle"],REACH)
        np.testing.assert_array_equal(a[:seconds(1.45)],b[:seconds(1.45)])
        self.assertTrue(np.any(a.peak[-1000:]>0.))
        self.assertEqual(score["clear50"],1)
        self.assertTrue(fast["complete"])
        self.assertLess(fast["first_ms"],score["first_ms"])
        # Changing the unobserved gap has no effect before first contact.
        x=spectrum(i,True,SEED)
        g=run(approach(gap=gap+.0002),w,REACH,x)
        n=np.flatnonzero(c.peak>0.)[0]
        for field in ("peak","x","amps","estimated","speed","sensed"):
            np.testing.assert_array_equal(c[field][:n],g[field][:n])

    def test_reject_unphysical_layer_and_ambiguous_release(self):
        for invalid in (dict(face_mass=-1.),dict(face_spring=5.),
                        dict(face_mass=.0002,face_spring=50.)):
            with self.assertRaises(Mismatch):
                run(schedule(.005),invalid)
        with self.assertRaises(Mismatch):
            run(schedule(.005,withdraw=1.,target=GF),{},OPEN)
        with self.assertRaises(Mismatch):
            run(schedule(.005,withdraw=1.),{},FIRST)


if __name__=="__main__":
    unittest.main()
