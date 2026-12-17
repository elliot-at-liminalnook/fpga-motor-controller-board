from unittest import TestCase
from dataclasses import replace
import numpy as np
from revd import roll as R


class Cylinder(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ps=R.J.V.inputs(3)
        cls.args=R.J.V.options('medium',4.)|dict(weakening=(35.e-6,.03),
                guides=R.J.mount('strip',3,'opposed'),refine=2)

    def go(self,d):
        return R.F.grip(self.ps,3,R.J.V.SEED,drop=.55,roll=d,**self.args)

    def test_momentum(self):
        d=R.MODES['body']
        y=self.go(d)
        m=R.P.bank(R.J.V.SEED)['m'][3]
        # Integrate the logged net moment on the whole servo step.
        I=m*d.inertia*d.radius**2
        dp=d.radius*(y.shearR-y.shearL)/20000.
        np.testing.assert_allclose(np.cumsum(dp),I*y.spin,atol=1.e-11)
        np.testing.assert_allclose(.5*I*y.spin**2,y.rotation_J,atol=1.e-12)
        self.assertLess(max(abs(y.balance)),1.e-8)
        self.assertGreater(max(abs(y.angle)),.0005)

    def test_scaling(self):
        # Halving the radius preserves rim travel and doubles the angle.
        d=R.MODES['lossy']
        y=self.go(d)
        x=self.go(replace(d,radius=d.radius*.5))
        np.testing.assert_array_equal(x.angle,2.*y.angle)
        np.testing.assert_array_equal(x.shearL,y.shearL)
        self.assertLess(max(abs(y.balance)),1.e-8)
        z=self.go(R.MODES['locked'])
        self.assertTrue(np.all(z.angle==0.))
        self.assertFalse(np.array_equal(z.shearL,y.shearL))

    def test_reject(self):
        with self.assertRaises(ValueError):self.go(R.F.Cylinder(.02,.0))
