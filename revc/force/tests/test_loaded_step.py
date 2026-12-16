"""A convincing average cannot substitute for measured changes on both faces."""
import unittest
import numpy as np

from .. import loaded_step as e,GF
from revc.held import Mismatch
from .test_ruler import rows,receipt


class Signed(unittest.TestCase):
    def test_detect_drift_and_excess_ripple(self):
        x=4.5/GF
        for amount in (-1.,-.025,.025,1.):
            base=np.full((2,8900),x)
            reference=base.copy()
            y=base.copy()
            y[:,900:4900]+=amount
            t=e.evaluate(y,y,reference,amount)
            self.assertLess(t["true_error_gf"],1.e-9)
            self.assertEqual(t["strict_ripple"],1)
            self.assertEqual(t["settled_ms"],0.)
            # A correct-looking plateau reproducible without the pulse.
            reference[0,900:4900]+=amount
            check=e.evaluate(y,y,reference,amount)
            self.assertGreater(check["paired_error_gf"],.9*abs(amount))
            self.assertEqual(check["settled_ms"],200.)
            # The average can be exact while each 50 us value is wrong.
            w=y.copy()
            w[1,900:4900]+=np.tile([.4,-.4],2000)
            val=e.evaluate(w,y,base,amount)
            self.assertEqual(val["strict_ripple"],0)
            self.assertGreater(val["absolute_gf"],.39)
            self.assertLess(val["true_error_gf"],1.e-9)
            self.assertLess(val["paired_error_gf"],1.e-9)
            self.assertEqual(val["settled_ms"],200.)
            # A noisy instrument need not establish a change on the load.
            zero=e.evaluate(base,y,base,amount)
            self.assertGreater(zero["true_error_gf"],abs(amount)/2.)
            self.assertLess(zero["indicated_error_gf"],1.e-9)
            with self.assertRaises(Mismatch):e.evaluate(base,y,base+.2,amount)
        with self.assertRaises(Mismatch):e.evaluate(base[0],base,base,1.)

    def test_lifts_and_references(self):
        prior=e.index()
        meta=receipt("loaded_step")
        items=meta.pop("items")
        data=rows("loaded_step")
        self.assertEqual(meta,e.source())
        self.assertEqual(len(items),len(data))
        j=0
        for part,grid,laws,magnitudes in e.panels():
            for law in laws:
                uid=part.seed,part.i,grid,law
                ref=prior[uid][1]["signals"]
                prior_fields=items[j]["before"]
                clean=data[j]["legal"]=="1"
                for delta in [0.]+[x for d in magnitudes for x in (d,-d)]:
                    row=data[j]
                    log=items[j]
                    self.assertEqual((int(row["seed"]),int(row["index"]),int(row["refine"]),row["law"]),uid)
                    self.assertEqual(float(row["command_gf"]),delta)
                    self.assertEqual(log["before"],prior_fields)
                    self.assertEqual(len(log["series"]),5)
                    j+=1
                    if delta==1.:self.assertEqual(log["series"],ref[::2])
                    if not delta:
                        self.assertEqual(log["series"],ref[1::2])
                        self.assertEqual(row["complete"],"")
                        self.assertEqual(float(row["paired_error_gf"]),0.)
                        continue
                    good=lambda k:row[k]=="1"
                    mean=max(abs(float(row[k])-delta) for k in ("up_l_gf","down_l_gf","up_r_gf","down_r_gf"))
                    self.assertAlmostEqual(mean,float(row["true_error_gf"]),8)
                    self.assertEqual(good("observed"),mean<=abs(delta)*.25)
                    self.assertEqual(good("causal"),float(row["paired_error_gf"])<=abs(delta)*.25)
                    self.assertEqual(good("step"),all(good(k) for k in ("causal","valid","observed")))
                    ok=clean and all(good(k) for k in ("held","step","legal"))
                    self.assertEqual(good("complete"),ok and float(row["absolute_gf"])<=.25)
                    self.assertEqual(good("relative"),good("complete") and float(row["absolute_gf"])<=.25*abs(delta))
        self.assertEqual(j,len(items))
