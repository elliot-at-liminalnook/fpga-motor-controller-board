"""Independent signal, timing, negative protocol and identifiability checks."""
import csv
import json
import math
import unittest
from dataclasses import replace

import numpy as np

from revc.held import Mismatch,digest
from .. import EVIDENCE
from .. import elbow as o,elbow_guard as g,estimate_load as load,elbow_grid as grid


def rows(filename):
    return list(csv.DictReader((EVIDENCE/filename).read_text().splitlines()))


class Elbow(unittest.TestCase):
    def test_separate_point_masses(self):
        # Sum Newton forces for unrelated masses and radial motion. Compare
        # with an accelerometer at a single point. No plant equations used.
        r=np.array([.019,.071,.152,.160])
        mass=np.array([.2,.1,.16,.065])
        h=r@mass
        star=(r*r)@mass/h
        alpha=75.
        w=-13.
        phi=.33
        normal=np.array([math.cos(phi),math.sin(phi)])
        tangent=np.array([-math.sin(phi),math.cos(phi)])
        base=np.array([16.,o.G+1.])
        a=base+r[:,None]*(alpha*tangent-w**2*normal)
        estimate=h*tangent@(base+star*(alpha*tangent-w**2*normal))
        arm=mass[:,None]*a
        moment=r@(arm@tangent)
        self.assertAlmostEqual(moment,estimate,places=12)
        self.assertLess(star,max(r))
        self.assertGreater(star,h/sum(mass))
        self.assertGreater(abs(h*tangent@(base+r[-1]*alpha*tangent)-moment),.01)

    def test_signal_closure_preserves_external_load(self):
        book=json.loads((EVIDENCE/"percussion.json").read_text())
        self.assertEqual(book["archived"],48241)
        cases=o.cases()
        self.assertEqual(len(cases),55)
        # The original 50 us reconstruction missed the trial criterion in
        # precisely one trajectory. Retain it, then require the independent
        # finer observation to meet the criterion in that same trajectory.
        misses=[key for key,x in cases.items() if float(x["peak_error_N"])>=.0001]
        self.assertEqual(misses,["local_fast"])
        fine=rows("elbow_convergence.csv")
        coarse=next(q for q in fine if q["case"]=="local_fast" and q["n"]=="1")
        self.assertGreater(float(coarse["peak_N"]),.0001)
        self.assertGreater(int(coarse["worst_frame"]),int(coarse["trip"]))
        refined=[d for d in fine if d["n"]=="20"]
        self.assertEqual(len(refined),4)
        self.assertLess(max(float(x["peak_N"]) for x in refined),.0001)
        self.assertLess(max(float(x["before_N"]) for x in fine),.0001)
        self.assertAlmostEqual(float(cases["extras_other"]["estimate_N"]),3.,places=5)
        self.assertEqual(float(cases["extras_other"]["true_N"]),0.)
        self.assertAlmostEqual(float(cases[o.CAL]["point_mm"]),154.1841,places=4)
        self.assertNotIn(o.CAL,grid.TRIALS)

    def test_bridge_filter_quadrature(self):
        # Independently integrate a triangular density and a third boxcar
        # then the exponential. Check the polynomial shortcut.
        x=np.array([.01,.3,.62,1.,1.3,2.,2.7,3.,4.4,6.])
        dt=1./1024.
        box=np.ones(1024)*dt
        z=np.convolve(np.convolve(box,box),box)
        step=(np.arange(len(z))+1.5)*dt
        tau=.00004
        expected=np.maximum(0.,1.-np.exp((step-x[:,None])*o.PERIOD/tau))@z
        got=o.cdf3pole(o.PERIOD*x,tau)
        np.testing.assert_allclose(got,expected,atol=1.e-6,rtol=0.)
        self.assertAlmostEqual(o.cdf3(np.asarray([1.5*o.PERIOD]))[0],.5)

    def test_delivery_precedes_use(self):
        for d in (o.Device(phase=0.),o.device(1),o.device(2)):
            for tag in ("bridge","accel"):
                x=np.zeros(1000)
                x[50:]=1.
                a=o.sample(x,400,d,tag)
                t=(np.arange(400)+d.phase)*o.PERIOD
                self.assertEqual(max(abs(a[t<51*o.DT])),0.)
                self.assertAlmostEqual(a[-1],1.)
                self.assertGreaterEqual(min(np.diff(a)),-1.e-8)
        with self.assertRaises(Mismatch):o.sample(x,400,replace(d,shift=-.1),"bridge")

    def test_constant_acceleration_is_ambiguous(self):
        t=np.arange(480)*o.PERIOD
        a=np.full_like(t,o.G)
        f=load.Frame(t,.25*a,a,a,t<0.)
        self.assertIsNone(load.fit(f,"simple",load.EARLY))
        self.assertIsNone(load.fit(f,"elastic",load.LATE))

    def test_identification_uses_past_only(self):
        t=np.arange(480)*o.PERIOD
        a=o.G+np.where(t>.012,np.sin(700*t),0.)
        force=1.+.25*a
        trial=load.Frame(t,force,a,a,t<0.)
        est=load.fit(trial,"simple",load.EARLY)
        z=t>load.EARLY
        x=replace(trial,output=force+1000.*z,tip_a=a-100.*z,clip=z)
        future=load.fit(x,"simple",load.EARLY)
        self.assertAlmostEqual(future["grams"],250.)
        self.assertEqual(future["grams"],est["grams"])
        self.assertAlmostEqual(future["static"],1.)
        self.assertGreater(max(abs(future["residual"])),100.)

    def test_elbow_calibration_and_failure_envelopes(self):
        x={(r["method"],r["case"]):r for r in rows("elbow_grid.csv")}
        for k in ["reserve","tip","delay25","worse"]:
            self.assertEqual(int(x[k,"region_fast"]["false_alarm"]),grid.N)
        self.assertEqual(int(x["learned","region_fast"]["false_alarm"]),0)
        self.assertEqual(int(x["learned","slow_free_load"]["false_alarm"]),grid.N)
        self.assertEqual(int(x["weighed","slow_free_load"]["false_alarm"]),0)
        self.assertLess(float(x["learned","region_fast"]["worst_N"]),.6)
        self.assertEqual(int(x["learned","fast_24"]["already"]),0)
        self.assertEqual(int(x["learned","fast_24"]["detected"]),grid.N)

    def test_cable_fit_and_changing_load(self):
        x={(v["method"],v["case"],int(float(v["span_ms"]))):v for v in rows("estimate_load.csv")}
        base=x["simple","cargo_both0",6]
        self.assertLess(abs(float(base["estimated_g"])-250.),2.)
        self.assertLess(abs(float(base["force_N"])-1.),.01)
        self.assertEqual(int(x["simple","cargo_change400",6]["consistent"]),0)
        self.assertEqual(int(x["simple","cargo_change650",6]["consistent"]),load.SAMPLES)
        self.assertEqual(int(x["elastic","cargo_change650",36]["consistent"]),0)
        self.assertLess(abs(float(x["elastic","cargo_spring1",36]["spring"])-5000.),20.)


