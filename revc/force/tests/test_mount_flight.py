"""Two-axis approach, true strikes, visible readings and lost authority."""
from dataclasses import replace
import json
from pathlib import Path
import unittest

from revc.held import digest,data_hash,Mismatch
from .. import EVIDENCE,ROOT,GF,mounted as m,mount_flight as f
from .test_wrist_stage import rows


class Flight(unittest.TestCase):
    def test_inconsistent_tool(self):
        t=f.staged()
        for changed in (replace(t,park=t.frames),replace(t,wait=0),
             replace(t,segments=t.segments[:-1]),replace(t,head=replace(t.head,carrier=.09)),
             replace(t,spec=replace(t.spec,height_mm=t.spec.height_mm+.2))):
            with self.assertRaises(Mismatch):changed.line()
        path,fault=t.path()
        self.assertEqual(len(path),8000)
        self.assertEqual(sum(path==GF),20*(118+36))
        self.assertFalse(any(fault))

    def test_all_trials(self):
        receipt=json.loads((EVIDENCE/"mount_flight.json").read_text())
        self.assertEqual(digest(Path(m.__file__)),receipt["wrapper"])
        self.assertEqual(digest(Path(f.__file__)),receipt["suite"])
        for key in m.s.PARTS:
            self.assertEqual(digest(m.s.HD/key),receipt["inputs"]["force/wrist/"+key])
        self.assertEqual(digest(m.s.HD/"holder.hpp"),receipt["fixture"]["plant/cushion.hpp"])
        self.assertEqual(digest(ROOT/"revc/plant/loadcell.hpp"),receipt["inputs"]["plant/loadcell.hpp"])
        for (label,t),row,r in zip(f.cases(),rows("mount_flight"),receipt["cases"],strict=True):
            self.assertEqual(label,row["group"])
            self.assertEqual(r["group"],label)
            self.assertEqual(r["stimulus"],data_hash(t.line().encode()))
            self.assertTrue(set(m.s.READ)<=set(r["signals"]))
            self.assertLess(float(row["inventory_nJ"]),.01)
            self.assertLess(float(row["impulse_nNs"]),.00001)
            self.assertLess(float(row["system_uJ"]),27.)
            self.assertLess(float(row["balance_uJ"]),.061)

    def test_gap_and_touch(self):
        trial=rows("mount_flight")
        self.assertEqual(len(trial),46)
        for i in range(4,18,2):
            a,b=trial[i:i+2]
            self.assertEqual(a["contact_mm"],b["contact_mm"])
            self.assertEqual((a["early"],b["early"]),("1","0"))
            self.assertEqual(b["accepted"],"1" if i<=12 else "0")
            self.assertGreater(float(a["before_gf"]),9.)
            self.assertLess(float(b["peak_gf"]),1.28)
        self.assertGreater(float(trial[17]["up_gf"]),.5)
        self.assertEqual(trial[19]["touch"],"-1")
        self.assertEqual(trial[19]["latch"],"560")
        self.assertLess(abs(float(trial[25]["peak_gf"])-float(trial[11]["peak_gf"])),.01)
        self.assertGreater(float(trial[26]["peak_gf"]),10.)
        self.assertEqual(trial[27]["accepted"],"1")
        self.assertEqual(sum(int(row["arrived"])<int(row["touch"]) for row in trial[30:36]),4)

    def test_loss_of_authority_precedes_contact(self):
        row=rows("mount_flight")[23]
        self.assertEqual([int(row[k]) for k in ("arm_off","trip","touch","latch")],
                         [2561,2563,2660,2710])
        self.assertGreater(float(row["peak_gf"]),250.)
        self.assertGreater(float(row["at_release_gf"]),7.9)
        self.assertEqual(row["accepted"],"0")

    def test_corrupt_inputs(self):
        trial=rows("mount_flight")
        self.assertEqual([int(r["reason"]) for r in trial[36:44]],[4,0,16,8,32,128,1,0])
        self.assertGreater(float(trial[37]["peak_gf"]),60.)
        self.assertGreater(float(trial[38]["peak_gf"]),300.)
        self.assertGreater(float(trial[39]["peak_gf"]),79.)
        # An 80 mV downstream disturbance escapes and pressure still looks good.
        self.assertEqual(trial[43]["accepted"],"1")
        for i in (44,45):
            self.assertEqual((trial[i]["arm_off"],trial[i]["trip"]),("5710","5712"))
