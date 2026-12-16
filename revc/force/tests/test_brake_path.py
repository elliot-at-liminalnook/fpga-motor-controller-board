"""Contents and failure controls of the two-motor braking experiment."""
import json
import unittest
from pathlib import Path

from revc.held import need,digest,data_hash,Mismatch
from .. import EVIDENCE,brake_path as b,brake_panel,brake_stress,brake_clear
from .test_wrist_stage import rows


class TestBrakeProfile(unittest.TestCase):
    def test_offline_settings(self):
        for shape in (b.Shape(rate_h=-1),b.Shape(rate_e=31),b.Shape(shoulder=float("nan")),
                      b.Shape(elbow=0.)):
            with self.assertRaises(Mismatch):shape.fields()

    def test_receipts(self):
        for title,source in (("brake_path",b.experiments),
                         ("brake_panel",brake_panel.cases),("brake_stress",brake_stress.cases),
                         ("brake_clear",brake_clear.panel)):
            meta=json.loads((EVIDENCE/(title+".json")).read_text())
            self.assertEqual(meta["algorithm"],digest(Path(b.__file__)))
            self.assertEqual(meta["source"],digest(Path(b.w.__file__)))
            for (group,trial),record,result in zip(source(),meta["runs"],rows(title),strict=True):
                need(record["plan"]==data_hash(trial.line().encode()),"brake input")
                self.assertEqual(group,result["group"])
                self.assertEqual(int(result["angle_limit"]),2548)
                self.assertEqual(int(result["trip"])<0,result["active"]=="1")
                if result["trip"]=="-1":self.assertEqual(result["rejected"],"0")

    def test_only_after_latch(self):
        saved=json.loads((EVIDENCE/"wrist_stage.json").read_text())["runs"][26]
        first=json.loads((EVIDENCE/"brake_path.json").read_text())["runs"][0]
        self.assertEqual(saved["signals"],first["signals"])
        development=rows("brake_path")
        for k in ("hit","seen","incoming_m_s","pre_N"):
            self.assertEqual(len({r[k] for r in development}),1)
        self.assertGreater(int(development[0]["trip"]),0)
        self.assertEqual(development[30]["trip"],"-1")
        self.assertGreater(float(development[30]["clear_mm"]),.5)

    def test_fault_injection(self):
        a=rows("brake_panel")
        self.assertEqual(len(a),43)
        for r in a[10:15]:
            self.assertEqual(r["trip"],"-1")
            self.assertGreater(float(r["clear_mm"]),.3)
        for i in [35,36,37,38,40]:
            self.assertEqual(int(a[i]["trip"]),1470)
            self.assertEqual(int(a[i]["rejected"]),1)
            self.assertGreater(float(a[i]["peak_motion_mm"]),15.)
        self.assertEqual(a[39]["trip"],"-1")
        self.assertEqual(a[41]["trip"],"-1")
        self.assertGreater(float(a[41]["final_N"]),2.)
        self.assertEqual(a[42]["rejected"],"0")
        self.assertEqual(a[42]["trip"],"1551")
        self.assertEqual(a[42]["H_code"],"33280")

    def test_short_pull_leaves_pressure(self):
        a=rows("brake_stress")
        self.assertEqual(len(a),115)
        self.assertEqual(sum(r["trip"]!="-1" for r in a[19::3]),29)
        for i in (20,21):
            self.assertEqual(sum(r["trip"]!="-1" for r in a[i::3]),0)
            self.assertEqual(sum(float(r["final_N"])>0. for r in a[i::3]),12)

    def test_separate_impact_and_stop(self):
        a=rows("brake_read")
        self.assertEqual(len(a),192)
        early=a[:128:4]
        late=a[128::2]
        self.assertEqual(sum(int(z["accepted"]) for z in early),3)
        self.assertEqual(sum(int(z["accepted"]) for z in late),5)
        self.assertEqual(sum(int(z["accepted"]) for z in a[1:128:4]),15)
        for before,after in [(early,a[3:128:4]),(late,a[129::2])]:
            for x,y in zip(before,after,strict=True):
                self.assertEqual(x["pair"],y["pair"])
                self.assertAlmostEqual(float(x["within_first_ms"]),float(y["within_first_ms"]),4)
                self.assertEqual(y["accepted"],"1")
                self.assertGreater(float(y["last10_gap_mm"]),.15)
        extra=rows("brake_clear")
        self.assertGreater(float(extra[101]["final_N"]),.8)
        self.assertGreater(float(extra[102]["final_N"]),2.)
        self.assertGreater(int(extra[104]["trip"]),0)
