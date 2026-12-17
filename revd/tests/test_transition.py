import unittest
from revd import convergence as c
from revd.study import data
import numpy as np


class Friction(unittest.TestCase):
    def test_control(self):
        q=data('polymer')
        old=next(x for x in q if x['pair']==10 and x['layer']=='medium'
             and x['value']==4. and x['refine']==1)
        ps=c.R.inputs(10)
        again=c.one(ps,10,'medium',4.,'jump',1)
        self.assertEqual(old['slide_mm'],again['slide_mm'])
        self.assertFalse(again['rescue'])
        self.assertTrue(c.one(ps,10,'medium',4.,'jump',16)['rescue'])

    def test_smooth(self):
        ps=c.R.inputs(9)
        y=c.one(ps,9,'medium',4.,'smooth',1)
        self.assertLess(y['balance_J'],1.e-7)
        self.assertTrue(np.isfinite(y['slide_mm']))
        self.assertGreater(y['response_switch'],0)
        with self.assertRaises(ValueError):
            c.F.grip(ps,9,c.R.SEED,weakening=(1.,.2))
