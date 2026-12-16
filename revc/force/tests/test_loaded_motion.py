"""Does the known pulse size leak into the decision? Does a late disturbance change the past?"""
import unittest
import numpy as np
from .test_ruler import rows,receipt
from .. import loaded_motion as m
from ...held import Mismatch


class NewGrips(unittest.TestCase):
    def test_pulse(self):
        disp=max(m.HEIGHTS)*np.r_[0.,0.,m.bump(),0.]
        self.assertAlmostEqual(max(disp),25.e-6)
        self.assertTrue(np.all(disp>=0.))
        self.assertAlmostEqual(disp[-2],0.)
        t=m.DURATION/m.f.FS
        self.assertAlmostEqual(np.max(abs(np.diff(disp,n=2)))*m.f.FS**2,4*np.pi**2*25.e-6/t**2,places=4)
        a=np.zeros((2,8900))
        self.assertEqual(m.single(a,400),0)
        a[1,900:1300]=1.
        self.assertEqual(m.single(a,400),2)
        a[0,900:1300]=1.
        self.assertEqual(m.single(a,400),1)
        self.assertEqual(m.single(-a,400),-1)
        self.assertEqual(m.single(a,4000),0)
        a[1,900:1300]=-1.
        self.assertEqual(m.single(a,400),2)
        with self.assertRaises(Mismatch):m.single(a,0)
        with self.assertRaises(Mismatch):m.single(a[0],400)
        with self.assertRaises(Mismatch):m.single(a+np.nan,400)

    def test_signs_and_matches(self):
        info=receipt("loaded_motion")
        signals=info.pop("items")
        self.assertEqual(info,m.source())
        samples=rows("loaded_motion")
        self.assertEqual(len(samples),216)
        table=iter(zip(samples,signals,strict=True))
        for part in m.f.base.panel(m.SEED):
            old={}
            history=None
            paths=set()
            for height in m.HEIGHTS:
                for amount in m.COMMANDS:
                    row,log=next(table)
                    self.assertEqual(part.seed,int(row["seed"]))
                    self.assertEqual(part.i,int(row["index"]))
                    self.assertEqual(amount,float(row["command_gf"]))
                    self.assertEqual(height*1.e6,float(row["bump_um"]))
                    if history is None:history=log["before"]
                    self.assertEqual(log["before"],history)
                    paths.add(log["path"])
                    if not height:old[amount]=log
                    self.assertEqual(log["pre_motion"],old[amount]["pre_motion"])
                    if not height:
                        self.assertEqual(float(row["bump_peak_gf"]),0.)
                        self.assertEqual(float(row["reader_peak_gf"]),0.)
                    if float(row["bump_peak_gf"])>m.LIMIT:
                        self.assertGreater(float(row["excess_ms"]),0.)
                        self.assertLessEqual(float(row["bump_cross_ms"]),float(row["bump_at_ms"]))
                    for name in ("delivered","indicated"):
                        for j in ("400","900","2400","late"):
                            a,b=(float(row[f"{name}_{side}_{j}"]) for side in ("l","r"))
                            def sign(x):return int(x>m.LIMIT)-int(x<-m.LIMIT)
                            expected=sign(a) if sign(a)==sign(b) else 2
                            self.assertEqual(expected,int(row[f"sign_{name}_{4000 if j=='late' else j}"]))
            self.assertEqual(len(paths),2)
        self.assertIsNone(next(table,None))
