"""Boundary tests for the dry-surface veto, including ways to fool it."""
import unittest
import subprocess
from pathlib import Path

import numpy as np

from revc import native
from revc.held import digest,Mismatch
from .. import HERE,GF,surface_watch as s,timed_hold as t
from .test_ruler import receipt,choose,rows,signal_check


class Inspector(unittest.TestCase):
    def test_live_and_reconstructed_integer_thresholds(self):
        exe,_=native.compile_native("watch_probe",HERE/"tests/surface.cpp",[s.HEADER])
        records=[]
        goals=[]
        def submit(x,u,expected,goal=.025):
            n=len(u)
            t=np.zeros(n+85)
            t[44:44+n]=goal*GF
            f=np.pad(np.array(u)*GF*1.e-6,(44,41))
            p=np.pad(np.array(x)*1.e-9,(44,41))
            result=s.reconstruct(t,p,f)
            answer=expected[0]+44 if expected[0]>=0 else -1,expected[1]
            self.assertEqual((result["first"],result["code"]),answer)
            records.append(str(len(t))+"\n"+"\n".join(
              f"{a:.17g} {b:.17g} {c:.17g}" for a,b,c in zip(p,f,t,strict=True)))
            goals.append(answer)
        ix=np.arange(860)
        # Toggle one microgram to avoid unrelated stale-word faults.
        u=25000+ix%2
        # Put the position at the compensating displacement for a fixed surface.
        p=np.array([round(v*9.80665/7.5) for v in u])
        submit(p,u,(-1,0))
        submit(p+10000*(ix>400),u,(-1,0))
        submit(p+10001*(ix>400),u,(420,s.TAG*4))
        submit(p-20000*(ix>400),u,(411,s.TAG*4))
        submit(p[:54],np.r_[0,7500,u[2:54]-17500],(-1,0))
        submit(p[:54],np.r_[0,7501,u[2:54]-17500],(1,s.TAG))
        submit(p,np.zeros(len(ix)),(39,s.TAG*2))
        submit(p,u-25000,(-1,0))
        submit(p,u-25000,(-1,0),.05)
        # Slow half gain, then a simultaneous motion reading fault.
        corrupt=u-np.minimum(12500,50*np.maximum(ix-440,0))
        submit(p,corrupt,(603,s.TAG*4))
        fake=p+np.rint((corrupt-u)*9.80665/7.5).astype(int)
        submit(fake,corrupt,(-1,0))
        records.append("1\n0 0 "+repr(.1*GF))
        goals.append((0,1<<24))
        got=subprocess.run([str(exe)],input="\n".join(records)+"\n",text=True,
                           capture_output=True,check=True,timeout=9)
        self.assertEqual([tuple(map(int,x.split())) for x in got.stdout.splitlines()],goals)

    def test_no_mixed_pass_credit(self):
        p=np.zeros(1024)
        g=np.full(1024,.025*GF)
        for fault in (np.zeros_like(g),.1*g,np.r_[g[:100],0.,g[101:]],np.r_[g[:-1],2*g[-1]]):
            with self.assertRaises(Mismatch):s.reconstruct(fault,p,p)
        review=rows("surface_review")
        self.assertEqual(len(review),234)
        for key,count in (("glide",119),("mounted_count",115)):
            part=choose("surface_review",suite=key)
            self.assertEqual(len(part),count)
            for r,raw in zip(part,rows(key),strict=True):
                self.assertEqual((r["case"],r["group"],r["old"]),(raw["case"],raw["group"],raw["trip"]))
                first=int(r["first"])
                trip=int(raw["trip"])
                self.assertEqual(bool(int(r["earlier_or_same"])),first>=0 and (trip<0 or trip>=first))

    def test_preserve_shared_faults_and_nuisance(self):
        nuisance=[v for v in rows("surface_review")
                  if v["earlier_or_same"]==v["passed"]=="1"]
        self.assertEqual([(v["suite"],v["case"]) for v in nuisance],[("mounted_count","65")])
        self.assertEqual(nuisance[0]["code"],str(s.TAG*4))
        def trials(k):return choose("surface_watch",group=k)
        self.assertTrue(all(r["accepted"]=="1" for k in ("normal","high") for r in trials(k)))
        for name in ("zero","scale","one"):
            for v in trials(name):
                self.assertEqual(int(v["mask"]),s.TAG)
                self.assertLessEqual(float(v["delay_ms"]),.10)
                self.assertLess(float(v["pressure_after_gf"]),.028)
        for v in trials("early"):
            self.assertEqual(int(v["mask"]),s.TAG*2)
            self.assertTrue(1.95<=float(v["delay_ms"])<=2.05)
            self.assertEqual(float(v["peak_gf"]),0.)
        for v in trials("fading"):
            self.assertEqual(int(v["mask"]),s.TAG*4)
            self.assertTrue(9.90<=float(v["delay_ms"])<=11.30)
        self.assertEqual(sum(float(v["peak_gf"])>.0375 for v in trials("fading")),2)
        for name in ("already_half","joint"):
            for v in trials(name):
                self.assertEqual((v["trip"],v["independent_trip"]),("-1","-1"))
                self.assertGreater(float(v["peak_gf"]),.045)
        for name in ("normal","scale","fading"):
            before,=choose("surface_watch",group=name,device=0)
            after,=trials(name+"_fine")
            self.assertEqual(before["mask"],after["mask"])
            self.assertEqual(before["accepted"],after["accepted"])
            self.assertLess(abs(float(before["peak_gf"])-float(after["peak_gf"])),.001)

    def test_all_faults_have_a_matching_configuration(self):
        m=signal_check(self,s.cases(),"surface_watch",39)
        self.assertEqual(m["secondary"],digest(Path(s.__file__)))
        self.assertEqual(m["inspector"],digest(s.HEADER))
        for i in (0,1,16,19):
            present=choose("surface_watch",device=i)
            self.assertTrue({"normal","high","early","one","scale","zero","fading","already_half","joint"}
                          <={x["group"] for x in present})
            for row in present:
                flag=int(row["mask"])&(s.TAG*7)
                if flag:
                    self.assertEqual(int(row["monitor_code"]),flag)
                    self.assertEqual(int(row["monitor_first"]),int(row["trip"]))
                if int(row["trip"])>=0:
                    self.assertEqual(row["accepted"],"0")
                if int(row["injection"])>=0:
                    self.assertGreaterEqual(int(row["injection"]),20*float(row["time_ms"]))


