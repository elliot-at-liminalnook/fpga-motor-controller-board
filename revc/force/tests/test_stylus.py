"""Independence, conservation, integration, force steps and visible failures."""
from dataclasses import replace
import json
from pathlib import Path
import unittest

import numpy as np

from revc.held import digest,data_hash,Mismatch
from .. import EVIDENCE,ROOT,GF,stylus as s,stylus_panel as panel,stylus_confirm as confirm
from .. import stylus_surface as surface,stylus_tune as tune
from .test_wrist_stage import rows


class Tool(unittest.TestCase):
    def test_bad_input(self):
        p=s.Head()
        a=s.frames(p,s.step_script())
        for h,c in ((replace(p,carrier=p.outboard),s.Regulator()),
                    (replace(p,skin=0.),s.Regulator()),
                    (p,s.Regulator(max_current=.4)),
                    (p,s.Regulator(ceiling=float("nan")))):
            with self.assertRaises(Mismatch):s.simulate(h,c,a)
        a[3,4]=np.nan
        with self.assertRaises(Mismatch):s.simulate(p,s.Regulator(),a)

    def test_poles(self):
        for rate in (120.,155.,180.,300.):
            c=tune.poles(rate)
            # Multiple roots can separate when a coefficient is rounded.
            self.assertLess(max(abs(tune.predicted(c)+rate))/rate,2.e-5)
            self.assertAlmostEqual(3.*c.reference,1.+c.kp)
            self.assertAlmostEqual(c.ki,c.reference*rate)
        response=rows("stylus_response")
        self.assertEqual(len(response),6)
        for q in response:
            self.assertEqual(q["trip"],"-1")
            self.assertLess(abs(1.-float(q["gain"])),.002)
            self.assertLess(abs(float(q["actual_ms"])-float(q["nominal_ms"])),1.3)

    def test_momentum_and_energy(self):
        p=s.Head()
        y=s.simulate(p,confirm.method(),s.frames(p,s.step_script()))
        self.assertLess(s.inspect(p,y)["impulse_nNs"],.001)
        for k,err in (("face_w",.08),("head_w",.01),("cell",.005),("mechanical",1.e-4),
                      ("copper",.1),("light",1.)):
            b=y[k].copy()
            b[len(b)//2]+=err
            with self.assertRaises(Mismatch):s.inspect(p,y|{k:b})

    def test_sources_and_stimuli(self):
        for key,plan in [("panel",panel.cases),("refine",confirm.refinement),("train",confirm.training),
                         ("fresh",confirm.fresh),("surface",surface.cases)]:
            name="stylus_"+key
            meta=json.loads((EVIDENCE/(name+".json")).read_text())
            for filename,v in meta["build"]["sources"].items():
                self.assertEqual(digest(ROOT/filename),v)
            for script,title in [(s,"tool"),(tune,"tune"),(panel,"stand")]:
                self.assertEqual(digest(Path(script.__file__)),meta[title])
            for i,((group,index,p,c,target,settings),ref,entry) in enumerate(
                    zip(plan(),meta["runs"],rows(name),strict=True)):
                self.assertEqual(i,ref["case"])
                self.assertEqual((group,str(index)),(entry["group"],entry["device"]))
                self.assertEqual(ref["line"],s.line(p,c))
                self.assertEqual(settings,ref["settings"])
                self.assertEqual(ref["data"],data_hash(s.frames(p,target).tobytes()))

    def test_microscopic_damping(self):
        table=rows("stylus_surface")
        for group in range(4):
            entries=table[group*72:(group+1)*72]
            self.assertEqual(sum(int(r["all_tests"]) for r in entries),72 if group else 5)
            for i,row in enumerate(entries):
                self.assertEqual("1",row["complete"])
                for col in ("level_mm","wall","k","drag","range_mm","rate"):
                    self.assertEqual(row[col],table[i][col])
        # Change just this parameter on the same physical surface.
        self.assertGreater(max(float(r["initial_gf"]) for r in table[:72]),11.)
        self.assertLess(max(float(r["initial_gf"]) for r in table[72:]),1.14)

    def test_startup_counterexample(self):
        results=rows("stylus_refine")
        for i in range(40,len(results),3):
            old,light,smooth=results[i:i+3]
            self.assertEqual(old["early"],"1" if int(old["device"]) in (2,3,4,30) else "0")
            self.assertEqual(smooth["early"],"0")
            self.assertEqual(light["early"],"0")
        self.assertGreater(float(results[46]["arrival_mm_s"]),38.)
        self.assertLess(float(results[48]["arrival_mm_s"]),7.1)
        by={r["group"]:r for r in rows("stylus_rank")}
        self.assertEqual(by["t180"]["complete"],"36")
        self.assertEqual(by["t180"]["early"],"15")
        self.assertEqual(by["launch"]["early"],"0")
        self.assertGreater(float(by["t180"]["peak_gf_largest"]),50.)

    def test_independent_and_refined(self):
        ref=rows("stylus_oracle")
        self.assertEqual(len(ref),24)
        for r in ref:
            high=r["steps"]=="192"
            self.assertLess(abs(float(r["relative_percent"])),.3 if high else 1.1)
            self.assertLess(abs(float(r["impulse_percent"])),.1 if high else .36)
            self.assertLess(float(r["peak_position_nm"]),2. if high else 8.)
        r=rows("stylus_refine")
        self.assertGreater(float(r[1]["windows_gf"]),1.7)
        self.assertLess(max(abs(float(x["peak_gf"])-float(r[9]["peak_gf"])) for x in r[5:10]),.0001)
        self.assertLess(max(float(x["windows_gf"]) for x in r[5:10]),.063)

    def test_repeated_change(self):
        result=rows("stylus_fresh")
        self.assertEqual(len(result),144)
        for quick,slow in zip(result[:72],result[72:],strict=True):
            self.assertEqual((quick["device"],quick["level_mm"]),(slow["device"],slow["level_mm"]))
            self.assertEqual(quick["complete"],"1")
            self.assertEqual(slow["all_tests"],"1")
            self.assertLessEqual(float(slow["step_error_gf"]),.049)
            self.assertLessEqual(float(slow["windows_gf"]),.143)
            self.assertLessEqual(float(slow["peak_gf"]),1.39)
            self.assertGreater(float(slow["settled_ms"]),float(quick["settled_ms"]))
        self.assertEqual(sum(int(z["all_tests"]) for z in result[:72]),60)
