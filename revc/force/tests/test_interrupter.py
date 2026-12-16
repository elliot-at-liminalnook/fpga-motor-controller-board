"""Verify an independent view of displacement and preserve its blind spots."""
from dataclasses import replace
from pathlib import Path
import json
import unittest
import numpy as np

from revc.held import Mismatch,digest,data_hash
from .. import EVIDENCE,GF,beam_replay as b,optical_arm as arm
from .test_wrist_stage import rows

o,s=b.o,b.s


class Beam(unittest.TestCase):
    def test_detector(self):
        for delay in (0,2,12):
            beam=o.Beam(when=0,broken=1,delay=delay)
            t=arm.apply(beam,0)
            y=o.single(t,s.frames(t.head,np.zeros(60)))
            n=delay+1
            np.testing.assert_array_equal(y["trip"],[-1]*n+[n]*(60-n))
            np.testing.assert_array_equal(y["reason"][n:],256)
            self.assertFalse(any(y["voltage"][n:]))
        for values in (dict(delay=41),dict(scale=0.),dict(broken=4),dict(fall=-.1)):
            t=arm.apply(o.Beam(**values),0)
            with self.assertRaises(Mismatch):o.single(t,s.frames(t.head,np.zeros(10)))

    def test_constant_and_rate(self):
        # Sign error of the force reading. The late comparator starts
        # above half light. It waits until compression crosses the mark.
        data=rows("beam_replay")
        for i in (6,30):
            x,y=data[i],data[i+8]
            self.assertEqual((x["veto"],y["veto"]),("True","True"))
            self.assertGreaterEqual(int(x["trip"]),int(x["crossing"]))
            self.assertLess(float(y["at_off_um"]),190.)
            self.assertGreater(float(x["at_off_um"]),285.)
            self.assertLess(int(y["trip"]),int(x["trip"]))
            self.assertGreater(float(x["post_mm"]),.02)
            self.assertEqual(float(y["post_mm"]),0.)
        self.assertGreater(float(data[15]["post_mm"]),0.)
        self.assertEqual(float(data[39]["post_mm"]),0.)

    def test_replay(self):
        meta=json.loads((EVIDENCE/"beam_replay.json").read_text())
        self.assertEqual(meta["source"],digest(Path(b.__file__)))
        for k,v in o.hashes(None).items():self.assertEqual(meta[k],v)
        expected=json.loads((EVIDENCE/"mount_flight.json").read_text())["cases"][11]
        self.assertEqual(meta["support"],expected)
        for k,(tag,i,t) in enumerate(b.group()):
            self.assertEqual(data_hash(t.line().encode()),meta["runs"][k]["stimulus"])
        self.assertEqual(len(meta["runs"]),k+1)
        self.assertEqual(k+1,912)

    def test_dont_select_on_survival(self):
        data=rows("beam_replay")
        for group in ("wide","narrow"):
            sample=[r for r in data if r["group"]==group]
            series={}
            for r in sample:
                series.setdefault((float(r["beta"]),int(r["altered"])),[]).append(r)
            self.assertEqual(len(series),12)
            sides=[]
            for beta in (0.,.025,.015):
                # Each simulated failure shares the same initial motion.
                for fault in (0,2,3,4):
                    col=series[beta,fault]
                    self.assertEqual(len(col),36)
                    ids=[x["device"] for x in col if int(x["ahead"])]
                    sides.append(ids)
                matched=[r for r in series[beta,3] if r["device"] in ids]
                self.assertEqual(len(matched),11)
                self.assertEqual(sum(float(r["post_mm"])>0. for r in matched),11 if not beta else 0)
            self.assertTrue(all(x==sides[0] for x in sides))
            self.assertEqual(sum(int(r["any_stop"]) for r in series[.025,0]),
                             3 if group=="narrow" else 7)


class Arm(unittest.TestCase):
    def test_cases(self):
        meta=json.loads((EVIDENCE/"optical_arm.json").read_text())
        for k,v in arm.extra(None).items():self.assertEqual(meta[k],v)
        for (name,t),item,r in zip(arm.cases(),meta["cases"],rows("optical_arm"),strict=True):
            self.assertEqual(r["group"],name)
            self.assertEqual(data_hash(t.line().encode()),item["stimulus"])
            self.assertEqual(int(r["altered"]),t.fault)
            self.assertEqual(int(r["enabled"]),t.beam.enabled)
            self.assertEqual(r["veto"]=="True",int(r["reason"])==256)
            self.assertEqual(float(r["beta"]),t.beam.beta)

    def test_safeguard_changes_the_failure(self):
        series=rows("optical_arm")
        ref=rows("mount_flight")
        for baseline,control in zip((11,37,38,39),series[:4],strict=True):
            self.assertEqual(ref[baseline]["peak_gf"],control["peak_gf"])
            self.assertEqual(ref[baseline]["trip"],control["trip"])
        for base in (0,12):
            self.assertEqual(series[base]["max_gf"],series[base+8]["max_gf"])
            for fault in (1,2,3):
                x=series[base+fault]
                fast=series[base+8+fault]
                self.assertGreater(float(x["max_back_um"]),40.)
                self.assertEqual(float(fast["max_back_um"]),0.)
                self.assertEqual(fast["veto"],"True")
                self.assertLess(float(fast["peak_gf"]),2.35)
                self.assertLess(float(fast["at_off_um"]),200.)
            self.assertGreater(float(series[base+6]["max_back_um"]),30.)
        # The carriage recoils into its own travel stop.
        for n in (21,22,23):
            self.assertGreater(float(series[n]["over_um"]),25.)
            self.assertEqual(series[n]["lifted"],"0")
        self.assertEqual(series[28]["trip"],"-1")
        self.assertEqual(series[28]["lifted"],"1")
        self.assertGreater(float(series[45]["peak_gf"]),270.)
        self.assertEqual(series[45]["peak_gf"],series[14]["peak_gf"])
        self.assertGreater(float(series[54]["veto_ms"]),40.)

    def test_refining_the_steps_exposes_a_second_error(self):
        series=rows("optical_arm")
        for left,right in zip(series[21:24],series[47:50],strict=True):
            self.assertLess(int(right["arrived"]),int(right["touch"]))
            self.assertGreater(float(right["peak_gf"]),2.7)
            self.assertLess(abs(float(left["after_gf"])-float(right["after_gf"])),.025)
            self.assertLess(float(right["after_gf"]),1.62)
        self.assertEqual(len(series),62)
