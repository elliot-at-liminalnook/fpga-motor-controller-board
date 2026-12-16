"""Analytical comparisons, inventory and failures that an impact score must keep."""
import csv
import json
import math
import unittest
from pathlib import Path

import numpy as np

from revc.held import Mismatch,digest,data_hash
from .. import EVIDENCE
from .. import wrist_stage as stage,wrist_limit as limit,wrist_grid as grid


def rows(label):
    with (EVIDENCE/(label+".csv")).open() as inp:
        return list(csv.DictReader(inp))


class TestFirstImpact(unittest.TestCase):
    def test_spring_limit(self):
        m,k,v=.016,18000.,.69
        peak,at,stop,d=limit.incoming(m,k,0.,v)
        self.assertAlmostEqual(peak,k*d,9)
        self.assertAlmostEqual(m*v*v,k*d*d,12)
        self.assertAlmostEqual(stop,math.pi*.5*math.sqrt(m/k),12)
        self.assertAlmostEqual(at,stop,9)

    def test_peak_switch(self):
        # Detect the damping floor above, at and below the transition.
        for m in (.003,.020,1.):
            for k in (1000.,70000.):
                for factor in (.13,.995,1.,1.01,2.,3.):
                    c=math.sqrt(m*k)*factor
                    a,t=limit.linear(m,k,c,.187)
                    b,s,stop,_=limit.incoming(m,k,c,.187)
                    self.assertLess(abs(a-b),1.e-7)
                    self.assertLess(abs(s-t),1.e-7)
                    self.assertLess(t,stop)
                    if factor>=1.:
                        self.assertEqual(a,c*.187)
                        self.assertEqual(t,0.)
                    else:
                        self.assertGreater(a,c*.187)
                        self.assertGreater(t,0.)

    def test_smoothing_is_not_a_bound(self):
        a=limit.incoming(.01,25000.,18.,.709)
        b=limit.incoming(.01,25000.,18.,.709,.0001)
        c=limit.incoming(.01,25000.,18.,.709,.002)
        self.assertGreater(b[0],a[0])
        self.assertLess(c[0],a[0])
        self.assertGreater(c[1],b[1])

    def test_no_negative_damper_or_mass(self):
        for fn in (limit.linear,limit.incoming):
            for args in [(0,1,1,1),(1,1,-2,1),(1,-1,2,1),(1,1,1,0)]:
                with self.assertRaises(Mismatch):fn(*args)


class TestWrist(unittest.TestCase):
    def test_payload_budget(self):
        reference=stage.effective(stage.make("fast",stage.LOCKED,load=0.).spec)
        self.assertGreater(reference[0],reference[1])
        for m in (.025,.05,.25):
            r=stage.effective(stage.make("fast",stage.YIELD,load=m).spec)
            np.testing.assert_allclose(np.subtract(r,reference),[m,m],rtol=0.,atol=1.e-12)
        with self.assertRaises(Mismatch):stage.make("fast",stage.HEAVY,load=.025).line()

    def test_evidence_matches_fixtures(self):
        for title,fn,n in (("wrist_stage",stage.cases,52),("wrist_grid",grid.panel,101),
                           ("wrist_skins",grid.skins,48)):
            report=json.loads((EVIDENCE/(title+".json")).read_text())
            self.assertEqual(report["source"],digest(Path(stage.__file__)))
            self.assertEqual(report["fixture"]["plant/cushion.hpp"],digest(stage.STAGE))
            self.assertEqual(len(report["runs"]),n)
            for (g,t),entry,r in zip(fn(),report["runs"],rows(title),strict=True):
                self.assertEqual(entry["line"],data_hash(t.line().encode()))
                self.assertEqual(g,r["group"])
                self.assertEqual(t.label,r["label"])
                self.assertEqual(int(r["angle_limit"]),2548)
                self.assertEqual(r["active"]=="1",r["trip"]=="-1")
                self.assertLess(float(r["inventory_nJ"]),20.)
                self.assertLess(float(r["spring_error_nJ"]),1.)
                self.assertLess(float(r["impulse_nNs"]),10.)

    def test_strike_and_rebound(self):
        a=rows("wrist_stage")
        self.assertEqual(sum(int(i["repeated"]) for i in a),15680)
        self.assertGreater(float(a[5]["bottom_mm"]),.1)
        self.assertGreater(float(a[5]["peak_N"]),4*float(a[6]["peak_N"]))
        self.assertEqual(float(a[6]["bottom_mm"]),0.)
        self.assertGreater(float(a[5]["peak_N"]),float(a[5]["measured_N"]))
        self.assertGreater(float(a[26]["final_N"]),1.)
        self.assertEqual(a[26]["H_code"],"33280")
        self.assertEqual(a[26]["active"],"0")
        for i,j in ((29,31),(34,36)):
            self.assertEqual(a[i]["trip"],a[j]["trip"])
            self.assertEqual(a[j]["trip"],"-1")
            self.assertGreater(float(a[i]["peak_N"]),4.*float(a[j]["peak_N"]))
            self.assertGreater(float(a[j]["clear_mm"]),.4)

    def test_rigid_wrist_is_not_a_free_particle(self):
        a=rows("wrist_difference")
        self.assertEqual(len(a),48)
        self.assertLess(abs(float(a[6]["difference_N"])),.001)
        self.assertGreater(abs(float(a[24]["difference_N"])),25.)
        self.assertEqual(float(a[6]["observed_ms"]),0.)

    def test_motion_at_unknown_heights(self):
        a=rows("wrist_grid")
        self.assertEqual(sum(i["trip"]!="-1" for i in a[:5]),4)
        for i in a[20:25]:
            self.assertEqual(i["trip"],"-1")
            self.assertGreater(float(i["clear_mm"]),.3)
            self.assertLess(float(i["peak_motion_mm"]),4.)
        delayed=[i for i in a if i["group"]=="firm_delayed"][0]
        self.assertGreaterEqual(float(delayed["lag_ms"]),4.)


if __name__=="__main__":unittest.main()
