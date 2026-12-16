"""Compare simulated phototransistors, calibration and independent mechanical outputs."""
from dataclasses import replace
from pathlib import Path
import json
import unittest
import numpy as np
from revc.held import Mismatch,digest,data_hash

from .. import EVIDENCE,GF,shadow as f,shadow_table as h,shadow_trials as q,balance_guide as b
from .test_wrist_stage import rows


class Optics(unittest.TestCase):
    def test_equal_split(self):
        k=f.Light()
        pair=k.steady(k.centre)
        # At the centre both apertures are bisected by one edge.
        self.assertAlmostEqual(pair[0,0],pair[0,1],13)
        self.assertLess(abs(pair[0,0]-.51),.00001)
        x=np.linspace(-.00002,.00030,100)
        a,b0=k.steady(x),replace(k,gain=(.58,.58)).steady(x)
        self.assertTrue(np.all(np.diff(a[:,0])>0.))
        self.assertTrue(np.all(np.diff(a[:,1])<0.))
        self.assertGreater(np.max(abs(f.coordinates(a,False)-f.coordinates(b0,False))),.35)
        np.testing.assert_allclose(f.coordinates(a,True),f.coordinates(b0,True),rtol=0.,atol=1.e-14)
        with self.assertRaises(Mismatch):f.coordinates(np.zeros((2,2)),True)

    def test_map(self):
        k=h.unit(18)
        for both in (False,True):
            table=k.calibrate(both)
            bad=list(table.codes)
            bad[6]=bad[5]
            with self.assertRaises(Mismatch):replace(table,codes=tuple(bad)).fields()
            self.assertEqual(len(table.fields().split()),22)
        with self.assertRaises(Mismatch):
            f.convert(f.a.settle(),replace(k,spring=10.))

    def test_moving_shadow(self):
        # Hold the carriage perfectly still. This compares the two
        # optical integrals before doubling up any dynamic assumptions.
        lens=f.Light(noise=0.,bits=23)
        for shift in (.00006,.00013,.00023):
            k=f.Optical(actual=replace(lens,centre=shift))
            t=f.convert(f.a.settle(load=0.),k,zero=False)
            t=replace(t,head=replace(t.head,bias=0.))
            y=f.use(t,f.s.frames(t.head,np.zeros(40)))
            self.assertEqual(max(abs(y["head"]-y["face"])),0.)
            expected=t.spline.decode(t.model.steady(0.))[0]
            self.assertLess(max(abs(y["indicated"][1:]-expected))/GF,.000002)
            self.assertEqual(y["count"][1],1.)

    def test_corrupt_light(self):
        t=q.equipment(2,"paired_tare")
        t=replace(t,model=replace(t.model,when=.012,jump=0.))
        z=f.use(t,f.s.frames(t.head,np.zeros(360)))
        self.assertEqual(int(z["reason"][-1]),512)
        self.assertGreaterEqual(z["trip"][-1],240)
        self.assertLess(z["trip"][-1],248)
        self.assertTrue(all(z["voltage"][int(z["trip"][-1]):]==0.))

    def test_static_receipt(self):
        meta=json.loads((EVIDENCE/"shadow_static.json").read_text())
        self.assertEqual(meta["reference"],digest(Path(h.__file__)))
        self.assertEqual(meta["optics"],digest(Path(f.__file__)))
        scores={(row["group"],row["read"]):row for row in rows("shadow_static")}
        self.assertEqual(len(scores),36)
        self.assertGreater(float(scores["warm","single_tare"]["step_error_gf_p95"]),.20)
        self.assertLess(float(scores["warm","paired_tare"]["step_error_gf_p95"]),.015)
        self.assertGreater(float(scores["tare","paired_tare"]["unit_gf_p95"]),.20)
        self.assertGreater(float(scores["spring","paired_tare"]["unit_gf_p95"]),.03)


class Identify(unittest.TestCase):
    def test_line(self):
        x=np.repeat([-.00008,-.0013],[400,400])
        y=(.38+133.*x)/2.22
        value,k=b.measurements(x,y,400,800,2.22)
        self.assertAlmostEqual(value,.38,12)
        self.assertAlmostEqual(k,133.,9)
        for pos,cmd in ((x,x*0.),(x,-y),(x*.1,y),(x,y*np.nan)):
            with self.assertRaises(Mismatch):b.measurements(pos,cmd,400,800,2.22)

    def test_fit_without_wall_feedback(self):
        t=q.equipment(1,"paired_tare")
        changed=replace(t,head=replace(t.head,level=t.head.level+.0005))
        left,meta=b.fit(t)
        right,new=b.fit(changed)
        self.assertEqual(meta,new)
        self.assertEqual(left.trim,right.trim)
        self.assertGreater(left.trim,t.trim)
        self.assertEqual(left.regulator,right.regulator)
        self.assertNotEqual(left.head.level,right.head.level)

    def test_gate_rejects_persistent_errors(self):
        y=dict(indicated=np.zeros(800),estimate=np.zeros(800),trip=np.full(800,-1),
               warning=np.zeros(800),count=np.arange(800))
        y["indicated"][550]=.30*GF
        self.assertEqual(b.quiet(y,400,800)["raw_accepted"],0)
        for field,v in (("indicated",.12*GF),("estimate",.30*GF),("trip",25),
                        ("count",3),("warning",1)):
            with self.assertRaises(Mismatch):
                b.quiet(y|{field:np.full(800,v)},400,800)


class Moving(unittest.TestCase):
    def test_equal_uncalibrated_cases(self):
        earlier=rows("shadow_trials")
        fit=rows("balance_guide")
        self.assertEqual(len(earlier),480)
        self.assertEqual(len(fit),576)
        baseline={(v["status"],v["device"]):v for v in earlier}
        for x,y in zip(fit[::2],fit[1::2],strict=True):
            ref=baseline[x["status"],x["device"]]
            for key in ("status","device","k","gap_um","wall","onset_um","drag"):
                self.assertEqual(x[key],y[key])
            for key in ("touch","arrived","up_gf","down_gf","peak_gf","windows_gf",
                        "step_error_gf","all_tests","false_pass","trip"):
                self.assertEqual(ref[key],x[key])
        for name,fields in (("balance_guide",dict(protocol=b,trials=q)),
                            ("shadow_trials",dict(chosen=q,sample=h,generator=f.panel))):
            meta=json.loads((EVIDENCE/(name+".json")).read_text())
            self.assertEqual(len(meta["runs"]),len(rows(name)))
            for key,module in fields.items():self.assertEqual(meta[key],digest(Path(module.__file__)))
            for key,expected in f.sources(None).items():self.assertEqual(meta[key],expected)

    def test_repeatable_failures(self):
        data=rows("balance_guide")
        for tag in ("paired_tare","bridge"):
            smooth=[r for r in data if r["group"]==tag+"_free_smooth"]
            self.assertEqual(sum(int(x["original_gate"]) for x in smooth),70)
            self.assertEqual(sum(int(x["all_tests"]) for x in smooth),80)
            hard=[r for r in data if r["group"]==tag+"_free_abrupt"]
            self.assertEqual(sum(int(x["all_tests"]) for x in hard),3)
        one=[r for r in data if r["group"]=="single_tare_free_smooth"]
        self.assertEqual(sum(int(x["false_pass"]) for x in one),35)
        self.assertGreater(max(float(r["windows_gf"]) for r in one),4.)
