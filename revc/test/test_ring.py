"""Independent ideal LC formulas and a lossy energy audit."""
import math
import unittest
import numpy as np
from revc.held import Mismatch
from revc.ring import Circuit,Damper,OPTIONS,frequency,infer,peaks


class TestRinging(unittest.TestCase):
    def test_closed_form(self):
        for L,C,T in [(1.,1.,1.),(.4,1.5,3.),(2.,.6,9.)]:
            t=np.linspace(0.,20.,500)
            v,i,_=Circuit(L,C,0.).response(T,t)
            k=math.sqrt(L*C)
            u=np.maximum(t-T,0.)
            r=(t-u-k*(np.sin(t/k)-np.sin(u/k)))/T
            a=L*(np.cos(u/k)-np.cos(t/k))/T
            np.testing.assert_allclose(v[:,0],r,atol=1.e-12,rtol=1.e-12)
            np.testing.assert_allclose(v[:,1],a,atol=1.e-12,rtol=1.e-12)
            np.testing.assert_allclose(i[0],[0.,1.],atol=1.e-12)

    def test_energy(self):
        # Release at zero source. Initial circulating energy supplies
        # both resistors. Current leaving into the decaying load may
        # briefly supply energy as well when its terminal is negative.
        c=Circuit(.8,1.019,.08,OPTIONS['large'])
        t=np.linspace(0.,160.,40001)
        v,i,j=c.response(5.,t)
        power=c.R*i[:,1]**2+c.snub.ohm*j[:,1]**2+v[:,1]*np.maximum(0.,1-t/5.)
        store=.5*(c.L+(c.C+c.snub.nF)*c.R**2)
        self.assertAlmostEqual(np.trapezoid(power,t),store,delta=2.e-6)

    def test_two_frequencies(self):
        L,C=infer(frequency(.67,.92),frequency(.67,.92+2.2),2.2)
        self.assertAlmostEqual(L,.67)
        self.assertAlmostEqual(C,.92)
        L,C=infer(151.5,62.5,2.2)
        self.assertAlmostEqual(L,2.445885,places=5)
        self.assertAlmostEqual(C,.45121,places=5)
        self.assertAlmostEqual(frequency(1.45,.761+2.2),76.81,places=2)

    def test_one_edge_improves_and_one_worsens(self):
        x=peaks(Circuit(),5.)
        y=peaks(Circuit(snub=OPTIONS['large']),5.)
        self.assertGreater(x['release_ohm'],y['release_ohm'])
        self.assertLess(x['overshoot'],y['overshoot'])

    def test_invalid(self):
        for s in (Damper(1.),Damper(.47,-1.,.4),Damper(0.,2.,.1)):
            with self.assertRaises(Mismatch):
                Circuit(snub=s).model()
        with self.assertRaises(Mismatch):
            infer(62.5,151.5,2.2)
