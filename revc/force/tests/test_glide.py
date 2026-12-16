"""Verify the force history, servo trajectory and disqualifying cases."""
from dataclasses import replace
from pathlib import Path
import unittest

import numpy as np
from revc.held import digest,Mismatch
from .. import HERE,EVIDENCE,glide as g,mounted_count as f,residual as r,shop
from .test_ruler import signal_check,choose,receipt,rows


class Approach(unittest.TestCase):
    def check_meta(self,meta):
        self.assertEqual(meta["fusion"],digest(Path(f.x.__file__)))
        self.assertEqual(meta["schedule"],digest(Path(f.__file__)))
        self.assertEqual(meta["price"],digest(shop.FILES["lines"]))
        self.assertEqual(meta["bench"],digest(Path(f.bench.__file__)))
        self.assertEqual(meta["mass_g"],80.)
        self.assertEqual(meta["seed"],f.SEED)
        self.assertLess(shop.bill("probe")["local_g"],meta["mass_g"])
        self.assertGreater(shop.bill("probe")["local_g"],meta["mass_g"]-1.)

    def test_no_credit_for_a_blocked_visit(self):
        meta=signal_check(self,f.cases(),"mounted_count",115)
        self.check_meta(meta)
        t=rows("mounted_count")
        for tag,n in (("raw25",9),("fused25",10),("fine25",10),("fused50",13)):
            match=choose("mounted_count",group=tag)
            self.assertEqual(len(match),16)
            self.assertEqual(sum(int(a["accepted"]) for a in match),n)
        for v in t[93:106]:
            self.assertEqual((v["trip"],v["mask"]),("654","256"))
            if int(v["injection"])>=0:self.assertLess(int(v["trip"]),int(v["injection"]))
        self.assertEqual([v["accepted"] for v in t[80:85]],["1","1","0","0","0"])
        self.assertEqual([v["mask"] for v in t[82:84]],["262144","262144"])
        self.assertEqual((t[85]["trip"],t[85]["mask"]),("13072","4"))
        for i in (86,87,92):
            self.assertEqual((t[i]["trip"],t[i]["accepted"]),("-1","0"))
            self.assertGreater(float(t[i]["peak_gf"]),.12 if i!=92 else .24)

    def test_independent_speed_reference(self):
        for n,ramp in ((5800,400),(5800,1600),(7000,1600)):
            u=g.path(n,ramp)
            self.assertAlmostEqual(u[-1],.08,13)
            self.assertAlmostEqual(u[ramp],.04*ramp/(n-ramp),14)
            self.assertAlmostEqual(max(np.diff(u)),.08/(n-ramp),14)
            self.assertTrue(np.all(np.diff(u)>0.))
            np.testing.assert_allclose(u+u[::-1],.08,atol=1.e-13,rtol=0.)
            expected=1.5*.08/(ramp*(n-ramp)*g.TICK**2)
            self.assertAlmostEqual(max(np.diff(u,2))/g.TICK**2,expected,delta=expected*5.e-6)
        t,*_=g.job(2)
        with self.assertRaises(Mismatch):replace(t.spec,edge=1000).line()
        with self.assertRaises(Mismatch):replace(t.spec,duration=5900).line()


