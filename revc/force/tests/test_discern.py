"""A single confident average can hide two wrong contacts."""
from pathlib import Path
import unittest
import numpy as np

from .. import EVIDENCE,discern as m
from revc.held import digest,Mismatch
from .test_ruler import rows,receipt


class Triplets(unittest.TestCase):
    def test_unknown_sign(self):
        def make(left,right):
            return dict(delivered_l_late=left,delivered_r_late=right)
        q=[[make(x,x) for i in range(24)] for x in (-.1,0.,.1)]
        a=m.challenge(q,.1,"delivered","late")
        self.assertEqual((a["triplets"],a["false"],a["wrong"]),(24,0,0))
        self.assertEqual(a["independent_10mgf"],24)
        self.assertEqual(a["independent_25mgf"],0)
        self.assertAlmostEqual(a["margin_gf"],.025)
        q[1][0]=make(-.06,.06)
        q[0][1]=make(.1,-.3)
        q[2][2]=make(.05,.15)
        b=m.challenge(q,.1,"delivered","late")
        self.assertEqual((b["triplets"],b["mean_triplets"],b["false"],b["wrong"]),(21,24,1,1))
        self.assertAlmostEqual(b["margin_gf"],-.075)
        with self.assertRaises(Mismatch):m.categorize(np.array([0.,np.nan]),.05)
        with self.assertRaises(Mismatch):m.challenge(q[:-1],.1,"delivered","late")

    def test_qualified_complete_both_ways(self):
        plan=receipt("discern")
        self.assertEqual(plan["source"],digest(Path(m.__file__)))
        for key,v in (("steps","loaded_step.csv"),("receipt","loaded_step.json")):
            self.assertEqual(plan[key],digest(EVIDENCE/v))
        data=rows("loaded_step")
        summary=rows("loaded_summary")
        timing=rows("discern")
        self.assertEqual(len(summary),18)
        self.assertEqual(len(timing),180)
        for r in summary:
            subset=[q for q in data if q["refine"]=="1" and q["law"]==r["name"]
                     and abs(float(q["command_gf"]))==float(r["step_gf"])]
            self.assertEqual(len(subset),48)
            for key in ("complete","observed","step","causal","held","relative"):
                good=[(q["seed"],q["index"]) for q in subset if q[key]=="1"]
                self.assertEqual(int(r[key]),sum(good.count(k)==2 for k in set(good)))
            self.assertLessEqual(int(r["relative"]),int(r["complete"]))
            self.assertLessEqual(int(r["complete"]),int(r["step"]))
        for r in timing:
            self.assertLessEqual(int(r["triplets"]),min(int(r[k]) for k in ("positive","negative")))
            self.assertLessEqual(int(r["triplets"])+int(r["false"]),24)
            self.assertLessEqual(int(r["independent_25mgf"]),int(r["independent_10mgf"]))
            self.assertLessEqual(int(r["independent_10mgf"]),int(r["triplets"]))
