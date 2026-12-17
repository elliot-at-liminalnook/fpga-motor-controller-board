from dataclasses import replace
import unittest
import numpy as np
from revd import search as s


class Tournament(unittest.TestCase):
    def test_balanced(self):
        a=s.pool(0)
        self.assertEqual(len(a),128)
        for group in s.GROUPS:
            g,v=a[group+'-000']
            x,c=s.decode(g,v)
            self.assertAlmostEqual(x.length,.0245)
            self.assertEqual(x.drive,s.A.ALL[g].drive)
            self.assertAlmostEqual(c.vibration,1.)
            self.assertAlmostEqual(c.estimate,3e6)
            self.assertEqual(sum(y[0]==g for y in a.values()),32)

    def test_lost(self):
        data={'seat-000':('seat',s.CENTER)}
        row=dict(key='seat-000',pair=0,pass_axes=2,wins=s.DENOM.tolist(),
                 trip=0,peak_N=6.,travel_mm=7.)
        fit=lambda *rows:s.rank(data,list(rows))['seat-000']
        self.assertEqual(fit(row)['success'],[1.]*10)
        bad=fit(row,dict(row,pair=1,pass_axes=1))
        self.assertEqual(bad['success'],[.5]*10)
        self.assertEqual(bad['worst_quarter'],0.)
        self.assertLess(fit(dict(row,trip=1))['objective'],fit(row)['objective'])
        self.assertLess(fit(dict(row,peak_N=7.51))['objective'],fit(row)['objective'])
        self.assertEqual(fit(dict(row,exception='bad'))['errors'],1)
        with self.assertRaises(ValueError):
            fit(row,row)

    def test_fresh(self):
        pop=s.pool(0)
        scores={k:dict(group=g,point=x,objective=i/100.) for i,(k,(g,x)) in enumerate(pop.items())}
        a=s.evolve(scores,45,5)
        b=s.evolve(scores,46,5)
        for g in s.GROUPS:
            self.assertFalse(np.array_equal(a[g+'-004'][1],b[g+'-004'][1]))
            self.assertTrue(np.array_equal(a[g+'-002'][1],b[g+'-002'][1]))
        self.assertEqual(len(set(s.SEEDS)),3)
        z,_=s.panel(s.SEEDS[0],24)
        y,_=s.panel(s.SEEDS[1],48)
        self.assertFalse(np.array_equal(z['zero'],y['zero'][:48]))
