"""Cross-check two masses by harmonic balance and direct integration."""
import unittest
import numpy as np
from ..anti_resonance import Contact,check,Tone


class ForceSection(unittest.TestCase):
    def test_independent_harmonic_solution(self):
        for m in (.0002,.006,.01):
            for b in (0.,.42,30.):
                model=Contact(2.e3,m,7.e-5,90000.,.3*b,b)
                u,v=model.modes()
                self.assertLess(u,v)
                for hz in (0.,12.,70.,127.,322.,800.):
                    self.assertLess(abs(model.ratio(hz)-model.matrix(hz)),1.e-11)
                if not b:
                    self.assertAlmostEqual(abs(model.ratio(u)),0.)
                    self.assertAlmostEqual(abs(model.ratio(v)),0.)
                    self.assertLess(model.ratio(1.2*u).real,0.)
                else:
                    self.assertGreater(model.weakest()[1],.001)
        light=Contact(2000.,.00025,.00005,90000.)
        self.assertGreater(light.modes()[0],400.)
        self.assertAlmostEqual(light.ratio(0.),1.)

    def test_real_loss_and_refinement(self):
        def change(x,w,c,z,k):
            w.update(refine=3,dissipation=.14*2000./(4.*2.*np.pi*80.))
        a=check(6,Tone(80),alter=change)
        self.assertTrue(a["valid"])
        self.assertLess(a["error"],.003)
        self.assertLess(a["measured_gf"],1.)
        self.assertGreater(a["actual_gf"],6.)
        self.assertLess(a["balance_nJ"],.01)
        self.assertGreater(a["ratio"],.13)
