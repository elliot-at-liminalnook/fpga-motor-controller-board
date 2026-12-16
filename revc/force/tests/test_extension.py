"""Independent checks of travel plausibility and unavoidable blind spots."""
import subprocess
from pathlib import Path
import unittest

import numpy as np
from revc import native
from revc.held import Mismatch,digest
from .. import GF,HERE,EVIDENCE,extension as ext
from .test_ruler import rows,choose,receipt,signal_check


class Loading(unittest.TestCase):
    def test_motion_versus_indication(self):
        exe,_=native.compile_native("extent",HERE/"tests/extension.cpp",[ext.HEADER])
        vectors=[]
        expected=[]
        def add(position,force,ix=None):
            x,f=np.array(position)*1.e-9,np.array(force)*1.e-6*GF
            u=np.full_like(x,.025*GF)
            u[:10]=0.
            u[-12:]=-GF
            watch=ext.readback(u,x,f)
            if ix is not None:
                self.assertEqual(watch["first"],ix)
            vectors.append(str(len(x))+"\n"+"\n".join(f"{a:.17g} {b:.17g} {c:.17g}"
                         for a,b,c in zip(x,f,u,strict=True)))
            expected.append(watch["first"])
            return watch
        j=np.arange(500)
        a=np.full(j.shape,6000)
        # Two extra counts on this ruler may still be rounding at both edges.
        eq=add(6350*(j>=50),a,-1)
        self.assertEqual(eq["at"],29)
        add(6351*(j>=50),a,69)
        add(12700*(j>=50),a,60)
        add(12700*(j>=50),a-1,-1)
        # With a 6.25 N/m spring the assumed 6,000 microgram-force
        # consumes exactly 9,414.384 nm. Force scaling is separate.
        b=6100+40*j
        x=9.80665/6.25*b
        add(x,b,-1)
        while_rising=add(x,b//2)
        self.assertGreater(while_rising["first"],while_rising["at"])
        # A matched loss of sensitivity and indicated travel can escape.
        add(.5*x,b//2,-1)
        # Deflection and indicated force fall together, then force alone.
        x=np.where(j<100,80000,70000)
        f=np.where(j<100,30000,28000)
        f[j>=230]=23000
        check=add(x,f)
        self.assertGreater(check["first"],230)
        self.assertEqual(check["start_only"],-1)
        rng=np.random.default_rng(51129)
        for _ in range(12):
            x=3000*j//80+20*rng.standard_normal(len(j))
            add(3175*np.rint(x/3175),x*rng.uniform(.23,1.)+5200+rng.normal(0.,120.,len(x)))
        got=subprocess.run([str(exe)],input="\n".join(vectors)+"\n",text=True,
                           capture_output=True,check=True,timeout=10)
        self.assertEqual([int(v) for v in got.stdout.split()],expected)
        with self.assertRaises(Mismatch):
            ext.readback(np.r_[np.ones(30),0.,1.],a[:32],a[:32])

    def test_source_trials_and_veto(self):
        m=signal_check(self,ext.cases(),"extension",54)
        self.assertEqual(m["progress"],digest(Path(ext.__file__)))
        self.assertEqual(m["guard_early"],digest(ext.HEADER))
        self.assertEqual(m["inspector"],digest(ext.s.HEADER))
        past=receipt("surface_watch")["cases"]
        for k in ("normal","high"):
            for row in choose("extension",group=k):
                old,=[q for q in past if q["group"]==k and q["device"]==int(row["device"])]
                now=m["cases"][int(row["case"])]
                self.assertEqual(old["signals"],now["signals"])
        for row in rows("extension"):
            trip=int(row["trip"])
            flag=int(row["extension_first"])
            self.assertEqual(bool(int(row["mask"])&ext.CODE),0<=flag==trip)
            if int(row["injection"])>=0 and trip>=0:self.assertGreaterEqual(trip,int(row["injection"]))
            self.assertLessEqual(float(row["position_error_count"]),1.e-6)
            self.assertEqual(int(row["before_limit"]),int(float(row["above_ms"])==0.))
            self.assertEqual(int(row["before_limit"]),int(float(row["peak_gf"])<=1.5*float(row["target_gf"])))
            if trip<0:self.assertEqual(row["late_frames"],"")
            if row["accepted"]=="1":self.assertEqual(trip,-1)

    def test_no_credit_for_replay_only(self):
        header=receipt("extension_review")
        self.assertEqual(header["method"],digest(Path(ext.__file__)))
        suite=rows("extension_review")
        self.assertEqual(len(suite),359)
        for s in ("mounted_count","glide","timed_hold","surface_watch"):
            self.assertEqual(header[s],[digest(EVIDENCE/(s+k)) for k in (".json",".csv")])
            for a,b in zip(choose("extension_review",suite=s),rows(s),strict=True):
                self.assertEqual(a["accepted"],b["accepted"])
                self.assertEqual(a["old"],b["trip"])
                trip,flag=int(a["old"]),int(a["first"])
                self.assertEqual(int(a["earlier"]),int(flag>=0 and (trip<0 or flag<trip)))
