import unittest
from unittest.mock import patch
import numpy as np
from revd import repeat as V,lifecycle as L,assembly as A


class Refit(unittest.TestCase):
    def test_new_shops(self):
        main={V.H.seed(p) for p in V.H.NORMAL+V.H.RARE}
        side={V.seed(p) for p in V.PAGES}
        self.assertEqual(48,len(side))
        self.assertTrue(main.isdisjoint(side))
        with self.assertRaises(ValueError):V.seed(55)

    def test_reassembly(self):
        with patch.object(V.H,'recipe',lambda k:L.Recipe(k,A.WIDE,state='guided' if k=='chosen' else k)):
            for label in ('chosen','service','stale','worn'):V.ensure(label)
        with patch.object(V.H,'recipe',lambda k:L.Recipe(k,A.WIDE if k=='chosen' else A.SEAT,
                         state='guided' if k=='chosen' else k)):
            with self.assertRaises(ValueError):V.ensure('service')

    def test_rule(self):
        x=np.ones((4,10,2),int)*100
        x[:,:,1]=94
        self.assertTrue(V.R.assess(x)['passes_statistical_rule'])
        self.assertFalse(V.repeated(x)['service_rule'])
        x[:,:,1]=96
        self.assertTrue(V.repeated(x)['service_rule'])
        x[:,6,0]=5
        x[:,6,1]=5
        self.assertFalse(V.repeated(x)['service_rule'])

    def test_direction(self):
        q=[dict(page=56,pair=i,robot=i//12,jobs={'7':dict(success=i<14)}) for i in range(24)]
        x=V.R.supplement(q[:14],q,56)
        np.testing.assert_array_equal([[12,12],[2,2]],x)
        with self.assertRaises(ValueError):V.R.supplement(q[:14],q,57)
