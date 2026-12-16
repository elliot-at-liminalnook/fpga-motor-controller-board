"""Challenge the surface calibration, shifted loads and unstable actuator."""
import unittest
from pathlib import Path
import numpy as np
from .. import flow_gain as g,offcentre as load
from ...held import Mismatch,digest
from .test_ruler import rows,receipt
from .test_turning import data_check


class Surfaces(unittest.TestCase):
    def test_invert_scan(self):
        # Keep both coordinates in metres and a 125 Hz clock.
        time=np.arange(0,20400,160)
        end=18000
        middle=end-7600
        origin=np.array([5.e-6,-2.e-6])
        motion=-.003*((time>=middle-1000)&(time<middle))
        pair=origin[:,None]+np.array([1.12,.887])[:,None]*motion
        k,b=g.factors(time,pair,end,True,True)
        np.testing.assert_allclose(k,1./np.array([1.12,.887]),atol=1.e-10)
        np.testing.assert_allclose(b,origin,atol=1.e-12)
        pair[:,time>=end]=.5
        self.assertTrue(np.array_equal(g.factors(time,pair,end,True,False)[0],k))
        for x in (pair*0.,-pair,3.*pair):
            with self.assertRaises(Mismatch):g.factors(time,x,end,True,True)
        with self.assertRaises(Mismatch):g.factors(time[::4],pair[:,::4],end,True,True)
        self.assertTrue(np.array_equal(g.factors(time,pair*0.,end,False,False)[0],np.ones(2)))

    def test_new_and_matched(self):
        proof=receipt("flow_gain")
        self.assertEqual(proof["algorithm"],digest(g.HEADER))
        self.assertEqual(proof["script"],digest(Path(g.__file__)))
        self.assertEqual(proof["level"],g.s.sources())
        saved=rows("flow_gain")
        raw=g.bases()
        paired=iter(zip(saved,proof["items"],strict=True))
        self.assertEqual(len(saved),216)
        for article,novel,shift in g.articles():
            old=None
            for name,(label,late,enabled,zero) in g.recipes(novel).items():
                row,log=next(paired)
                data_check(self,row)
                if old is None:old=log["before"]
                self.assertEqual(log["before"],old)
                self.assertAlmostEqual(float(row["shift_mm"]),shift*1.e3,8)
                self.assertEqual(int(row["unseen"]),int(novel))
                self.assertEqual(row["policy"],name)
                self.assertEqual(int(row["seed"]),article.seed)
                self.assertEqual(int(row["index"]),article.i)
                self.assertEqual(int(row["enabled"]),enabled)
                if not novel and not enabled:
                    self.assertEqual(log["signals"],raw[article.seed,article.i,label][1]["signals"])
                if enabled:
                    for side in ("l","r"):
                        residual=float(row["ratio_"+side])*float(row["gain_"+side])-1.
                        self.assertLess(abs(residual),.01)
                if not zero:self.assertEqual(float(row["origin_r_um"]),0.)
                self.assertEqual(len(log["signals"]),10)
        self.assertEqual(next(paired,None),None)

    def test_earlier_motion(self):
        proof=receipt("offcentre")
        traces=proof.pop("items")
        self.assertEqual(proof,load.source())
        table=rows("offcentre")
        self.assertEqual(len(table),36)
        for j,(row,proof) in enumerate(zip(table,traces,strict=True)):
            data_check(self,row)
            self.assertEqual(row["law"],load.PAIR[j%2])
            self.assertEqual(traces[j-j%2]["before"],proof["before"])
            if row["first_ms"]:
                self.assertAlmostEqual(float(row["first_ms"])+float(row["from_loss_ms"]),380.)
                self.assertGreaterEqual(float(row["slip_um"]),100.)
                self.assertEqual(row["held"],"0")
            if row["held"]=="1":
                self.assertLess(float(row["pre_um"]),100.)
                self.assertLess(float(row["post_um"]),100.)
