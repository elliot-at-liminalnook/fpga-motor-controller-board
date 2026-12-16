"""Regression for changing rotational stiffness independently of added mass."""
from pathlib import Path
from dataclasses import replace
import json,unittest
from .. import EVIDENCE,pivot as p
from revc.held import digest
from .test_wrist_stage import rows


class Pivot(unittest.TestCase):
    def test_mass_and_rate(self):
        u=p.fs.material.Platform()
        v=replace(u,gage=u.gage*2.)
        self.assertAlmostEqual(v.mass-u.mass,u.lid+u.rib,14)
        a,b,k=u.rates()
        x,y,t=v.rates()
        self.assertAlmostEqual(x,8.*a)
        self.assertAlmostEqual(y,8.*b)
        # The block and cover stiffen, the foil remains the same.
        self.assertGreater(t,k)
        self.assertLess(t,8.*k)
        self.assertEqual(u.spring,v.spring)
        self.assertAlmostEqual(1./k-1./t,.875*(1./a+1./b))

    def test_paired_trials(self):
        meta=json.loads((EVIDENCE/"pivot.json").read_text())
        self.assertEqual(meta["source"],digest(Path(p.z.__file__)))
        self.assertEqual(meta["test"]["exchange"],digest(Path(p.__file__)))
        self.assertEqual(meta["motion"],p.fs.source())
        group=meta["cases"]
        self.assertEqual(len(group),480)
        self.assertEqual(len(rows("pivot")),1920)
        for bundle in range(48):
            sample=group[10*bundle:10*bundle+10]
            self.assertTrue(all(x["device"]==bundle for x in sample))
            self.assertEqual(len(set(x["mode"] for x in sample)),10)
            self.assertTrue(all(x["input"]==sample[0]["input"] for x in sample))
            for k in range(4):
                self.assertEqual(len(set(x["batch"][k]["run"]["input"] for x in sample)),1)

    def test_fast_changes_are_hidden_by_averaging(self):
        q=rows("pivot_summary")
        self.assertTrue(all(x["full"]=="0" for x in q if x["surface"]=="abrupt"))
        h={x["mode"]:x for x in q if float(x["amount"])==.025 and x["surface"]=="smooth"}
        self.assertEqual(len(h),10)
        for k,n in {"perfect":20,"mass":8,"rate":35,"opposite":16,"stout":36,"stout_late":24,
                    "stout_pair":40,"stout_fast":39}.items():
            self.assertEqual(int(h[k]["full"]),n)
        self.assertGreater(float(h["stout_fast"]["ripple_gf_p95"]),.20)
        self.assertLess(float(h["stout_pair"]["ripple_gf_p95"]),.010)
