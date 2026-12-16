"""Keep research limits and hypothetical job tolerances separate."""
import unittest
from .test_ruler import rows,receipt
from .. import grip_price as g
from revc.held import Mismatch


class Jobs(unittest.TestCase):
    def test_fixed_job_control(self):
        g.main()
        self.assertEqual(receipt("grip_price"),g.source())
        panel=rows("grip_price")
        self.assertEqual(len(panel),252)
        for method in g.COSTS:
            for size in g.INCREMENTS:
                group=[p for p in panel if p["mechanism"]==method and float(p["step_gf"])==size]
                counts=[int(r["within"]) for r in group]
                self.assertEqual(sorted(counts),counts)
                self.assertEqual(counts[-1]+int(group[0]["other_failures"]),24)
                self.assertEqual(group[-1]["band_gf"],"")
                if size==1.:
                    self.assertEqual([counts[i] for i in (3,5,-1)],{
                        "locked":[2,4,24],"search":[19,24,24],"live":[13,20,23]}[method])
                for r in group:
                    self.assertAlmostEqual(float(r["pair_USD"])*float(r["cases_per_1000"]),
                                           1000*int(r["within"]),delta=.002)

    def test_tolerance_cannot_rescue_a_drop(self):
        p=dict(command_gf="1",step="1",paired_error_gf=".1",true_error_gf=".13",
               legal="1",valid="1",held="1",complete="1",absolute_gf=".2")
        n=p|dict(command_gf="-1")
        f=p|dict(command_gf="0")
        self.assertEqual(g.score(n,p,f,1.),.2)
        self.assertIsNone(g.score(n,p|dict(held="0",complete="0"),f,1.))
        self.assertIsNone(g.score(n,p|dict(paired_error_gf="1",step="0",complete="0"),f,1.))
        self.assertIsNone(g.score(n|dict(complete="0"),p,f|dict(legal="0"),1.))
        with self.assertRaises(Mismatch):g.score(n,p|dict(paired_error_gf="1"),f,1.)
        with self.assertRaises(Mismatch):g.score(p,n,f,1.)