class AdditionalVeto(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.context=g.compiled()
        cls.library=staticmethod(cls.context.__enter__())

    @classmethod
    def tearDownClass(cls):
        cls.context.__exit__(None,None,None)

    def setUp(self):
        self.tune=g.get_weights(o.Coefficients((o.NOMINAL,0.,0.,0.,0.,0.)))
        t=(np.arange(200)+.4)*o.PERIOD
        y=o.Packet(t,np.zeros(len(t)),np.zeros(len(t)),t<0.)
        self.idle=g.messages(y)

    def run_words(self,claim=-1,wait=10):
        return self.library(self.tune,480,self.idle,claim,wait)[0]

    def test_no_claim_needs_no_effect(self):
        self.assertEqual(self.run_words()[:2],(-1,0))
        self.assertEqual(self.run_words(300)[:2],(310,4))
        self.assertEqual(self.run_words(300,0)[:2],(300,4))
        self.assertEqual(self.run_words(301)[:2],(301,7))
        self.assertEqual(self.run_words(10)[:2],(10,7))

    def test_missing_duplicate_invalid_and_rail(self):
        for col,val,cause in [(1,69,1),(2,4473925,6),(3,-32769,6),(4,0,1)]:
            original=self.idle[70,col]
            self.idle[70,col]=val
            self.assertEqual(self.run_words()[:2],(self.idle[70,0],cause))
            self.idle[70,col]=original
        j=self.idle[69,0]
        self.idle=np.delete(self.idle,70,axis=0)
        self.assertEqual(self.run_words()[:2],(j+3,2))

    def test_negative_and_positive(self):
        self.idle[120:,2]=int(.4/o.LSB)
        j=self.idle[120,0]
        self.assertEqual(self.run_words()[:2],(j+10,3))
        self.assertEqual(self.run_words(300)[:2],(-1,0))
        self.idle[120:,2]*=-1
        self.assertEqual(self.run_words()[:2],(j,5))

    def test_altered_gain_with_invalid_range_denies(self):
        for v in (np.iinfo(np.int32).min,0,200):
            self.tune[0]=v
            self.assertEqual(self.run_words()[:2],(0,1))

    def test_scaled_result_and_negative_cases(self):
        meta=json.loads((EVIDENCE/"elbow_guard.json").read_text())
        self.assertEqual(meta["sources"]["effect.h"],digest(g.WATCH/"effect.h"))
        a=rows("elbow_guard.csv")
        self.assertEqual(len(a),3440)
        self.assertLess(max(float(x["error_N"]) for x in a),.0003)
        selected=[x for x in a if x["change"]=="test" and x["wait"]=="10"]
        for name,cause in [("region_fast",0),("slow_36",0),("wall_both_blind_2790_1",3),
                         ("air_shared_fake_2790_1",4),("sweep_missing",3)]:
            states=[int(y["cause"]) for y in selected if y["case"]==name]
            self.assertEqual(states,[cause]*g.DEVICES)

    def test_stopping_can_increase_the_peak(self):
        trials=rows("elbow_cut.csv")
        self.assertEqual(len(trials),23)
        self.assertTrue(all(int(x["cut"])==int(x["denied"])+2 for x in trials))
        cold=next(x for x in trials if x["case"]=="fast_24")
        self.assertGreater(float(cold["same_span_N"]),float(cold["prior_N"])+30.)
        blind=next(x for x in trials if x["case"]=="slow_old")
        self.assertLess(float(blind["same_span_N"]),.2*float(blind["prior_N"]))
        air=[x for x in trials if x["case"]=="air_shared_fake_2790_1"]
        self.assertEqual({int(x["cut"]) for x in air},{2792,2802})
        self.assertGreater(max(float(x["winding_A"]) for x in air),19.)
        self.assertLess(max(float(x["balance_J"]) for x in trials),1.e-8)
