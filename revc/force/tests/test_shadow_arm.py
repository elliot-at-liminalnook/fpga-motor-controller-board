"""Recheck the warm guide fit and the interaction of the two protection paths."""
from dataclasses import replace
import json
import unittest

from revc.held import data_hash
from .. import EVIDENCE,shadow_arm as arm
from .test_wrist_stage import rows


class JointTools(unittest.TestCase):
    def test_held_paths(self):
        for name,(group,path) in arm.tasks().items():
            receipt=json.loads((EVIDENCE/(name+".json")).read_text())
            for key,value in arm.extra(None).items():self.assertEqual(receipt[key],value)
            for (title,t),x,meta in zip(group,rows(name),receipt["cases"],strict=True):
                self.assertEqual(title,x["group"])
                self.assertEqual(data_hash(t.line().encode()),meta["stimulus"])
                self.assertEqual(t.fault,int(x["altered"]))
                self.assertLess(float(x["inventory_nJ"]),.01)
                self.assertLess(float(x["impulse_nNs"]),.00001)

    def test_change_to_damping(self):
        x=rows("shadow_fault")
        self.assertEqual(len(x),36)
        self.assertEqual(x[0]["lifted"],"1")
        for n,h in enumerate((4,256,256,256,32,128,1),1):
            self.assertEqual((int(x[n]["reason"]),int(x[n]["valid_before"])),(h,1))
            self.assertLess(float(x[n]["max_gf"]),1.46)
            self.assertEqual(float(x[n]["over_um"]),0.)
            self.assertEqual(float(x[n]["max_back_um"]),0.)
        self.assertEqual((x[8]["trip"],x[8]["lifted"]),("-1","1"))
        for k in (13,17,21):
            self.assertEqual(x[k]["max_gf"],x[k+2]["max_gf"])
            self.assertGreater(float(x[k]["max_gf"]),47.)
            self.assertLess(float(x[k+1]["max_gf"]),1.88)
        self.assertGreater(float(x[17]["max_gf"]),110.)
        self.assertEqual(int(x[17]["trip"]),-1)
        for j in (25,26,31):self.assertEqual(x[j]["reason"],"512")
        self.assertGreater(float(x[-1]["max_gf"]),5.)

    def test_paired_fixtures(self):
        left,right=rows("shadow_bridge"),rows("shadow_arm")
        self.assertEqual((len(left),len(right)),(12,18))
        for i,j in zip(left,right[:12],strict=True):
            for key in ("stiffness","calibrated","trim_N","group","preload_N","gear_deg","wall_mm"):
                self.assertEqual(i[key],j[key])
            self.assertEqual((i["reader"],j["reader"]),("0","1"))
        self.assertEqual(sum(int(x["lifted"]) for x in left),10)
        self.assertEqual(sum(int(x["wrong_start"]) for x in left),2)
        self.assertEqual(sum(int(x["wrong_start"]) for x in right[:12]),0)
        self.assertEqual(sum(int(x["lifted"]) for x in right[:12]),8)
