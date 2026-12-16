"""Test changes in applied force apart from absolute force and sensor claims."""
from dataclasses import replace
from pathlib import Path
import unittest,json

import numpy as np
from revc.held import digest,Mismatch
from .. import EVIDENCE,GF
from .. import resolution as z
from .test_wrist_stage import rows


def synthetic():
    width=1600
    flat=np.full(z.EDGE+2*width+10,GF)
    y0={k:flat.copy() for k in ("estimate","target","voltage","current","force","nose","pitch")}
    y={k:x.copy() for k,x in y0.items()}
    for name in ("estimate","target","force"):
        y[name][z.EDGE:z.EDGE+width]+=.025*GF
    return width,y,y0


class Adjustment(unittest.TestCase):
    def test_both_sides(self):
        w,y,y0=synthetic()
        self.assertTrue(z.compare(y,y0,w,.025)["observed"])
        y["force"][z.EDGE+w:]+=GF*.007
        v=z.compare(y,y0,w,.025)
        self.assertTrue(v["claimed"])
        self.assertTrue(v["both_directions"])
        self.assertFalse(v["observed"])
        self.assertFalse(v["caused"])
        self.assertAlmostEqual(v["tail_gf"],.007)
        y["force"][z.EDGE+w:]+=GF*.020
        self.assertFalse(z.compare(y,y0,w,.025)["both_directions"])

    def test_object_creates_the_entire_response(self):
        w,y,y0=synthetic()
        y0["force"]=y["force"].copy()
        v=z.compare(y,y0,w,.025)
        self.assertTrue(v["observed"])
        self.assertFalse(v["caused"])
        self.assertEqual(v["isolated_gf"],0.)
        self.assertAlmostEqual(v["no_step_gf"],.025)

    def test_residual_exceeds_both_leg_errors(self):
        w,y,y0=synthetic()
        y["force"][z.EDGE:]+=GF*.005
        y["force"][z.EDGE+w:]+=GF*.005
        v=z.compare(y,y0,w,.025)
        self.assertTrue(v["observed"])
        self.assertFalse(v["caused"])
        self.assertAlmostEqual(v["tail_gf"],.010)

    def test_hidden_error_and_shared_noise(self):
        w,y,y0=synthetic()
        for a in (y0,y):
            a["force"][z.EDGE:]-=.040*GF
        v=z.compare(y,y0,w,.025)
        self.assertFalse(v["observed"])
        self.assertFalse(v["both_directions"])
        self.assertTrue(v["caused"])
        self.assertTrue(v["claimed"])
        y0["voltage"][z.EDGE-1]+=1.e-12
        with self.assertRaises(Mismatch):z.compare(y,y0,w,.025)
        with self.assertRaises(Mismatch):z.step(.025,20)

    def test_pre_registered_bins(self):
        data=rows("resolution_summary")
        for mode,count in zip(z.TASKS,[(3,16,32,40,40),(21,40,40,40,40),
                                     (34,40,40,40,40),(1,8,24,38,40)],strict=True):
            group=[a for a in data if a["mode"]==mode]
            self.assertEqual(len(group),10)
            settled=[a for a in group if a["surface"]=="smooth"]
            self.assertEqual(tuple(float(a["amount"]) for a in settled),z.INCREMENTS)
            self.assertEqual(tuple(int(a["full"]) for a in settled),count)
            self.assertTrue(all(a["admissible"]=="40" for a in settled))
            self.assertTrue(all(a["full"]=="0" and a["devices"]=="8"
                               for a in group if a["surface"]=="abrupt"))
        self.assertEqual(len(rows("resolution")),1920)

    def test_pairs_are_required(self):
        base=dict(mode="trial",span_ms=80,amount=.025,surface="smooth",device=8,step_gf=.025)
        with self.assertRaises(Mismatch):list(z.reduction([base]))
        with self.assertRaises(Mismatch):list(z.reduction([base,base]))

    def test_receipt(self):
        top=json.loads((EVIDENCE/"resolution.json").read_text())
        self.assertEqual(top["motion"],z.fs.source())
        self.assertEqual(top["source"],digest(Path(z.__file__)))
        self.assertEqual(len(top["cases"]),192)
        for instrument in top["cases"]:
            bundle=instrument["batch"]
            self.assertEqual(len(bundle),10)
            self.assertEqual(len({x["reference"]["signals"] for x in bundle}),1)
            self.assertEqual(len({x["run"]["input"] for x in bundle}),10)
            self.assertTrue(all(x["run"]["parameters"]==x["reference"]["parameters"]
                                for x in bundle))
