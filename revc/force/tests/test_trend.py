"""Test gain/offset confusion separately from real fingertip outcomes."""
from pathlib import Path
import unittest
import numpy as np
from revc.held import Mismatch,digest
from .. import coil_drift as d,trend_trial as active
from .test_ruler import receipt,rows,signal_check


class Drift(unittest.TestCase):
    def test_causality_and_motion_scale(self):
        k=np.arange(4800)
        for slope in (-.04,-.023,0.,.010,.04):
            a=10.+slope*k
            fixed=d.adjust(a,1600,4700)
            self.assertLess(np.ptp(fixed),1.e-8)
            b=a.copy()
            b[2700:]+=6.35
            signal=d.adjust(b,1600,4700)
            np.testing.assert_array_equal(fixed[:1100],signal[:1100])
            self.assertAlmostEqual(signal[1200]-fixed[1200],6.35,places=7)
            self.assertEqual(d.screen(signal,1600)[0],2710)
        with self.assertRaises(Mismatch):d.adjust(b,40,len(k))
        trials=list(d.slow())
        self.assertEqual(len(trials),160)
        self.assertTrue(all(q["corrected"]<0 for q in trials if q["um_s"]<=200))
        self.assertTrue(all(q["corrected"]>4100 for q in trials if q["um_s"]>=1000))
        self.assertTrue(any(x["missing_um"]>20. and x["corrected"]<0 for x in trials))

    def test_history(self):
        self.assertEqual(receipt("coil_drift"),d.source())
        cases=rows("coil_drift")
        orig=rows("coil_review")
        self.assertEqual(len(cases),len(orig)*5)
        self.assertEqual(len(rows("coil_slow")),160)
        for a,b in zip(orig,cases[0::5],strict=True):
            self.assertEqual(a["case"],b["case"])
            self.assertEqual(a["first"],b["fixed"])
            self.assertEqual(a["earlier"],b["new_fixed"])
        for a,b in zip(orig,cases[2::5],strict=True):
            self.assertEqual(float(b["drift_mV_s"]),2.)
            self.assertEqual(a["offset"],b["new_fixed"])
        for x in cases:
            for k in ("fixed","corrected"):
                prev,t=int(x["previous"]),int(x[k])
                self.assertEqual(x["new_"+k]=="1",t>=0 and (prev<0 or t<prev))
            if x["margin_ms"]:
                self.assertGreaterEqual(int(x["over"]),0)
                self.assertAlmostEqual(float(x["margin_ms"]),.05*(int(x["over"])-int(x["corrected"])))
        self.assertEqual(sum(x["accepted"]=="1" and x["offset"]=="1" for x in orig),144)

    def test_closed_loop(self):
        src=signal_check(self,active.cases(),"trend",26)
        self.assertEqual(src["trend"],digest(active.HEADER))
        self.assertEqual(src["drift"],digest(Path(d.__file__)))
        self.assertEqual(src["trial"],digest(Path(active.__file__)))
        for t in rows("trend"):
            veto=int(t["trip"])
            self.assertEqual(bool(int(t["mask"]) & d.m.CODE),0<=veto==int(t["active_vote"]))
            self.assertEqual(int(t["before_limit"]),int(float(t["peak_gf"])<=.0375))
            self.assertEqual(int(t["before_limit"]),int(float(t["above_ms"])==0.))
            if t["after_ms"]:self.assertAlmostEqual(float(t["after_ms"]),.05*(veto-int(t["injection"])))

    def test_moving_counterexamples(self):
        by_id={(int(x["device"]),x["group"]):x for x in rows("trend")}
        ordinary=by_id[0,"down_bad"]
        late=by_id[0,"larger_down"]
        self.assertEqual(ordinary["before_limit"],"1")
        self.assertEqual(late["before_limit"],"0")
        self.assertGreater(float(late["above_ms"]),0.)
        self.assertGreater(float(late["peak_gf"]),.0375)
        self.assertGreater(float(by_id[0,"fixed_down_bad"]["peak_gf"]),.0375)
        self.assertLess(float(by_id[0,"larger_up"]["after_ms"]),0.)
        for device in (0,24,33):
            for direction in ("up","down"):
                self.assertEqual(by_id[device,direction]["accepted"],"1")
                movement=by_id[device,direction+"_bad"]
                self.assertEqual(movement["accepted"],"0")
                self.assertGreater(float(movement["after_ms"]),0.)
                self.assertEqual(movement["before_limit"],"1")
