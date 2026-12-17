import unittest
from revd import zero as z


class Tare(unittest.TestCase):
    def test_counterexample(self):
        d=z.D
        p=d.C.unit(d.SEED,0)[0].modify(world=d.C.M.C.STATION_OBJECT)
        case=z.record(p,1.e-6,-.2,613,0,0.)
        self.assertEqual(case['accepted_bad'],1)
        self.assertAlmostEqual(case['near_gf'],.52036,places=4)
        self.assertAlmostEqual(case['adjusted']['true_gf'],1.48014,places=4)
        self.assertLess(case['adjusted']['seen_gf'],1.03)
        self.assertGreater(case['adjusted']['true_gf'],case['fixed']['true_gf'])

    def test_occlusion(self):
        a=z.sight(0.,0.,0.,0.,.0004)
        self.assertFalse(z.select(a,'marker',False))
        self.assertTrue(z.select(a,'marker',True))
        self.assertTrue(z.select(a,'oversight',True))
        self.assertFalse(z.select(a,'window',True))
