"""A random process must never depend on the order of other experiments."""
import unittest

from reve.lab.cohort import LOTS, STREAMS, counts, rng, score_install


class Sampling(unittest.TestCase):
    def test_replay(self):
        first = rng("development", 3, "motor").normal(size=4)
        rng("development", 3, "contact").normal(size=8192)
        self.assertEqual(first.tolist(), rng("development",3,"motor").normal(size=4).tolist())
        words = [rng(lot, i, stream, j).bit_generator.random_raw()
                 for lot in LOTS for stream in STREAMS for i in range(3) for j in [0,1]]
        self.assertEqual(len(set(words)), len(LOTS)*len(STREAMS)*6)

    def test_identifiers_fail_closed(self):
        for args in (("dev",0,"motor"), ("development",0,"power"),
                     ("selection",-1,"link"), ("challenge",1,"link",2**32)):
            with self.assertRaises(ValueError):
                rng(*args)

    def test_every_attempt_counts_once(self):
        rows = [(a,b,c) for a in (False,True) for b in (False,True,None)
                for c in (True,False,None)]
        self.assertEqual(score_install(rows),
            dict(accepted_good=3,refused_good=3,accepted_defect=3,refused_defect=3,
                 admitted_unknown=3,refused_unknown=3,attempts=18,successful=1))
        self.assertEqual(score_install([(False,True,True)]*50)["successful"], 0)
        with self.assertRaises(ValueError):
            counts([(None,True)])
        with self.assertRaises(ValueError):
            score_install([(True,True,"pass")])
