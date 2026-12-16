"""Slower travel and more squeeze change different parts of a lift."""
import unittest
import numpy as np
from .test_ruler import rows,receipt
from .test_turning import data_check
from .. import shift_check as c


class Regrip(unittest.TestCase):
    def test_limited_request(self):
        t=np.arange(-1.,1.,1./c.FS)
        v=c.transfer(t)
        self.assertTrue(np.all(v[t<.44]==.25))
        self.assertTrue(np.all(v[t>.59]==0.))
        self.assertAlmostEqual(c.transfer(.515),.125)
        self.assertLessEqual(max(np.diff(v)),1.e-14)
        self.assertTrue(max(abs(np.diff(v)))*c.FS<3.126)

    def test_weight_shift_and_transfer(self):
        proof=receipt("shift_check")
        items=proof.pop("items")
        self.assertEqual(proof,c.source())
        series=rows("shift_check")
        control=c.references()
        self.assertEqual((len(series),len(items)),(39,39))
        same=None
        for row,trial,(i,grid,method) in zip(series,items,c.shapes(),strict=True):
            self.assertEqual((i,grid,method),(int(row["index"]),int(row["refine"]),row["method"]))
            data_check(self,row)
            if method=="extra":same=trial
            if method=="return":
                self.assertEqual(same["approach"],trial["approach"])
                self.assertNotEqual(same["series"],trial["series"])
            self.assertEqual(float(row["level_N"]),4.75 if method=="extra" else 4.5)
            self.assertEqual(float(row["early_N"]),4.75 if method in ("return","extra") else 4.5)
            self.assertEqual(float(row["delay_ms"]),460. if method=="slow" else 0.)
            self.assertEqual(float(row["unlock_ms"]),700. if method=="slow" else 380.)
            self.assertEqual(float(row["shift_mm"]),-1.)
            self.assertEqual(len(trial["series"]),10)
            if grid in (1,4) and method in ("same","extra"):
                self.assertEqual(trial["series"],control[i,grid,float(row["level_N"])])
            if row["complete"]=="1":
                self.assertTrue(all(row[col]=="1" for col in ("held","step","ok",
                    "powered","scan","domain")))
                self.assertLessEqual(float(row["individual_gf"]),.25)
