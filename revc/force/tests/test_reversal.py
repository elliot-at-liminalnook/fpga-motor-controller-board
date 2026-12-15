"""Angle disturbances change readings. The plant stays separate."""
import math
import unittest

import numpy as np

from revc.held import Mismatch
from ..finger import run,schedule,FS

BASE=dict(shape_deg=0.,third_deg=0.,magnet=0.,viscous=0.,
          bits=24,sigma_deg=0.,read_us=0.,rate=FS)


class AngleTest(unittest.TestCase):
    def test_minor_paths_and_straight_line(self):
        t=np.arange(1000)/FS
        u=schedule(.05,surface=.2,current=np.where(t<=.017,.001,-.002))
        y=run(u,BASE|dict(hyst_deg=.06),dict(drive=0.))
        x=np.r_[0.,y.theta[:-1]]
        z=np.zeros_like(x)
        half=math.radians(.03)
        # Nearest admissible reading given the previous output.
        for j in range(1,len(x)):
            z[j]=np.clip(z[j-1],x[j]-half,x[j]+half)
        np.testing.assert_allclose(x+y.angle_shift,z,rtol=1.e-11,atol=2.e-15)
        self.assertAlmostEqual(max(y.angle_shift),half)
        self.assertAlmostEqual(min(y.angle_shift),-half)
        r=run(u,BASE|dict(hyst_deg=.06,hyst_span=.10),dict(drive=0.))
        np.testing.assert_array_equal(r.actual,y.actual)
        np.testing.assert_array_equal(r.theta,y.theta)
        first=np.argmax(x)
        exp=-half*(1.-np.exp(-np.degrees(x[:first])/.10))
        np.testing.assert_allclose(r.angle_shift[:first],exp,rtol=1.e-10,atol=1.e-16)

    def test_superposition_and_loss_of_field(self):
        u=schedule(.0005,surface=.1)
        # Rotor at zero. U carries one ampere with this commutation.
        w=BASE|dict(commutation=-math.pi/2.,i0=1.,stray_per_A=.1)
        for d in (0.,math.pi/2.,-.17,math.pi):
            y=run(u,w|dict(stray_direction=d))
            self.assertAlmostEqual(y.angle_shift[0],np.angle(1.+.1*np.exp(1j*d)))
        with self.assertRaises(Mismatch):
            run(u,w|dict(stray_per_A=-.75))

    def test_noise_rms_and_correlation(self):
        for rho in (0.,.7,.95):
            y=run(schedule(1.8,surface=.1),BASE|dict(angle_rho=rho,sigma_deg=.0033),
                  dict(drive=0.))
            z=np.degrees(y.encoder)
            self.assertAlmostEqual(np.std(z),.0033,delta=.00022)
            self.assertAlmostEqual(np.corrcoef(z[1:],z[:-1])[0,1],rho,delta=.02)
            self.assertTrue(np.all(y.theta==0.))
        for invalid in (dict(hyst_deg=-.1),dict(hyst_span=.5),dict(angle_rho=1.)):
            with self.assertRaises(Mismatch): run(schedule(.005),invalid)


if __name__=="__main__":
    unittest.main()
