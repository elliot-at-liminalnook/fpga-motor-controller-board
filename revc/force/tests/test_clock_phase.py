"""Test the sample timing reference with an independent Fourier solution."""
import unittest
import numpy as np
from revc.held import Mismatch
from .. import clock_phase as p,clock_calibrate as c


class TestClockPhase(unittest.TestCase):
    def test_frequency_solution(self):
        # The circuit is linear within this limited reference. Integrate
        # the Fourier coefficients independently. Averaging half a carrier
        # apart removes the odd terms. Use centred high pulses.
        n=np.arange(2,20000,2)
        w=2j*np.pi*n/p.PERIOD
        for duty in (.23,.42,.5,.57,.80):
            for lag in (3.e-7,1.3e-6):
                h=12./((.79+w*.000165)*(1.+w*lag))
                for d in (0.,1.e-6,4.2e-6):
                    exact=2.*np.real(np.sum(np.exp(w*d)*h*np.sin(np.pi*duty*n)/(np.pi*n)))
                    self.assertAlmostEqual(exact,p.ideal(duty,lag,d),places=9)

    def test_shift_and_current_polarity(self):
        for lag in (.3,.8,1.3):
            miss=p.predict(1.4,.27,lag,0.)
            self.assertAlmostEqual(-miss,p.predict(-1.4,.27,lag,0.))
            self.assertGreater(miss,.001)
            a=c.analytic(lag,"C")-.014-1./36.
            self.assertLess(abs(p.predict(1.4,.27,lag,a)),.0002)

    def test_measurement_ignores_evaluator(self):
        s=c.scan(.85,restricted=True,drift=.006,symmetric=True)
        lag,delay,e,k=c.fitted(s,"C")
        self.assertTrue(c.permits(lag,delay,e,k))
        self.assertLess(abs(lag-.85),.04)
        s[:,1:5]=np.nan
        self.assertEqual(c.fitted(s,"C"),(lag,delay,e,k))
        s[:,5:]=.5
        with self.assertRaises(Mismatch):c.fitted(s,"C")

    def test_invalid_phases(self):
        a=c.scan(.8)
        t,v=a.T[:2]
        with self.assertRaises(Mismatch):c.fitted(a,"C")
        with self.assertRaises(Mismatch):c.infer(t[1:],v[1:])
        with self.assertRaises(Mismatch):c.infer(t,np.zeros_like(v))
        self.assertLess(abs(c.infer(t,v)-c.analytic(.8,"C")),.04)