class Duration(unittest.TestCase):
    def test_shorter_window_keeps_prior_history(self):
        m=signal_check(self,t.cases(),"timed_hold",86)
        self.assertEqual(m["timing"],digest(Path(t.__file__)))
        for raw,r in zip(rows("timed_hold"),rows("timed_comparison"),strict=True):
            label=r["group"]
            self.assertEqual((label,r["device"],r["accepted"]),(raw["group"],raw["device"],raw["accepted"]))
            before,=choose("timed_hold" if r["matched"]=="long_interval" else "glide",
                           group=r["matched"],device=r["device"])
            self.assertEqual(before["accepted"],r["reference"])
            self.assertEqual(float(raw["close_ms"])-float(raw["time_ms"]),float(r["duration_ms"]))
            self.assertLessEqual(float(raw["close_ms"]),710.)
            self.assertAlmostEqual(float(raw["peak_gf"])-float(before["peak_gf"]),float(r["change_peak_gf"]),8)
            self.assertEqual(raw["interval"],raw["interpreted"])
            self.assertGreater(int(r["channels"]),80)
            if label.startswith("short"):self.assertEqual(int(r["prefix"]),13000)
            if label.startswith("overlap"):self.assertEqual(int(r["prefix"]),8080)
            if label=="critical":self.assertEqual(raw["steps"],"2")
