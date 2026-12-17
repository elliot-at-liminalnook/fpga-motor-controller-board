from dataclasses import replace
import numpy as np
import unittest
from revd import depth as d,rematch as r


class Web(unittest.TestCase):
    def test_gap(self):
        for k in (3500.,6000.,11000.,18000.):
            for gap in (0.,.00022,.00053,.00075):
                self.assertAlmostEqual(d.intercept(gap+2./k,gap+6./k),gap)

    def test_one_change(self):
        a=r.proposal('rounded')
        b=r.proposal('balanced')
        self.assertEqual(replace(a,label='balanced',layout=replace(a.layout,normal_scale=1.3)),b)
        self.assertEqual(replace(b,label='refit',state='service'),r.proposal('refit'))
        old={r.V.seed(p) for p in r.V.PAGES}|{r.H.seed(p) for p in r.H.NORMAL+r.H.RARE}
        new={r.seed(p) for p in r.H.NORMAL+r.H.RARE}
        self.assertTrue(new.isdisjoint(old))
        self.assertEqual(len(new),56)

    def test_additive(self):
        b=d.A.shop.Batch(81473,20)
        s=r.proposal('balanced').layout
        z=d.A.variables(b)
        m,f=d.A.construct(z,s,d.A.World())
        o=d.read(b,z,m,f,s)
        a=d.C.decide(o,s,'physics')
        y=d.require_depth(o,s)
        self.assertFalse(np.any((a.action!=d.D.READY)&(y.action==d.D.READY)))
        o['light'][:]=.002
        self.assertFalse(np.any(d.require_depth(o,s).action==d.D.READY))
        o['light'][:]=np.nan
        self.assertFalse(np.any(d.require_depth(o,s).action==d.D.READY))
