"""Longer correction may help later or simply move the failure."""
import unittest
import numpy as np

from .test_ruler import rows,receipt
from .. import duration as d
from revc.held import digest


class Length(unittest.TestCase):
    def test_identical_beginning_and_taper(self):
        t=np.arange(14800)
        signal=.007+.018*np.cos(np.pi*t/200.)
        x=d.update(np.zeros(d.SPAN),signal,signal*.14)
        ref=d.m.revise(np.zeros(1600),signal,signal*.14)
        np.testing.assert_allclose(x[:800],ref[:800],atol=1.e-13)
        self.assertEqual(x[-1],0.)
        self.assertGreater(abs(x[1599]),.001)

    def test_periodic_errors(self):
        data=receipt("duration")
        episodes=data.pop("series")
        build=data.pop("build")
        self.assertNotEqual(build["opening"],digest(d.m.LAYERS))
        self.assertEqual(data,d.source())
        self.assertEqual(len(episodes),12)
        shorter={(x["i"],x["sign"],x["scale"]):x for x in rows("preview")
                  if x["round"]=="6" and x["refine"]=="1"}
        table=rows("duration")
        self.assertEqual(len(table),72)
        seen=set()
        for row in table:
            key=(row["i"],row["sign"],row["scale"])
            seen.add(key)
            x=np.array([float(row[f"period_{k}"]) for k in range(1,38)])
            self.assertAlmostEqual(x[0],float(row["first_gf"]),places=8)
            self.assertAlmostEqual(np.sqrt(np.mean(x[-4:]**2)),float(row["late_gf"]),places=7)
            self.assertEqual(int(row["entire"]),int(max(x)<=.25))
            self.assertEqual(row["before_peak_gf"],shorter[key]["before_peak_gf"])
            self.assertEqual(row["first_gf"],shorter[key]["first_gf"])
        self.assertEqual(seen,set(shorter))
        for record in episodes:
            self.assertEqual([r["trip"] for r in record["attacks"]],[-1,60])
