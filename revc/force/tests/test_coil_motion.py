"""Cross-check a wire-only motion vote and keep the cases it misses."""
from io import StringIO
from pathlib import Path
import subprocess
import unittest

import numpy as np
from revc import native
from revc.held import digest,Mismatch
from .. import HERE,GF,coil_motion as m
from .test_ruler import rows,choose,receipt,signal_check


def prepared(lag,missed=0,begin=8050,length=10800):
    # Plant made without calling any project actuator. Exact integrated
    # terminal law. Include speed independent of current to excite all
    # four columns of the design matrix, then quantize carriage position.
    t=np.arange(length)*.00005
    i=.07*np.sin(124*t)+.031*np.sin(2797*t)+.01*np.sin(337*t+.2)
    x=.0018*np.sin(65*t)+.00013*np.sin(494*t+.2)+.009*t
    wire=np.round(i,5)
    volts=2.22*np.diff(x)/m.STEP+4.6*.5*(wire[:-1]+wire[1:])+.0005*np.diff(wire)/m.STEP
    prior=np.maximum(0,np.arange(length)-lag)
    travel=3.175e-6*np.rint(x[prior]/3.175e-6)
    travel[9100:]-=missed*3.175e-6
    return dict(wire_A=wire,measured=wire[prior],position=travel,
               target=.025*GF*(np.arange(length)>=begin),voltage=np.r_[volts,0.])


class Electrical(unittest.TestCase):
    def test_physics_and_veto(self):
        binary,_=native.compile_native("checkcoil",HERE/"tests/coil_motion.cpp",[m.HEADER])
        vectors=StringIO()
        expected=[]
        def push(signals,good=True):
            vectors.write(str(len(signals["position"]))+"\n")
            np.savetxt(vectors,np.array(list(signals.values())).T,fmt="%.17g")
            answer=m.estimate(signals)
            self.assertEqual(answer["calibrated"],int(good))
            expected.append(answer)
            return answer
        for lag in range(4):
            quiet=push(prepared(lag))
            self.assertEqual(quiet["first"],-1)
            self.assertEqual(quiet["lag"],lag)
            self.assertAlmostEqual(quiet["fit_Vs_m"]/1.007,2.22,delta=.004)
            self.assertAlmostEqual(quiet["fit_ohm"]/1.007,4.6,delta=.012)
            self.assertAlmostEqual(quiet["fit_uH"]/1.007,500.,delta=6.)
            self.assertAlmostEqual(quiet["offset_mV"],-3.,delta=.15)
            bad=push(prepared(lag,missed=8))
            self.assertTrue(9100<=bad["first"]<=9113)
            self.assertEqual(push(prepared(lag,missed=-8))["first"],-1)
        for kind in ("early","ambiguous","rank","unmatched"):
            signals=prepared(2,begin=7200 if kind=="early" else 8050)
            if kind=="ambiguous":
                for col in ("wire_A","measured"):signals[col][:]=0.
            if kind=="rank":
                for col in ("wire_A","measured"):signals[col][800:]=0.
            if kind=="unmatched":signals["measured"][4]=2.
            self.assertEqual(push(signals,False)["first"],7200 if kind=="early" else 8050)
        got=subprocess.run([str(binary)],input=vectors.getvalue(),text=True,
                           capture_output=True,check=True,timeout=20)
        for a,row in zip(expected,got.stdout.splitlines(),strict=True):
            first,lag,ready,*coef=row.split()
            self.assertEqual((int(first),int(ready)),(a["first"],a["calibrated"]))
            if int(ready):
                self.assertEqual(int(lag),a["lag"])
                b,c,d,e=map(float,coef)
                values=(1/b,-c/b,-1.e6*d/b,1000.*e/b)
                np.testing.assert_allclose(values,[a[k] for k in
                     ("fit_Vs_m","fit_ohm","fit_uH","offset_mV")],atol=1.e-7,rtol=1.e-8)
        signals=prepared(2)
        signals["target"][9100]=0.
        with self.assertRaises(Mismatch):m.estimate(signals)

    def test_incremental_veto(self):
        src=receipt("coil_review")
        self.assertEqual(src["program"],digest(Path(m.__file__)))
        self.assertEqual(src["veto"],digest(m.HEADER))
        self.assertEqual(len(rows("coil_review")),413)
        for name in ("mounted_count","glide","timed_hold","surface_watch","extension"):
            self.assertEqual(src[name],m.key(name))
            for old,now in zip(rows(name),choose("coil_review",suite=name),strict=True):
                self.assertEqual((old["case"],old["trip"],old["accepted"]),
                                 (now["case"],now["old"],now["accepted"]))
                first,previous=int(now["first"]),int(now["old"])
                self.assertEqual(int(now["earlier"]),int(first>=0 and (previous<0 or first<previous)))

    def test_physical_response(self):
        src=signal_check(self,m.cases(),"coil_motion",38)
        self.assertEqual(src["motion"],digest(Path(m.__file__)))
        self.assertEqual(src["implementation"],digest(m.HEADER))
        prior=receipt("extension")
        for row in rows("coil_motion"):
            trip=int(row["trip"])
            self.assertEqual(bool(int(row["mask"])&m.CODE),0<=trip==int(row["coil_first"]))
            if trip>=0:self.assertEqual(int(row["accepted"]),0)
        matches=rows("coil_comparison")
        self.assertEqual(len(matches),10)
        for pair in matches:
            old=prior["cases"][int(pair["old"])]
            new=src["cases"][int(pair["case"])]
            self.assertEqual(new["stimulus"],old["stimulus"])
            self.assertEqual(int(pair["channels"]),len(new["signals"]))
            self.assertEqual(old["signals"].keys(),new["signals"].keys())
            if int(pair["trip"])<0:self.assertEqual(old["signals"],new["signals"])
            else:self.assertEqual(pair["matched"],pair["trip"])
