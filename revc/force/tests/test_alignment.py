"""Correcting the measurement must not give the controller the answer."""
import unittest
from pathlib import Path
from collections import Counter
import json
import numpy as np

from revc.held import Mismatch,digest
from .. import alignment as a
from ..residual import read
from . import test_caliper as previous


class Alignment(unittest.TestCase):
    def test_additional_measurement_removes_translation(self):
        shift=.003
        center=np.array([-.00013,.00045,-.00021])
        for angles in ((1.5,-1.5),(-1.,2.),(0.,0.),(.5,.5)):
            sig=previous.Caliper.readings(angles,shift,center)
            theta=a.relative_angle(sig,center,shift)
            self.assertAlmostEqual(theta,.5*np.subtract(*angles),11)
            changed=a.relative_angle(sig,center+[0.,6.35e-6,0.],shift)
            self.assertGreater(changed-theta,.12)
        self.assertEqual(a.adjustment(10.,.01),2.01)
        self.assertEqual(a.adjustment(-.236,.01),-.24+.01)
        with self.assertRaises(Mismatch):a.adjustment(np.nan,0.)

    def test_unseen_articles(self):
        base=list(a.panel())
        extra=list(a.panel(a.FRESH))
        self.assertEqual((len(base),len(extra)),(48,12))
        for r in read("take_precision_cases"):
            match,=[q for q in base if (q.i,q.mu,q.level)==
                    (int(r["index"]),float(r["mu"]),float(r["level_N"]))]
            self.assertAlmostEqual(float(r["pad_N_m"]),match.stiffness,delta=.0001)
        self.assertFalse({x.stiffness for x in extra}&{x.stiffness for x in base})

    def test_matched_energy_and_bounds(self):
        runs=read("repeat_pose")
        receipt=json.loads((a.EVIDENCE/"repeat_pose.json").read_text())
        self.assertEqual(len(runs),180)
        self.assertEqual(receipt["method"],digest(Path(a.__file__)))
        self.assertEqual(receipt["input"],digest(a.EVIDENCE/"take_precision_cases.csv"))
        self.assertEqual(receipt["model"],a.finger.sources())
        self.assertEqual(receipt["dependencies"],{Path(mod.__file__).name:digest(Path(mod.__file__))
                   for mod in [a.c,a.b,a.plane,a.p,a.w]})
        initial={(r["index"],r["mu"],r["level_N"]):r for r in read("take_precision_cases")}
        present={}
        for r,logs in zip(runs,receipt["series"],strict=True):
            self.assertEqual(len(logs),6)
            self.assertTrue(all(len(h)==64 for h in logs))
            tilt=float(r["angle_deg"])
            correction=float(r["actual_turn_deg"])
            offset=float(r["stage_deg"])
            self.assertAlmostEqual(tilt-correction,float(r["remaining_deg"]),8)
            self.assertLessEqual(abs(offset),.015)
            name=r["strategy"]
            self.assertLessEqual(float(r["floor_gf"]),float(r["individual_gf"])+1.e-6)
            self.assertLess(float(r["reconstruction_nN"]),10.)
            self.assertEqual(int(r["complete"]),int(r["scan"])*int(r["full_both"]))
            if r["full_both"]=="1":
                self.assertEqual((r["allows"],r["step"],r["held"]),("1","1","1"))
                self.assertLessEqual(float(r["individual_gf"]),.25)
            if name=="same":
                self.assertEqual(correction,0.)
                if int(r["seed"])==a.p.FRESH:
                    past=initial.pop((r["index"],r["mu"],r["level_N"]))
                    for k in ("step","held","full_mean","full_both"):
                        self.assertEqual(r[k],past[k])
                    for k in ("average_gf","individual_gf","peak_N","slip_um","travel_mm"):
                        self.assertAlmostEqual(float(r[k]),float(past[k]),delta=1e-8+1e-7*abs(float(past[k])))
            else:
                self.assertEqual((float(r["level_N"]),float(r["mu"])),(4.5,.5))
                if name=="ideal":self.assertAlmostEqual(correction,tilt,8)
                elif name=="fixture":self.assertAlmostEqual(correction,tilt+.04,8)
                else:
                    measured={"inferred":"fit_deg","tracked":"lateral_deg","missed":"lost_deg"}
                    self.assertAlmostEqual(correction,a.adjustment(float(r[measured[name]]),offset),8)
            if float(r["level_N"])==4.5:present.setdefault((r["seed"],r["index"]),[]).append(r)
        self.assertFalse(initial)
        self.assertEqual(len(present),24)
        for trials in present.values():
            self.assertEqual(Counter(v["strategy"] for v in trials),
                             Counter("same inferred tracked ideal fixture missed".split()))
            for col in ("lateral_deg","stage_deg","angle_deg","lost_deg","fit_deg"):
                self.assertEqual(len({t[col] for t in trials}),1)
            self.assertGreater(float(trials[0]["lost_deg"])-float(trials[0]["lateral_deg"]),.12)
