"""Signed overload, latency, independence and commanded-versus-actual voltage."""
import unittest
from .. import current_stop as c,trip_separate as s
from .test_listen import rows,metadata,data_hash,equal


class Stop(unittest.TestCase):
    def test_inputs(self):
        for name,script,trials in (("current_stop",c,c.cases),("trip_separate",s,s.trials)):
            v=metadata(name)
            for k,d in script.inputs(None).items():self.assertEqual(v[k],d)
            for (group,t),y,entry in zip(trials(),rows(name),v["cases"],strict=True):
                self.assertEqual(group,y["group"])
                self.assertEqual(data_hash(t.line().encode()),entry["stimulus"])
                self.assertLess(float(y["impulse_nNs"]),.00001)
                self.assertLess(float(y["inventory_nJ"]),.01)
                self.assertAlmostEqual(max(0.,float(y["coil_A"])-.82),
                                              float(y["over_A"]),places=7)

    def test_no_changes_without_overcurrent(self):
        v=metadata("current_stop")["cases"]
        old=metadata("wrongway")["cases"]
        self.assertEqual(len(v),24)
        for i,j in ((0,21),(7,23),(14,12),(17,24)):
            self.assertTrue(equal(v[i],old[j]))
        for i,j in zip(v[18:],old[25:],strict=True):
            self.assertTrue(equal(i,j))

    def test_delay(self):
        r=rows("current_stop")
        for i in (0,7):
            self.assertGreater(float(r[i]["coil_A"]),.93)
            self.assertLess(float(r[i+3]["coil_A"]),.80)
            self.assertGreater(float(r[i+4]["coil_A"]),.83)
            self.assertGreater(float(r[i+5]["coil_A"]),.86)
            self.assertAlmostEqual(float(r[i+3]["coil_A"]),float(r[i+6]["coil_A"]),delta=.0001)
            self.assertLessEqual(float(r[i+3]["zero_by_us"]),200.)

    def test_hidden_voltage_and_tolerance(self):
        r=rows("trip_separate")
        for j in (0,5):
            self.assertGreater(float(r[j]["coil_A"]),.86)
            self.assertLess(float(r[j+2]["coil_A"]),.80)
            self.assertGreater(float(r[j+3]["coil_A"]),.89)
        self.assertEqual(r[2]["reason"],"65536")
        self.assertEqual(r[7]["reason"],"4096")
        self.assertGreater(float(r[12]["trip_after_us"]),130000.)
        self.assertEqual(float(r[13]["trip_after_us"]),150.)
        self.assertEqual(rows("current_stop")[17]["trip"],"-1")
