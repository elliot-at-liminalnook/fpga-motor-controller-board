import unittest
import math
import numpy as np
from revc import extrema as e
from revc.held import Mismatch


class Harmonics(unittest.TestCase):
    def test_spectrum(self):
        # Solve independently from the Fourier coefficients of the PWM
        # voltage. Differentiating the cosine terms in duty at 50 percent
        # leaves only even harmonics with alternating signs. Integrate
        # voltage to obtain current, then apply both filters in frequency.
        m=np.arange(1,100001)
        s=4j*math.pi*m/e.PERIOD
        for z,p,t in [(210.,210.,130.),(200.,160.,105.),(1000.,1200.,275.),
                      (5800.,4640.,-30.),(150.,e.f.AMP,5.),(200.,0.,170.)]:
            path=(1.+s*z)/((1.+s*p)*(1.+s*e.f.AMP))
            expected=np.real(np.sum(2.*(-1.)**m*np.exp(s*t)*path/s))
            self.assertAlmostEqual(e.slope(t,z,p),expected,delta=.002 if not p else .000005)
            self.assertAlmostEqual(e.slope(e.offset(z,p),z,p),0.,places=8)

    def test_exact_match(self):
        for z in (0.,.01,100.,e.f.AMP,1500.,5200.):
            self.assertAlmostEqual(e.offset(z,z),e.f.AMP,places=6)
            self.assertAlmostEqual(e.slope(0.,z,z),e.f.AMP,places=6)
        self.assertAlmostEqual(e.Filter(.5,1.).zero,1000.)
        self.assertEqual(e.Filter(.5,1.).timing('periodic'),8)

    def test_guardrails(self):
        for arg in [(-5000.,3.,5.),(20.,-1.,3.),(4.,1.,-4.)]:
            with self.assertRaises(Mismatch):e.slope(*arg)
        with self.assertRaises(ValueError):e.Filter(.1,.8).timing('auto')
        with self.assertRaises(Mismatch):list(e.groups([]))

    def test_no_movement_input(self):
        for r in (.8,1.2):
            cfg=e.Filter(.5,r)
            shifts={cfg.at(k,s,19.,'independent','periodic').analog.run.shift
                    for k in ('zero','pos','neg','work') for s in (-2.,1.,2.3)}
            self.assertEqual(len(shifts),1)
        runs=list(e.trials())
        self.assertEqual(len({x.name for x in runs}),408)
        self.assertTrue(all(x.line() for x in runs))
