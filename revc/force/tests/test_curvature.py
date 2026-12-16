"""Check circle interpolation and independent force rotation."""
import unittest
import numpy as np

from ..curvature import profile,tangent,error,compare,normal
from .. import GF


class Shape(unittest.TestCase):
    def test_locus_and_tangents(self):
        y=np.linspace(-3.,3.,201)
        t=.04
        for k in (-.05,-.02,.002,.05):
            x=profile(y,t,k)
            # Circle centre is opposite the inward closing coordinate
            # by one signed radius along the normal at the origin.
            radius=np.hypot(x+np.cos(t)/k,y+np.sin(t)/k)
            np.testing.assert_allclose(radius,abs(1./k),rtol=2.e-15)
            h=1.e-5
            d=(profile(y+h,t,k)-profile(y-h,t,k))/(2.*h)
            np.testing.assert_allclose(-np.arctan(d),normal(y,t,k),rtol=0.,atol=1.e-10)
        x=profile(y,t,0.)
        np.testing.assert_allclose(x,-y*np.tan(t),rtol=1.e-13)
        self.assertAlmostEqual(tangent((x[0],0.,x[-1],3.),.7),t)

    def test_new_point_matters(self):
        r=compare(-1./30.,1.,500)
        self.assertGreater(r["one_gf"],5.)
        self.assertGreater(abs(r["mid_gf"]),.85)
        self.assertLess(abs(r["corrected_gf"]),.004)
        self.assertLess(r["fitted95_gf"],.19)
        self.assertAlmostEqual(error(0.,np.pi/2),115.-4./GF)
        self.assertAlmostEqual(error(.05,.05),0.)
