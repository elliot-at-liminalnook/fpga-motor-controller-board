"""Keep power-loss timing, overtravel and current costs in the experiment."""
from pathlib import Path
import json
import unittest

from revc.held import digest,data_hash
from .. import GF,EVIDENCE,counterweight as c,slow_stop
from .test_wrist_stage import rows


class Return(unittest.TestCase):
    def test_forces_and_work(self):
        t=c.apply(c.f.staged())
        self.assertAlmostEqual(t.trim,16.05*GF)
        trial=rows("counterweight")
        for a in trial:
            self.assertAlmostEqual(float(a["free_mm"]),-1000.*float(a["preload_N"])/float(a["k"]),7)
            self.assertLess(float(a["inventory_nJ"]),.004)
            self.assertLess(float(a["system_uJ"]),35.)
            self.assertLess(float(a["balance_uJ"]),.05)
            self.assertLess(float(a["impulse_nNs"]),.00001)
        # At a 0.41 mm extension the coil must balance both springs and
        # the static contact. Housing motion shifts the measured current.
        for a in trial[6:12]:
            amps=(GF+.00041*120.+float(a["preload_N"]))/2.22
            self.assertLess(abs(amps-float(a["hold_A"])),.003)
            self.assertLess(abs(float(a["hold_mW"])-4600.*float(a["hold_A"])**2),.00001)

    def test_prescribed_and_coupled(self):
        frozen=rows("return_screen")
        trial=rows("counterweight")
        self.assertEqual(len(frozen),62)
        self.assertLess(abs(float(frozen[56]["max_gf"])-float(trial[0]["max_gf"])),.02)
        self.assertGreater(float(frozen[59]["max_gf"]),124.)
        self.assertLess(float(trial[3]["max_gf"]),8.)
        self.assertEqual(float(frozen[21]["max_gf"]),0.)
        self.assertGreater(float(frozen[21]["over_um"]),20.)
        self.assertGreater(float(trial[14]["over_um"]),15.)

    def test_timing_matters(self):
        trial=rows("counterweight")
        self.assertEqual(len(trial),50)
        self.assertGreater(float(trial[4]["clearance_um"]),300.)
        self.assertGreater(float(trial[5]["clearance_um"]),880.)
        self.assertEqual(trial[10]["lifted"],"1")
        self.assertEqual(trial[11]["lifted"],"0")
        self.assertLess(int(trial[11]["arrived"]),int(trial[11]["touch"]))
        self.assertGreater(float(trial[11]["max_gf"]),3.)
        self.assertGreater(float(trial[32]["clearance_um"]),900.)
        self.assertGreater(float(trial[34]["max_gf"]),201.)
        self.assertGreater(float(trial[37]["clearance_um"]),250.)
        self.assertEqual([float(a["loss_ms"]) for a in trial[29:48] if float(a["max_gf"])>0.],
                         [120.,122.,124.,126.])

    def test_unchanged_observation(self):
        before=json.loads((EVIDENCE/"mount_flight.json").read_text())["cases"]
        after=json.loads((EVIDENCE/"counterweight.json").read_text())["cases"]
        for i,j in ((23,0),(11,6)):
            self.assertEqual(before[i]["signals"],after[j]["signals"])

    def test_inputs(self):
        for name,func in (("counterweight",c.plan),("slow_stop",slow_stop.cases)):
            evidence=json.loads((EVIDENCE/(name+".json")).read_text())
            self.assertEqual(digest(Path(c.__file__)),evidence["model"])
            self.assertEqual(digest(c.s.HD/"return.hpp"),evidence["code"])
            if name=="slow_stop":self.assertEqual(digest(Path(slow_stop.__file__)),evidence["sequence"])
            for (label,t),log,r in zip(func(),evidence["cases"],rows(name),strict=True):
                self.assertEqual(log["stimulus"],data_hash(t.line().encode()))
                self.assertEqual(r["group"],label)
                self.assertLessEqual(-t.regulator.clear,t.regulator.max_x)
                self.assertLessEqual(t.park,t.segments[0][0])
                self.assertEqual(t.frames,8000)
                if name=="slow_stop":
                    # A parking duration must never be used as a distance.
                    self.assertIn(round(t.regulator.clear,6),(-.00255,-.002))
                    self.assertEqual(t.park,t.spec.duration+240)
                    self.assertEqual(t.when,t.spec.duration+round(float(r["relative_ms"])*20.))

    def test_timing_map(self):
        a=rows("slow_stop")
        self.assertEqual(len(a),83)
        for i in range(3):
            compare=a[3+i:48:3]
            self.assertEqual(len(compare),15)
            self.assertEqual(sum(int(r["completed"]) for r in compare),15)
            self.assertEqual(sum(int(r["open_no_hit"]) for r in compare),15)
            lo=min(float(r["clearance_um"]) for r in compare)
            self.assertAlmostEqual(lo,[339,1234,1667][i],delta=.6)
            strict=a[80+i]
            self.assertEqual(strict["open_no_hit"],"1")
            self.assertEqual(strict["relative_ms"],compare[1]["relative_ms"])
            self.assertLess(abs(float(strict["clearance_um"])-float(compare[1]["clearance_um"])),80.)
            expected=38.4/(float(strict["reach_ms"])*.001-.020)
            self.assertLess(abs(float(strict["off_speed_mm_s"])-expected),7.)
        self.assertEqual(sum(int(r["completed"]) for r in a),83)
        self.assertEqual(sum(int(r["open_no_hit"]) for r in a),82)
        self.assertGreater(float(a[59]["over_um"]),6.)
        self.assertEqual(a[59]["open_no_hit"],"0")
