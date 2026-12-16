"""The simulated output clamp must not erase real current or missed faults."""
import unittest
from .. import wrongway as w
from .test_listen import metadata,equal,rows,data_hash


class Stop(unittest.TestCase):
    def test_inputs(self):
        meta=metadata("wrongway")
        for k,v in w.inputs(None).items():self.assertEqual(meta[k],v)
        for (label,t),x,h in zip(w.tests(),rows("wrongway"),meta["cases"],strict=True):
            self.assertEqual(x["group"],label)
            self.assertEqual(data_hash(t.line().encode()),h["stimulus"])
            self.assertLess(float(x["impulse_nNs"]),.00001)
            self.assertLess(float(x["inventory_nJ"]),.01)

    def test_counterexamples_preserved(self):
        v=metadata("wrongway")["cases"]
        a=metadata("listen_fault")["cases"]
        self.assertEqual(len(v),31)
        for j,i in ((0,29),(10,16),(24,32)):
            self.assertTrue(equal(v[j],a[i]))
        b=metadata("listen_press")["cases"]
        for x,i in zip(v[25:],(0,1,7,11,16,17),strict=True):
            self.assertTrue(equal(x,b[i]))

    def test_reverse(self):
        r=rows("wrongway")
        self.assertGreater(float(r[0]["max_gf"]),4.)
        self.assertEqual(r[0]["arm_when"],r[3]["arm_when"])
        for x in r[1:9]:
            self.assertTrue(int(x["reason"])&32768)
            self.assertEqual(float(x["max_gf"]),0.)
        self.assertGreater(float(r[9]["max_gf"]),.30)

    def test_terminal(self):
        r=rows("wrongway")
        self.assertAlmostEqual(float(r[10]["tail_V"]),.08)
        for x in r[11:16]:
            t=float(x["secondary_ms"])
            self.assertEqual(int(x["open_step"]),int(x["trip"])+int(t*20))
            self.assertEqual(float(x["post_V"]),0.)
            self.assertGreater(abs(float(x["after_final_A"])),.004)
        self.assertEqual(r[16]["trip"],"-1")
        self.assertGreater(float(r[17]["nominal_us"]),130000.)
        self.assertEqual(r[24]["open_step"],"-1")
        for x in (r[21],r[23]):
            self.assertGreater(float(x["coil_A"]),.93)
            self.assertLess(float(x["max_gf"]),1.12)
