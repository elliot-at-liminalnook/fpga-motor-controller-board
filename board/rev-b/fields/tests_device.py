"""Independent constraints on the 200 V MOSFET approximation."""
import unittest
import numpy as np
from device import Transistor,GD,DS,CGS,charge,capacitance,stored


class Switch(unittest.TestCase):
    def test_blocking(self):
        # Table 4, 160 V, zero gate. A prior hot diode interpolation
        # introduced over 2 mA reverse bias current in place of <=100 uA.
        for temp,amps in [(25.,1.e-6),(125.,100.e-6)]:
            d=Transistor(temp=temp)
            Is,n,rs=d.diode
            self.assertLess(Is,amps)
            self.assertLess(Is+d.current(0.,160.),amps)

    def test_channel(self):
        d=Transistor()
        self.assertAlmostEqual(d.sat(3.7),.000251,delta=1.e-7)
        self.assertAlmostEqual(d.resistance(10.,126.),.0057,delta=.0001)
        self.assertAlmostEqual(d.resistance(15.,126.),.0049,delta=.0001)
        self.assertAlmostEqual((d.sat(7.58)-d.sat(7.56))/.02,65.,delta=1.)
        for t in (25.,75.,125.,175.):
            q=Transistor(temp=t)
            v=np.linspace(-2.,200.,151)
            for g in (0.,3.,4.,6.,8.,15.):
                self.assertGreaterEqual((v*q.current(g,v)).min(),0.)
                np.testing.assert_allclose(q.current(g,v),-q.current(g-v,-v),rtol=1.e-9,atol=1.e-8)

    def test_integrals(self):
        for p in [GD,DS]:
            # Check both derivatives across forward bias, zero and the knee.
            x=np.r_[np.linspace(-22.,200.,101),0.,p[-1]]
            h=.00001
            c=capacitance(p,x)
            np.testing.assert_allclose((charge(p,x+h)-charge(p,x-h))/(2*h),c,atol=1.e-5)
            np.testing.assert_allclose((stored(p,x+h)-stored(p,x-h))/(2*h),x*c,atol=1.e-5)
        self.assertAlmostEqual(CGS+capacitance(GD,100.),5.60,delta=.001)
        self.assertAlmostEqual(capacitance(GD,100.)+capacitance(DS,100.),.89,delta=.001)
        self.assertAlmostEqual(charge(GD,100.)+charge(DS,100.),226.,delta=.2)
        self.assertAlmostEqual(charge(GD,93.4)-charge(GD,-6.3),14.,delta=.14)


if __name__=='__main__':
    unittest.main()
