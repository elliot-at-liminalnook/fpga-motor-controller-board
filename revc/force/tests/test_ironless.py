"""A second field integral, circuit identities, temperature and external effects."""
from dataclasses import replace
import json,unittest
from pathlib import Path
import numpy as np
from revc.held import digest,Mismatch
from .. import EVIDENCE,winding_check as c,ironless as q
from .test_wrist_stage import rows


class Winding(unittest.TestCase):
    def test_independent_force(self):
        observed=rows("winding_independent")
        self.assertEqual(len(observed),45)
        for x in observed:
            self.assertLess(abs(float(x["disk10_ppm"])),6.)
            self.assertLess(abs(float(x["disk_ppm"])),.001)
            self.assertLess(abs(float(x["flux_ppm"])),.2)
            self.assertLess(abs(float(x["table_mN_A"])),.5)
        for x in c.references():
            self.assertLess(abs(x["predicted"]-x["published"]),x["tolerance"])
        for w in (q.Winding(),c.pair.Double()):
            self.assertAlmostEqual(c.pair.radial(w,.000483,n=20,p=168),
                                   w.field(.000483),places=7)

    def test_mutual_neumann(self):
        # Direct line integral with cylindrical symmetry. Independent of
        # the sign and normalization of the elliptic integral expression.
        for a,b,z in ((.010,.009,.005),(.005,.00532,.0),(.008,.008,.00026)):
            x=np.cos((np.arange(2048)+.5)*np.pi/1024)
            k=q.MU*np.pi*a*b*np.mean(x/np.sqrt(a*a+b*b+z*z-2*a*b*x))
            self.assertAlmostEqual(k/q.mutual(a,b,z),1.,places=10)
        w=q.Winding()
        self.assertGreater(q.inductance(w),0.)
        self.assertLess(q.inductance(w),q.inductance(w,False))
        self.assertAlmostEqual(w.field(.00079),w.field(-.00079))
        r,z,d=w.coil()
        self.assertAlmostEqual(np.sum(q.turn(w.magnet,r,z)),0.)
        self.assertAlmostEqual(np.sum(d*q.turn(w.magnet,r,z)),w.field(0.))

    def test_far_dipole_and_reversed_discs(self):
        w=q.Winding()
        d=.22
        expected=6.e-7*w.magnet.moment**2/d**4
        self.assertLess(abs(q.neighbor(w,d)/expected-1.),.002)
        pair=dict(c.ordered())["D63_1500"]
        # Compare equal magnetic volume and diameter with the D66 solid magnet.
        solid=replace(w,magnet=q.LARGE)
        self.assertAlmostEqual(pair.magnet.moment*2.,solid.magnet.moment)
        self.assertLess(abs(pair.stray(.1)),.05*q.neighbor(solid,.1))
        self.assertGreater(q.neighbor(pair,pair.pitch),11.)
        self.assertLess(abs(c.pair.separate(pair,.04)[2]),.02)
        with self.assertRaises(Mismatch):q.neighbor(w,.001)
        with self.assertRaises(Mismatch):replace(pair,space=.001).coil()

    def test_wire_and_loss(self):
        w=q.Winding()
        mass=w.length*8890.*np.pi*w.wire.bare**2/4
        self.assertLess(abs(mass/(w.wire.mass()*w.length)-1.),.06)
        self.assertGreater(w.electrical(60.),w.electrical(20.))
        self.assertLess(w.magnet.at(60.).moment,w.magnet.at(20.).moment)
        heat=rows("winding_heat")
        a=[x for x in heat if x["design"]=="D66_1500" and float(x["room_C"])==35
                         and float(x["K_W"])==150]
        self.assertEqual(len(a),3)
        self.assertAlmostEqual(float(a[1]["at300_C"]),48.753,places=2)
        self.assertEqual(a[2]["at300_C"],"")
        self.assertTrue(150.<float(a[2]["stop_s"])<160.)
        self.assertGreater(float(a[1]["max_K_W"]),150.)
        self.assertLess(float(a[2]["max_K_W"]),150.)

    def test_grid_and_references(self):
        m=json.loads((EVIDENCE/"windings.json").read_text())
        self.assertEqual((m["total"],m["within"]),(16561,6529))
        parts=json.loads((EVIDENCE/"winding_check.json").read_text())
        for module,k,j in ((q,"physics","solver"),(c.pair,"pairs","magnets"),
                           (c.scan,"analysis","scan")):
            self.assertEqual(m[k],digest(Path(module.__file__)))
            self.assertEqual(m[k],parts[j])
        self.assertEqual(parts["source"],digest(Path(c.__file__)))
        self.assertEqual(parts["catalog"],digest(EVIDENCE/"windings.csv"))
        for k,v in parts["evidence"].items():
            self.assertEqual(v,digest(EVIDENCE/(k+".csv")))
        for a,b in zip(rows("windings"),rows("windings_fine"),strict=True):
            for v in (a,b):
                self.assertEqual(v["test"],"1")
                self.assertGreaterEqual(float(v["fraction"]),.70)
                self.assertLessEqual(float(v["height_mm"]),16.)
            self.assertEqual(a["case"],b["case"])
            f=c.scan.frame(c.scan.restore(a))
            self.assertAlmostEqual(float(a["BL"]),f["BL"])
