"""Check the force law against a different geometry and contact integral."""
import unittest
from dataclasses import replace

import numpy as np

from revc.held import Mismatch
from .. import GF
from ..spokes import Web,rod
from ..plate import Support,balance,static,score


class PlateTest(unittest.TestCase):
    def test_linear_bending_limit(self):
        # For a clamped-guided strip at negligible tension, the
        # end reaction is twelve EI/L^3 times displacement.
        g=Web(pretension=0.)
        r=rod(g,1.e-7,n=1024)
        self.assertAlmostEqual(r["displacement"]*g.bending/1.e-7,1.,delta=2.e-6)
        self.assertAlmostEqual(r["energy"]/(.5e-7*r["displacement"]),1.,delta=2.e-6)
        with self.assertRaises(Mismatch): Web(width=.03)

    def test_finite_rotations_respect_work(self):
        for f in (GF,.12,1.,4.):
            a,b=[rod(Web(),f*k,n=256) for k in (.9999,1.0001)]
            slope=(b["energy"]-a["energy"])/(b["displacement"]-a["displacement"])
            self.assertAlmostEqual(slope/f,1.,delta=1.e-6)
        d=rod(Web(),4.)
        self.assertGreater(d["max_strain"],.4)
        self.assertLess(d["mean_strain"],.14)

    def test_pressure_integral_matches_calculated_force(self):
        # All these plates should give the same load in pure descent.
        for p in (-1,1):
            for space in (0.,.003):
                s=Support(profile=p,spacing=space)
                for z in (.00018,.00029,.00048,.0007):
                    f=s.normal(z)
                    info=balance((0.,z,0.),s,f,0.,0.,384,12,True)
                    self.assertLess(max(abs(info["residual"])),1.e-5)
        self.assertGreater(s.at(s.invert(4.)),3.65)

    def test_tilt_uses_the_actual_gradient(self):
        for spacing in (0.,.003):
            s=Support(spacing=spacing)
            v=np.array([-.000024,.00037,.000081])
            def evaluate(q):
                return balance(q,s,.5,.002,.2,14,20,True)
            for i in range(3):
                step=1.e-10
                d=np.eye(3)[i]*step
                a,b=[evaluate(q)["potential"] for q in (v-d,v+d)]
                self.assertAlmostEqual((b-a)/(2.*step),evaluate(v)["residual"][i],delta=1.e-7)

    def test_off_centre_defeats_inference(self):
        s=Support()
        a=score(s,4.,.003)
        self.assertLess(a["estimated_N"],1.)
        self.assertGreater(a["tilt_deg"],12.)
        b=score(replace(s,spacing=.003),GF,.003)
        self.assertLess(abs(b["error_gf"]),.01)
        x,_,k=static(s,GF,.003,.5)
        y,_,j=static(s,GF,-.003,-.5)
        np.testing.assert_allclose(y,x*[-1.,1.,-1.],atol=1.e-13)
        self.assertAlmostEqual(k,j,delta=1.e-5)


if __name__=="__main__":
    unittest.main()
