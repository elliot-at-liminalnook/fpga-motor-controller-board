"""A second short hold must not accidentally renew a missing grant."""
import json
from pathlib import Path
import unittest
import numpy as np

from revc.held import digest,data_hash,Mismatch
from .. import EVIDENCE,GF,appointment as a,wait_for_touch as w
from .test_wrist_stage import rows


class WaitForTouch(unittest.TestCase):
    def test_limits(self):
        for kw in (dict(duration=400.),dict(duration=800.),dict(key=1837),
                   dict(key=0),dict(depth=24.),dict(depth=-1.)):
            with self.assertRaises(Mismatch):a.settle(**kw).line()
        t=a.settle()
        self.assertEqual(t.contract()[2],800)
        self.assertEqual(t.frames,14000)
        self.assertEqual(t.park,4320)
        self.assertAlmostEqual(t.regulator.clear,-.00240)

    def test_missing_contact(self):
        t=a.settle()
        j=np.arange(t.frames)
        goal,_=t.path()
        change=t.segments[0][0]+t.segments[1][0]
        # A plausible number before physical acquisition cannot grant a step.
        z=dict(estimate=np.ones_like(j)*GF,arrived=np.full_like(j,-1),trip=np.full_like(j,-1),
               mode=np.full_like(j,1),filtered=np.zeros_like(j,dtype=float),target=goal)
        with self.assertRaises(Mismatch):a.prove(t,z)
        goal[change:]=-1.
        self.assertEqual(a.prove(t,z)[0],-1)

    def test_steady_sample(self):
        t=a.settle()
        goal,_=t.path()
        j=np.arange(t.frames)
        contact=7783
        changed=contact+t.minimum+1
        z=dict(estimate=np.ones_like(j)*GF,arrived=np.where(j>=contact,contact,-1),
               mode=np.where(j>=contact,2,1),trip=np.full_like(j,-1),filtered=np.zeros_like(j,dtype=float))
        d=t.segments[2][0]
        goal[changed:changed+d]=1.25*GF
        goal[changed+d:changed+2*d]=GF
        goal[changed+2*d:]=-1.
        z["target"]=goal
        self.assertEqual(a.prove(t,z)[0],changed)
        for key,v in (("filtered",.010),("trip",contact),("estimate",1.12*GF)):
            data=z|{key:z[key].copy()}
            data[key][changed-1]=v
            with self.assertRaises(Mismatch):a.prove(t,data)

    def test_inputs(self):
        for name,group in w.batches().items():self.inspect(name,group)

    def inspect(self,name,group):
        meta=json.loads((EVIDENCE/(name+".json")).read_text())
        for k,v in w.source(None).items():self.assertEqual(meta[k],v)
        self.assertEqual(meta["model"],digest(Path(a.c.__file__)))
        for (key,t),item,r in zip(group,meta["cases"],rows(name),strict=True):
            self.assertEqual(item["stimulus"],data_hash(t.line().encode()))
            self.assertEqual(key,r["group"])
            if int(r["raise_frame"])<0:
                self.assertEqual(r["lifted"],"0")
            elif t.quiet:
                self.assertGreater(int(r["raise_frame"]),int(r["arrived"])+t.minimum)
                self.assertLess(int(r["raise_frame"]),int(r["advance"]))

    def test_grant(self):
        data=rows("touch_boundary")
        self.assertEqual(len(data),14)
        self.assertEqual([r["lifted"] for r in data[:2]],["1","1"])
        for r,border in zip(data[2:],[8000]*10+[10000,7980],strict=True):
            self.assertEqual(int(r["arm_off"]),border)
            self.assertEqual(int(r["trip"]),border+2)
            self.assertEqual(int(r["live_second"]),0)
            self.assertEqual(int(r["lifted"]),0)
            if border<=8000:self.assertLess(float(r["max_gf"]),.32)
        self.assertEqual([int(r["low_frame"]) for r in data[2:5]],[2,2,2])

    def test_closing_distance(self):
        data=rows("touch_trigger")
        self.assertEqual(len(data),20)
        for left,right in zip(data[::2],data[1::2],strict=True):
            self.assertEqual(left["wall_mm"],right["wall_mm"])
            self.assertEqual(left["grant_ms"],right["grant_ms"])
            if float(left["wall_mm"])<=.30:
                self.assertEqual(left["arrived"],right["arrived"])
            if float(left["wall_mm"])>=.45:
                self.assertEqual((right["raise_frame"],right["lifted"]),("-1","0"))
                self.assertEqual(float(right["open_at_ms"]),512.)
        self.assertEqual(sum(int(x["lifted"]) for x in data[::2]),2)
        self.assertEqual(sum(int(x["lifted"]) for x in data[1::2]),6)
        self.assertGreater(float(data[4]["up_gf"]),.62)
        self.assertLess(float(data[5]["up_gf"]),.28)

    def test_premature_switch(self):
        changes=rows("touch_spread")
        bad=changes[5]
        self.assertEqual(bad["wrong_start"],"1")
        self.assertGreater(float(bad["peak_gf"]),3.)
        self.assertEqual((bad["complete"],bad["lifted"]),("1","0"))
        self.assertGreater(float(changes[13]["peak_gf"]),5.)
        self.assertEqual(changes[13]["lifted"],"0")

    def test_same_deadline(self):
        from .. import touch_late as late
        trial=rows("touch_late")
        meta=json.loads((EVIDENCE/"touch_late.json").read_text())
        for key,value in late.source(None).items():self.assertEqual(meta[key],value)
        ref=rows("touch_trigger")[1::2]
        for (name,t),report,timer,live in zip(late.cases(),meta["cases"],trial,ref,strict=True):
            self.assertEqual(report["group"],name)
            self.assertEqual(data_hash(t.line().encode()),report["stimulus"])
            self.assertEqual(timer["advance"],live["advance"])
            self.assertEqual(timer["wall_mm"],live["wall_mm"])
            self.assertEqual(timer["raise_frame"],timer["advance"])
            if live["lifted"]=="1":
                self.assertLess(float(live["raise_ms"]),float(timer["raise_ms"]))
                self.assertEqual(timer["arrived"],live["arrived"])
