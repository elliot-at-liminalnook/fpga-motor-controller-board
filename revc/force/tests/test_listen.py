"""Separate correct sensor vetoes from actual voltage at the actuator."""
import json,unittest
from revc.held import data_hash
from .. import EVIDENCE,listen as m,listen_timing as timing
from .test_wrist_stage import rows


def metadata(label):
    return json.loads((EVIDENCE/(label+".json")).read_text())


def equal(a,b):
    def physical(x):return {k:v for k,v in x["result"].items() if k!="stimulus"}
    return a["signals"]==b["signals"] and physical(a)==physical(b)


class Monitor(unittest.TestCase):
    def test_inputs(self):
        groups=m.tests()|dict(listen_timing=timing.cases())
        for name,series in groups.items():
            meta=metadata(name)
            evidence=timing.files if name=='listen_timing' else m.inputs
            for k,v in evidence(None).items():self.assertEqual(meta[k],v)
            for (label,t),x,h in zip(series,rows(name),meta["cases"],strict=True):
                self.assertEqual(label,x["group"])
                self.assertEqual(data_hash(t.line().encode()),h["stimulus"])
                self.assertEqual(t.observation.flags,int(x["mask"]))
                self.assertLess(float(x["impulse_nNs"]),.00001)
                self.assertLess(float(x["inventory_nJ"]),.01)

    def test_identical_motion(self):
        v=metadata("shadow_fault")["cases"]
        original=metadata("shadow_arm")["cases"][:12]+[v[i] for i in (27,30,32,33,34,35)]
        trials=metadata("listen_press")["cases"]
        self.assertEqual(len(trials),18)
        self.assertTrue(all(equal(a,b) for a,b in zip(trials,original,strict=True)))
        for i,x in enumerate(metadata("listen_fault")["cases"][:8]):
            self.assertTrue(equal(x,v[(0,2,3,4,8,15,19,23)[i]]))
        self.assertGreater(float(rows("listen_press")[-1]["max_gf"]),5.)

    def test_terminals(self):
        a=rows("listen_fault")
        self.assertEqual(len(a),42)
        for i in (16,39,41):
            self.assertEqual(int(a[i]["reason"]),8192)
            self.assertEqual(int(a[i]["trip"])-int(a[i]["arm_when"]),3)
            self.assertAlmostEqual(float(a[i]["tail_V"]),.080)
            self.assertGreater(float(a[i]["after_final_A"]),.01)
        self.assertEqual(a[32]["trip"],"-1")
        self.assertTrue(equal(metadata("listen_fault")["cases"][32],
                              metadata("shadow_fault")["cases"][8]))

    def test_force_and_position(self):
        a=rows("listen_fault")
        self.assertEqual([int(x["reason"]) for x in a[9:17]],
                         [4,2048,2048,1024,32,128,1,8192])
        self.assertEqual([int(x["reason"]) for x in a[17:23]],
                         [2048,4096,2048,4096,1024,4096])
        self.assertTrue(all(float(x["max_gf"])<=1.33 for x in a[17:23]))
        self.assertEqual(a[29]["valid_before"],"")
        self.assertGreater(float(a[29]["max_gf"]),4.4)
        self.assertEqual(a[36]["trip"],"-1")
        self.assertGreater(float(a[36]["max_gf"]),47.6)
        self.assertEqual([int(x["reason"]) for x in a[33:36]],[4096,4096,16384])

    def test_settling(self):
        a=rows("listen_timing")
        self.assertEqual(len(a),52)
        b,c=a[12:48:2],a[13:48:2]
        for x,y in zip(b,c,strict=True):
            for key in ("group","surface","touch","arrived","gain_adc","offset_adc"):
                self.assertEqual(x[key],y[key])
            self.assertGreater(float(y["wait_ms"]),64.)
            self.assertGreaterEqual(float(y["wait_ms"]),float(x["wait_ms"]))
            if x["surface"]=="abrupt":
                self.assertEqual(x["max_gf"],y["max_gf"])
                self.assertGreater(float(x["max_gf"]),4.8)
        self.assertEqual([sum(int(x["lifted"]) for x in q)
                          for q in (a[:12],b,c,a[48:])],[11,12,15,4])
        self.assertEqual([(x["group"],y["group"]) for x,y in zip(b,c)
                     if x["lifted"]!=y["lifted"]],[("fresh"+str(i),)*2 for i in (47,50,57)])
        self.assertEqual(a[1]["raise_frame"],"-1")
        self.assertGreater(int(a[48]["raise_frame"]),0)