class Balance(unittest.TestCase):
    def test_elastic_drag_and_acceleration_sign(self):
        dt=.0002
        t=np.arange(20)*dt
        d=.0001+.002*t
        w=.12*t
        f=r.frame_forces(10.,.03,.002,d,w,dt)
        expected=np.vstack([10.*(.0001+.002*(t[1:]-.5*dt)),0*t[1:]+.00006,0*t[1:]-.00024])
        np.testing.assert_allclose(f,expected,atol=1.e-15,rtol=0.)
        terms=np.stack((2*t,-t,.5*t))
        np.testing.assert_allclose(r.contribution(terms,1.5*t),[4/3,-2/3,1/3])
        self.assertEqual(r.contribution(terms,0*t),[None]*3)

    def test_reconstructed_contact_windows(self):
        meta=receipt("residual")
        self.assertEqual(meta["method"],digest(Path(r.__file__)))
        audit=rows("residual")
        self.assertEqual(len(audit),316)
        summary=rows("residual_summary")
        for key in r.FILES:
            self.assertEqual(meta[key],[digest(EVIDENCE/(key+end)) for end in (".json",".csv")])
            analysis=[v for v in audit if v["source"]==key]
            original=rows(key)
            self.assertEqual(sum(int(v["n"]) for v in summary if v["source"]==key),len(original))
            for line,obs in zip(original,analysis,strict=True):
                for k in ("case","group","device","accepted"):
                    self.assertEqual(line[k],obs[k])
                if line["accepted"]=="1":
                    self.assertEqual(obs["linear"],"1")
                    self.assertLess(float(obs["reconstruction_mgf"]),.05)
                    self.assertEqual(int(obs["lost_frames"]),0)
                if obs["linear"]=="1" and obs["damping_share"]:
                    shares=sum(float(obs[k+"_share"]) for k in ("elastic","damping","acceleration"))
                    self.assertLessEqual(abs(1.-shares)*float(obs["force_sd_mgf"]),
                                         float(obs["reconstruction_mgf"])+1.e-5)
                self.assertLessEqual(float(obs["whole_free_ms"]),int(obs["lost_frames"])*.05+1.e-7)
        special=[v for v in audit if v["source"]=="mounted_count" and v["case"]=="36"][0]
        self.assertGreater(int(special["lost_frames"]),800)
        self.assertGreater(float(special["whole_free_ms"]),34.)
        self.assertEqual(special["accepted"],"0")


class Response(unittest.TestCase):
    def test_hold_and_counterexamples(self):
        m=signal_check(self,g.cases(),"glide",119)
        self.assertEqual(m["glide"],digest(Path(g.__file__)))
        self.assertEqual(m["clock"],receipt("mounted_count")["clock"])
        self.assertEqual(m["kit"]["witness.hpp"],digest(HERE/"wrist/witness.hpp"))
        t=rows("glide")
        for x in t:
            self.assertLess(float(x["clock_fs"]),2.)
            self.assertLess(float(x["command_nrad"]),10.)
            self.assertLessEqual(int(x["command_codes"]),1)
        for tag,n,total in (("original",2,5),("original_interval",3,5),("same_time",15,16),
                ("double_load",16,16),("same_speed",11,16),("interval",16,16),
                ("fresh",8,8),("fresh_interval",8,8),("finer",3,3),("interval_finer",3,3)):
            matched=choose("glide",group=tag)
            self.assertEqual(len(matched),total)
            self.assertEqual(sum(int(x["accepted"]) for x in matched),n)
        # Every shared variable must match, not only pressure or decision.
        past=receipt("mounted_count")["cases"]
        for x in choose("glide",group="original"):
            k=int(x["device"])*4+1
            self.assertEqual(past[k]["group"],"fused25")
            after=m["cases"][int(x["case"])]["signals"]
            for name,sha in past[k]["signals"].items():
                self.assertEqual(after[name],sha)
        for tag in ("interval","fresh_interval"):
            for x in choose("glide",group=tag):
                self.assertEqual(x["time_ms"],"404.0")
                self.assertEqual(x["demand_range_A"],"0.0")
                self.assertLess(float(x["max_error_gf"]),.0042)
                self.assertLess(float(x["base_range_um"]),1.6)
                self.assertEqual(x["interval"],x["interpreted"])
                self.assertGreater(float(x["release_um"]),940.)
        self.assertGreater(float(t[0]["base_range_um"]),39.)
        self.assertLess(float(t[1]["base_range_um"]),1.1)
        self.assertGreater(float(t[0]["demand_range_A"]),4.5)
        self.assertEqual(int(t[0]["codes_h"]),2)
        self.assertEqual(int(t[0]["codes_e"]),2)

    def test_refine_at_fixed_command(self):
        for k,previous in (("interval_finer","interval"),("finer","same_time")):
            for ref in choose("glide",group=k):
                old,=choose("glide",group=previous,device=ref["device"])
                self.assertEqual(old["accepted"],ref["accepted"])
                for col,delta in (("delivered_gf",.0002),("peak_gf",.0015),
                                  ("max_error_gf",.0004)):
                    self.assertAlmostEqual(float(old[col]),float(ref[col]),delta=delta)
        a,b=(choose("glide",group=k,device=9)[0] for k in ("same_time","finer"))
        self.assertGreater(abs(float(a["press_ms"])-float(b["press_ms"])),20.)

    def test_shared_pressure_failure_and_unauthorized_motion(self):
        for i in (0,1):
            def case(tag):
                x,=choose("glide",group=tag,device=i)
                self.assertEqual(int(x["accepted"]),0)
                return x
            for s in ("zero","reverse"):
                x=case(s)
                self.assertEqual((x["trip"],x["mask"],x["independent_trip"]),("13061","524288","13063"))
                self.assertLess(float(x["pressure_after_gf"]),.03)
            for s in ("both","sign","early"):
                x=case(s)
                self.assertEqual(int(x["mask"]),1<<20)
                self.assertGreater(float(x["delay_ms"]),8.)
            for s in ("scale","one","both_unchecked"):
                x=case(s)
                self.assertEqual(x["trip"],"-1")
                self.assertGreater(float(x["pressure_after_gf"]),.05)
            for s,j in (("profile",410),("renewal",8000)):
                x=case(s)
                self.assertEqual(int(x["independent_trip"]),j)
                self.assertEqual(int(x["trip"]),j+2)
                self.assertEqual(float(x["peak_gf"]),0.)
        unmatched,=choose("glide",group="wrong_interval")
        self.assertNotEqual(unmatched["interval"],unmatched["interpreted"])
        self.assertEqual(unmatched["independent_trip"],"6220")
        self.assertLess(int(unmatched["independent_trip"]),20*float(unmatched["time_ms"]))


