"""Validate Hall curve processing and timing independently of acceptance."""
import unittest
import math
import numpy as np
from scipy.integrate import quad
from revc import magnetic as m,hall_response as h
from revc.held import Mismatch


class HallModel(unittest.TestCase):
    def test_ramp_and_equal_poles(self):
        # Exact first-order states with unity-ramp input and zero delay.
        for a,b in [(30.,70.),(40.,40.),(73.,73.+1.e-8),(39.,.001)]:
            for t in (0.,20.,93.,151.,330.):
                def integrand(x):
                    return (x+a*math.expm1(-x/a))*math.exp(-(t-x)/b)/b
                if t/b<1000:
                    value=quad(integrand,0.,t,epsabs=1.e-12)[0]
                    self.assertAlmostEqual(value,h.ramp(t,a,b),places=8)
                self.assertAlmostEqual(h.ramp(t,a,b),h.ramp(t,b,a),places=9)
            q=np.arange(801.)
            y=h.simulate((a,b,1.,0.),q)
            self.assertLess(np.max(np.abs(y-h.ramp(q,a,b))),1.e-8)
            self.assertTrue(np.all(y<=q+1.e-9))

    def test_spectral_integral(self):
        for model in ('tone','step'):
            a,b,g,z=m.characteristic(model)
            ideal=(a,b,g,0.)
            integrated=quad(lambda f:abs(h.response(ideal,f*1.e6))**2,0.,math.inf)[0]
            self.assertAlmostEqual(integrated,250./(a+b),places=8)
            self.assertEqual(h.response((a,b,g,z),0.),1.+0j)
            t=m.setup('7',model,'work',1.,38.,'test')
            self.assertAlmostEqual(t.analog.sigmas()[0],130.e-6*math.sqrt(integrated*1.e6)*(1.+z))
            self.assertEqual(t.analog.primary_limit,96.)
            self.assertAlmostEqual(t.analog.other_limit,92.)
            self.assertEqual(t.analog.mode,0)

    def test_step_interpolation(self):
        self.assertAlmostEqual(h.crossing(np.array([0.,.25,.75,1.]),.6),1.7)
        with self.assertRaises(Mismatch):h.crossing(np.zeros(3),.5)

    def test_window_advances_one_group(self):
        for n in (14,20):
            a=m.setup(str(n),'step','pos',2.,17.,'first')
            b=m.setup(str(n)+'early','step','pos',2.,17.,'first')
            self.assertEqual(a.stream.last-b.stream.last,8400//n)
            self.assertEqual(a.analog.sigmas(),b.analog.sigmas())
            self.assertLess(25.+b.analog.run.shift/168.+.19,50.)
        batch=list(m.screen())
        self.assertEqual(len(set(t.name for t in batch)),400)
        self.assertTrue(all(t.line() for t in batch))
