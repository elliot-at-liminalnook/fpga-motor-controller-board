import unittest
import numpy as np
from revd import guides as g


class Kinematics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ps=g.V.inputs(3)
        cls.args=g.V.options('medium',4.)|dict(weakening=(35.e-6,.03))

    def simulate(self,a,b):
        return g.F.grip(self.ps,3,g.V.SEED,guides=(a,b),**self.args)

    def test_exchange(self):
        z=self.simulate(g.guide('pivot',.004),g.guide('strip',0.,-1.))
        L,R=z.carL,z.carR
        reach=np.sqrt(.035**2-(L-.004)**2)
        np.testing.assert_allclose(z.guideL,np.sqrt(.035**2-.004**2)-reach,atol=1.e-14)
        np.testing.assert_allclose(z.guideR,-.6*R**2/.040,atol=1.e-14)
        np.testing.assert_allclose(z.reactionL[1:],(z.shearL*(L-.004)/reach)[:-1],atol=1.e-14)
        np.testing.assert_allclose(z.reactionR[1:],(-30*R*z.shearR)[:-1],atol=1.e-14)
        d=lambda a:np.diff(a,prepend=0.)
        np.testing.assert_allclose(z.exchange,
            np.cumsum(z.reactionL*d(L)+z.reactionR*d(R)),atol=1.e-14)
        transfer=np.cumsum(z.shearL*d(z.guideL)+z.shearR*d(z.guideR))
        np.testing.assert_allclose(z.exchange-z.work_error,transfer,atol=1.e-13)
        self.assertGreater(float(abs(z.reactionR).max()),.025)
        self.assertLess(float(abs(z.balance).max()),1.e-7)

    def test_control(self):
        zero=g.guide('ideal')
        z=self.simulate(zero,zero)
        for name in ('reactionL','reactionR','exchange','work_error','guideL','guideR'):
            self.assertFalse(z[name].any())
        with self.assertRaises(ValueError):
            g.F.grip(self.ps,3,g.V.SEED,guides=(g.guide('pivot'),zero))
        self.assertTrue(np.any(self.simulate(g.guide('strip'),zero).left!=z.left))

    def test_matching(self):
        for i in (0,5):
            a=g.mount('pivot',i,'above')
            b=g.mount('pivot',i,'below')
            self.assertEqual(a[0].center,b[0].center)
            self.assertEqual(a[0].tilt,b[0].tilt)
            self.assertEqual(a[0].curvature,-b[0].curvature)
            self.assertNotEqual(a[0],a[1])
