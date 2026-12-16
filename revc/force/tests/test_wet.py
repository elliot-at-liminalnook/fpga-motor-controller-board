"""A correct net load need not bound solid force or imply successful release."""
from dataclasses import replace
import json,unittest
from pathlib import Path
import numpy as np
from revc.held import digest,Mismatch
from .. import EVIDENCE,GF,wet_trials as t
from .test_wrist_stage import rows

w=t.w


class Liquid(unittest.TestCase):
    def test_force_limits_and_independent_work(self):
        p=w.Bridge()
        h=np.linspace(0.,p.length,10001)
        for v in (p,t.NECK,replace(p,method="approx")):
            self.assertLess(v.bond,.01)
            self.assertEqual(v.force(v.length),0.)
            self.assertAlmostEqual(float(v.force(0.)),v.maximum,places=12)
            self.assertTrue(np.all(np.diff(v.force(h))<=0.))
        self.assertAlmostEqual(p.maximum/GF,.081685,places=6)
        z=replace(p,method="approx")
        d=z.length
        u=np.sqrt(2.*z.liquid/(np.pi*z.R))
        expected=z.maximum*(d-np.hypot(d,u)+u)
        self.assertAlmostEqual(z.rupture_work()/expected,1.,places=11)
        self.assertAlmostEqual(t.NECK.length*1.e6,926.5,delta=.1)
        with self.assertRaises(Mismatch):replace(p,volume=0.).line()
        with self.assertRaises(Mismatch):replace(p,degrees=55.).line()

    def test_build_and_balance(self):
        m=json.loads((EVIDENCE/"wet.json").read_text())
        self.assertEqual(m["seed"],t.SEED)
        self.assertEqual(m["inputs"],w.files()|dict(procedure=digest(Path(t.__file__)),
                         family=digest(Path(t.study.__file__))))
        results=rows("wet")
        self.assertEqual(len(results),354)
        self.assertEqual(len(results),sum(len(d["signals"]) for d in m["runs"]))
        for x in results:
            self.assertLess(float(x["impulse_nNs"]),1.e-6)
            self.assertLess(float(x["balance_uJ"]),.012)
            self.assertAlmostEqual(float(x["solid_gf"]),
                     float(x["liquid_gf"])+float(x["delivered_gf"]),places=7)
            if x["residual_nJ"]:self.assertLess(abs(float(x["residual_nJ"])),.023)

    def test_dry_replay_and_sign(self):
        h=t.study.strategy(w.a.upright(1,t.SEED)[0],1,"mirror",.10,t.SEED)
        old,u,_=w.a.absolute(h)
        b,v,_=w.run(h,t.DRY)
        for k in old:self.assertEqual(old[k],b[k])
        for k in u:np.testing.assert_array_equal(u[k],v[k])
        r,q,_=w.run(h)
        self.assertGreater(r["solid_gf"],r["delivered_gf"]+.08)
        self.assertLess(np.min(q["force"]),0.)
        self.assertTrue(np.all(q["solid"]>=0.))
        self.assertAlmostEqual(max(q["liquid"]),t.BASE.maximum,places=8)
        self.assertEqual(r["torn"],1)

    def test_pressure_cannot_confirm_release(self):
        e=rows("wet")
        for name,expected in (("dry",30),("water",0),("small",28)):
            items=[x for x in e if x["family"]==name and x["surface"]=="smooth"]
            self.assertEqual(len(items),30)
            self.assertEqual(sum(int(x["full"]) for x in items),30)
            self.assertEqual(sum(int(x["solid_ok"]) for x in items),expected)
        first=[x for x in e if x["family"]=="wet_large"]
        last=[x for x in e if x["family"]=="deeper"]
        self.assertEqual(len(first),36)
        for x,y in zip(first,last,strict=True):
            self.assertEqual((x["low_word"],x["false_open"],x["free"]),("1","1","0"))
            self.assertGreater(float(x["late_net_gf"]),.006)
            self.assertEqual((y["deep_word"],y["free"]),("1","1"))
            self.assertEqual(float(y["late_net_gf"]),0.)
            self.assertEqual(x["close_gf"],y["close_gf"])
            self.assertEqual(x["peak_before_gf"],y["peak_before_gf"])
            self.assertGreater(float(y["release_um"]),float(x["launch_um"]))