class TimeAccumulator(unittest.TestCase):
    def test_full_prior_receipt(self):
        from .. import clock_check as c
        from revc.held import data_hash,canonical
        comparisons=rows("clock_check")
        self.assertEqual(len(comparisons),106)
        self.assertEqual(sum(r["n"]=="0" for r in comparisons),74)
        trials=receipt("mounted_count")["cases"][:c.N]
        for t,a in zip(trials,comparisons,strict=True):
            self.assertEqual((t["group"],t["device"],t["case"]),(a["group"],int(a["device"]),int(a["case"])))
            self.assertEqual(data_hash(canonical(t["signals"]).encode()),a["after"])
            self.assertEqual(a["before"]==a["after"],int(a["n"])==0)
            if int(a["n"]):
                self.assertGreaterEqual(int(a["trip"]),0)
                self.assertGreaterEqual(int(a["first"])-int(a["trip"]),285)
            self.assertLess(float(a["base_m"]),8.e-11)
            self.assertLess(float(a["nose_m"]),5.5e-10)
            self.assertLessEqual(float(a["reading_m"]),3.175e-6)
        self.assertTrue(any(float(t["reading_m"])>0. for t in comparisons))

    def test_live_shift_or_wrong_force_is_rejected(self):
        from .. import clock_check as c
        from revc.held import data_hash
        t=receipt("mounted_count")["cases"][0].copy()
        v={k:np.zeros(10) for k in t["signals"]}
        v["trip"][-1]=4.
        t["signals"]={k:data_hash(u.tobytes()) for k,u in v.items()}
        for label in ("force","peak","voltage","decision"):
            b={k:x.copy() for k,x in v.items()}
            b[label][6]=1.e-14
            with self.assertRaises(Mismatch):c.compare(t,b,v)
        b={k:x.copy() for k,x in v.items()}
        b["nose"][4]=1.e-16
        with self.assertRaises(Mismatch):c.compare(t,b,v)
        b["nose"][4]=0.
        b["nose"][5]=1.e-16
        self.assertEqual(c.compare(t,b,v)["first"],5)
