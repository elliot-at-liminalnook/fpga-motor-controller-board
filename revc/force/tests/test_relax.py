import unittest
import math
import numpy as np

from revc.held import Mismatch
from .. import GF
from ..finger import FS, DT, balance, run, schedule
from ..relax import prescribed, wu, rapid, WU
from ..touch import start, OBS, measure
from ..search import encode, decode, LOOP


class ContactTests(unittest.TestCase):
    def test_constant_indentation_decay(self):
        # A surface displaced by 1 mm while position stays fixed.
        t=np.arange(round(.1*FS))*DT
        for name in ("A","B"):
            p=wu(name)
            x=run(schedule(.1,surface=-.001),
                  p|dict(magnet=0.,load_mass=1.e10),dict(drive=0))
            a,b,g,h,r,q=WU[name]
            def avg(period):
                return np.exp(-t/period)*(-math.expm1(-DT/period)*period/DT)
            pred=a*(1.-g-h+g*avg(r)+h*avg(q))
            np.testing.assert_allclose(x.actual,pred,rtol=2.e-9)
            self.assertLess(max(abs(balance(x))),1.e-9)
            self.assertTrue(np.all(np.diff(x.actual)<0.))

    def test_relaxation_is_passive_after_separation(self):
        # The free surface continues to recover out of contact.
        w=rapid()|dict(magnet=0.,load_mass=1.e10)
        t=np.arange(round(.15*FS))*DT
        wall=-np.interp(t,[0.,.02,.05,.052,.053,.054,.055],[0.,.001,.001,0.,
                                                        .0001,.0001,0.])
        x=run(schedule(.15,surface=wall),w,dict(drive=0))
        self.assertGreater(max(x.actual),.1)
        self.assertGreaterEqual(min(np.diff(x.loss)),-1.e-13)
        self.assertLess(max(abs(balance(x))),2.e-8)
        self.assertEqual(max(x.actual[t>=.052]),0.)
        self.assertLess(x.energy[-1],x.energy[round(.07*FS)])
        with self.assertRaises(Mismatch):
            run(schedule(.01),dict(g1=.6,g2=.5))
        with self.assertRaises(Mismatch):
            run(schedule(.01),dict(g2=-.1))

    def test_plot_counterexample(self):
        self.assertLess(prescribed("B",2.8,2.3),2.43)
        self.assertGreater(2.63-prescribed("B",2.8,2.3),20.*GF)
        self.assertGreater(prescribed("A",1.9,.9),prescribed("A",1.9,.1))

    def test_controller_fraction_and_search_defaults(self):
        converted=decode(encode(OBS))
        for k,v in converted.items():
            self.assertAlmostEqual(v, (LOOP|OBS)[k], places=5)
        zero=OBS|dict(balance_fraction=0.)
        a=run(start(),wu("A"),zero)
        b=run(start(),wu("A"),OBS|dict(command=1))
        np.testing.assert_array_equal(a.actual,b.actual)
        with self.assertRaises(Mismatch):
            run(start(),loop=dict(tracked=1.,damper=1))
        with self.assertRaises(Mismatch):
            run(start(),loop=dict(balance_fraction=1.1))
