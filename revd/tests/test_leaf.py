import unittest
from dataclasses import replace
import numpy as np
from revd import leaf as m


class LeafTests(unittest.TestCase):
    def test_small_motion(self):
        # Standard fixed-guided beam result, two parallel strips.
        self.assertAlmostEqual(m.GUIDE.rate,60.3125)
        y=m.elastic(m.GUIDE,.000010,0.,128)
        self.assertAlmostEqual(y['reaction_N']/.000010/m.GUIDE.rate,1.,delta=.0001)
        self.assertAlmostEqual(y['shortening_mm']/(1000*.6*.000010**2/.040),1.,delta=.0002)
        self.assertAlmostEqual(y['strain_energy_mJ']/(500*m.GUIDE.rate*.000010**2),1.,delta=.0001)

    def test_mesh(self):
        a,b=[m.elastic(m.GUIDE,.008,1.765197,n) for n in (96,192)]
        for key in ('stress_MPa','shortening_mm','reaction_N'):
            self.assertAlmostEqual(a[key]/b[key],1.,delta=.0005)

    def test_work(self):
        # Differentiate strain energy minus compression work independently.
        def value(x):
            t=m.elastic(m.GUIDE,x,1.3)
            return t['strain_energy_mJ']-1.3*t['shortening_mm']
        step=.0000001
        self.assertAlmostEqual((value(.007+step)-value(.007-step))/(2000*step),
                    m.elastic(m.GUIDE,.007,1.3)['reaction_N'],places=7)

    def test_unstable(self):
        self.assertGreater(m.GUIDE.compression,1.765197)
        thin=replace(m.GUIDE,thickness=.00009)
        self.assertLess(thin.compression,1.765197)
        self.assertLess(m.elastic(thin,.008,1.765197)['min_N'],0.)
        self.assertGreater(m.elastic(thin,.008,-1.765197)['min_N'],0.)

    def test_opposed(self):
        self.assertEqual(m.folds(m.FOLD,.008,0.)['sag_mm'],0.)
        self.assertGreater(m.folds(m.FOLD,.008,1.765197)['sag_mm'],.6)
        self.assertAlmostEqual(m.folds(m.FOLD,.008,-.49)['sag_mm'],
                           -m.folds(m.FOLD,.008,.49)['sag_mm'])
