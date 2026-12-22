import unittest

import numpy as np
from ..lab import neighbors as n


class Neighbors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fn=n.connect(n.library()[0])

    def test_wrap_both_ways(self):
        for bits in (12,14):
            period=1<<(16-bits)
            ticks=np.arange(100)
            for sign in (-1,1):
                q=(-period*((ticks//3)%2))&65535
                history=sign*(ticks//7+65534)
                first,second=n.check_idle(self.fn,bits,q,history)
                self.assertEqual(second,39)
                self.assertEqual(first,45 if bits==14 else -1)

    def test_distinct_and_invalid(self):
        t=np.arange(200)
        names=((t//3)%3-1)*16
        self.assertEqual(n.check_idle(self.fn,12,names,t//8),(-1,-1))
        with self.assertRaises(ValueError):n.check_idle(self.fn,13,names,t//8)
        with self.assertRaises(ValueError):n.check_idle(self.fn,12,names+1,t//8)

    def test_preserve_bad_selection_episode(self):
        old=n.p.connect(n.p.library()[0])
        trial=n.score(self.fn,old,'challenge',5912,'D63',n.w.ADDED[3])
        self.assertEqual([v['healthy'] for v in trial],[-1,1226,-1])
