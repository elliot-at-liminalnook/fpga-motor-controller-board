import unittest

from reve.lab import trace


class Lineage(unittest.TestCase):
    def test_every_gate(self):
        rows, reg = trace.load()
        self.assertEqual(len(rows), 29)
        self.assertEqual(set(trace.SCOPE),{r['scope'] for r in rows})
        self.assertEqual({r['id'] for r in rows},
                         {f'E{k:02}' for k in range(1,30)})
        self.assertEqual(set(g for r in reg.values() for g in r['gates']),
                         {f'V{k+1}' for k in range(10)})

    def test_broken_trace(self):
        rows,reg=trace.load()
        for key,val in (('id','E02'),('scope','cheap'),('requirements','FUT2'),
                        ('evidence','docs/rev-e/TRACE.md ../x.md'),
                        ('local','Assumed.'),('counterexample','')):
            bad = [{**rows[0], key:val},*rows[1:]]
            with self.assertRaises(ValueError):
                trace.validate(bad,reg)
