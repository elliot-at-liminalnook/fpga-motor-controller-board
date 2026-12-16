"""Check all original and learned signed starts on the additional fixtures."""
import unittest
import numpy as np

from .test_ruler import receipt,rows
from .. import new_fingers as n


class FreshStart(unittest.TestCase):
    def test_held_fingers(self):
        result=receipt("new_fingers")
        cases=result.pop("episodes")
        old=result.pop("reference")
        build=result.pop("build")
        self.assertEqual(result,n.source())
        self.assertEqual(old["bench"],build["bench"])
        self.assertNotEqual(n.SEED,n.m.SEED)
        self.assertNotEqual(n.NOISE,n.m.REPLAY)
        self.assertEqual(len(cases),14)
        keys=set()
        for trial,(i,g) in zip(cases,n.CASES,strict=True):
            self.assertEqual((trial["i"],trial["grid"]),(i,g))
            self.assertEqual([x["trip"] for x in trial["attacks"]],[-1,60])
            for q,record in trial["items"]:
                if q["round"] not in (-1,n.m.ROUNDS):continue
                key=(i,g,q["round"],q["scale"],q["sign"])
                self.assertNotIn(key,keys)
                keys.add(key)
                self.assertEqual(q["seed"],n.SEED)
                self.assertEqual(len(record["series"]),64)
        for row in rows("new_fingers"):
            keys.remove(tuple(float(row[k]) for k in ("i","refine","round","scale","sign")))
            self.assertTrue(1<=int(row["period"])<=37)
            self.assertEqual(int(row["missed"])>0,float(row["worst_gf"])>.25)
            self.assertEqual(row["entire"]=="1",row["reached"]=="1" and int(row["missed"])==0)
            self.assertTrue(float(row["first_gf"])<=float(row["worst_gf"]))
            self.assertTrue(float(row["late_gf"])<=float(row["worst_gf"]))
            self.assertTrue(np.isfinite(float(row["before_peak_gf"])))
        self.assertFalse(keys)
