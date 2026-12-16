"""The tilting contact reduces to the original axial model on centre."""
import math
from dataclasses import replace
import unittest
import numpy as np

from .. import rolling as r,roll_panel as p,GF
from revc.held import Mismatch


class Rolling(unittest.TestCase):
    def test_centre(self):
        t,k,base,_=p.make(2)
        inputs=r.s.frames(t.head,r.s.step_script(begin=.04,seek=.49,hold=.08,end=.07))
        pad=replace(base,start=0.,finish=0.)
        for read,fn in (("bridge",r.o.single),("edge",r.f.use)):
            y=r.use(inputs,r.signature(t,k,pad,read),48)
            old=fn(t,inputs)
            for name in r.s.READ:np.testing.assert_array_equal(y[name],old[name])
            self.assertFalse(any(y["pitch"]))
            self.assertFalse(any(y["shift_work"]))

    def test_bending_moment(self):
        # At rest, the guide and two soft springs must oppose
        # a contact force acting 2 mm from centre. Use a stationary
        # force, no ADC noise, and leave time for the transient to end.
        t=r.f.convert(r.f.a.settle(example=r.s.Head(level=.0004)),
                      r.f.Optical())
        t=replace(t,head=replace(t.head,level=.00035,noise=0.,pitch=0.,i_pitch=0.,v_step=0.))
        target=np.repeat([0.,GF],[800,7200])
        u=r.s.frames(t.head,target)
        for x in (-.002,.002):
            pad=r.Pad(start=x,finish=x)
            y=r.use(u,r.signature(t,r.f.Optical(),pad,"bridge"),48)
            r.inventory(t.head,pad,y)
            self.assertFalse(any(y["heavy"]))
            z=np.mean(y["pitch"][-400:])
            force=np.mean(y["force"][-400:])
            # A quiet bridge still has a discrete 24-bit converter.
            lsb=5.e6/128./2.**23/t.head.sensitivity
            self.assertLess(abs(force-GF),.5*lsb)
            spring=t.head.skin*pad.radius**2*math.sin(z)*math.cos(z)
            self.assertAlmostEqual(x*force*math.cos(z),spring+pad.guide*z,10)
            self.assertLess(abs(force-t.head.skin*np.mean(y["head"][-400:]-y["face"][-400:])),
                            1.e-6)

    def test_validation(self):
        t,k,pad,_=p.make(2)
        a=r.s.frames(t.head,np.zeros(10))
        with self.assertRaises(Mismatch):r.signature(t,k,pad,"combined")
        for kw in (dict(guide=-.1),dict(radius=-.003),dict(width=0.),dict(inertia=0.)):
            with self.assertRaises(Mismatch):
                r.use(a,r.signature(t,k,replace(pad,**kw),"both"),48)

    def test_energy_includes_moving_support(self):
        t,k,pad,_=p.make(2)
        target=r.s.step_script(begin=.04,seek=.49,hold=.08,end=.07)
        a=r.s.frames(t.head,target)
        y=r.use(a,r.signature(t,k,pad,"both"),48)
        row=r.score(t,pad,y,"both")
        self.assertLess(row["balance_uJ"],.2)
        self.assertGreater(np.max(abs(y["shift_work"])),1.e-8)
        with self.assertRaises(Mismatch):
            r.inventory(t.head,pad,y|dict(nose=y["face"]))
        with self.assertRaises(Mismatch):
            r.inventory(t.head,pad,y|dict(angle_impulse=-y["angle_impulse"]))


class Credibility(unittest.TestCase):
    def test_record_and_signs(self):
        from pathlib import Path
        import json
        from .. import EVIDENCE,roll_check as check
        from revc.held import digest
        from .test_wrist_stage import rows
        meta=json.loads((EVIDENCE/"roll_panel.json").read_text())
        self.assertEqual(digest(Path(p.__file__)),meta["experiments"])
        self.assertEqual(digest(Path(r.__file__)),meta["frame"])
        data=rows("roll_panel")
        self.assertEqual(len(data),996)
        self.assertEqual(len(meta["cases"]),len(data))
        for k in ("pitch.hpp","difference.hpp"):
            key=next(x for x in meta["build"]["sources"] if x.endswith("/"+k))
            self.assertEqual(digest(r.s.HD/k),meta["build"]["sources"][key])
        col=rows("roll_check")
        audit=json.loads((EVIDENCE/"roll_check.json").read_text())
        self.assertEqual(digest(Path(check.__file__)),audit["source"])
        self.assertEqual(len(col),8)
        for row in col:
            self.assertLess(float(row["peak_delta_gf"]),.012)
            self.assertLess(float(row["relative_impulse"]),.001)
            self.assertLess(abs(float(row["work_error_pJ"])),6.)
            self.assertLess(float(row["travel_nm"]),2.)

    def test_physical_failures_stay_visible(self):
        from .test_wrist_stage import rows
        trial=rows("roll_panel")
        for group,n in (("middle",[53,53,53]),("side",[53,8,13]),("rolling",[46,0,11]),
                        ("stiff",[53,0,53]),("fast",[37,0,42])):
            for read,number in zip(r.CASES,n,strict=True):
                sample=[a for a in trial if a["group"]==group and a["status"]==read and
                        a["law"]=="smooth"]
                self.assertEqual(len(sample),53)
                self.assertEqual(sum(int(a["calibrated_pass"]) for a in sample),number)
        for x in trial:
            if int(x["extrapolated"]):self.assertEqual(x["calibrated_pass"],"0")
            if x["law"]=="abrupt":self.assertEqual(x["all_tests"],"0")

    def test_refinement(self):
        from .test_wrist_stage import rows
        trial=rows("roll_panel")
        for group in ("rolling","fast"):
            def part(name):
                return {a["device"]:a for a in trial if a["group"]==name and a["status"]=="both"}
            centre=part(group)
            for n in (24,96,192):
                cross=part(group+str(n))
                self.assertEqual(len(cross),6)
                for i,x in cross.items():
                    for k in ("all_tests","calibrated_pass","extrapolated"):
                        self.assertEqual(x[k],centre[i][k])
                    for k,tol in (("peak_gf",.01),("step_error_gf",.001),("windows_gf",.001)):
                        self.assertLess(abs(float(x[k])-float(centre[i][k])),tol)
