"""Keep sensor drift, approach speed and actual force on separate scales."""
from pathlib import Path
import json
import unittest
import numpy as np
from .. import EVIDENCE,drift as d,crawl as c,GF
from revc.held import digest,Mismatch
from .test_wrist_stage import rows


def collect(name):
    return json.loads((EVIDENCE/(name+".json")).read_text())


class Displacement(unittest.TestCase):
    def test_full_span(self):
        x,y=np.random.default_rng(93851).uniform(-1.,1.,(2,10000))*d.SPREAD
        for rho in (0.,.85,.95,1.,-1.):
            v=np.array([d.mirror(a,b,rho) for a,b in zip(x,y)])
            self.assertAlmostEqual(np.corrcoef(x,v)[0,1],-rho,delta=.02)
            self.assertAlmostEqual(np.std(v)/d.SPREAD,1./np.sqrt(3.),delta=.01)
            assert min(v)<-.99*d.SPREAD and max(v)>.99*d.SPREAD
        with self.assertRaises(Mismatch):d.mirror(d.SPREAD,0.,0.)
        with self.assertRaises(Mismatch):d.mirror(0.,0.,1.01)

    def test_receipts(self):
        for name,module,count in (("drift",d,1152),("crawl",c,240)):
            r=collect(name)
            self.assertEqual(r["study"],digest(Path(module.__file__)))
            self.assertEqual(r["seed"],module.SEED)
            self.assertEqual(r["inputs"],d.a.sources())
            self.assertEqual(r["scenarios" if module==d else "family"],digest(Path(d.s.__file__)))
            if module==c:self.assertEqual(r["generator"],digest(Path(d.__file__)))
            table=rows(name)
            self.assertEqual(len(table),count)
            cases=[]
            for trial in r["cases" if module==d else "trials"]:
                for event in trial["signals" if module==d else "logs"]:
                    cases.append(event["case"])
                    self.assertEqual(int(table[cases[-1]]["device"]),trial["device"])
            self.assertEqual(cases,list(range(count)))
            for row in table:
                self.assertLess(float(row["balance_uJ"]),.013)
                self.assertLess(float(row["impulse_nNs"]),1.e-6)
                self.assertLess(float(row["moment_residual_pNs_m"]),1.e-8)

    def test_independence(self):
        t=rows("drift")
        for row in t:
            if row["surface"]=="abrupt":self.assertEqual(row["strict"],"0")
            if row["group"]=="mirrored" and float(row["rho"])==1.:
                self.assertEqual(float(row["worst_um"]),0.)
                self.assertEqual(float(row["drift_gf"]),0.)
            if row["group"]=="reverse":self.assertEqual(row["near_um"],row["far_um"])
        for name,rho,n,limit in (("mirrored",.85,29,-.82),("earlier",.85,38,-.984),
                                 ("mirrored",.95,36,-.947)):
            u=[x for x in t if x["group"]==name and x["surface"]=="smooth" and
                    float(x["rho"])==rho and float(x["target_gf"])==.025]
            self.assertEqual((len(u),sum(int(z["strict"]) for z in u)),(40,n))
            self.assertAlmostEqual(np.corrcoef([[float(x[k]) for x in u]
                            for k in ("near_um","far_um")])[0,1],limit,delta=.001)

    def test_approach(self):
        t=rows("crawl")
        for z in t:
            self.assertEqual(z["surface"],"abrupt")
            self.assertAlmostEqual(float(z["hypothetical_um_s"])*1.e-6*float(z["loss"])/GF,
                                   .075,places=7)
        for label,n,sd in (("fast",0,16.39),("slow",15,21.54),("position",19,1.78),
                 ("drive",15,20.82),("soft",18,3.06),("fine_slow",24,2.05)):
            g=[x for x in t if x["group"]==label]
            self.assertEqual((len(g),sum(int(x["strict"]) for x in g)),(24,n))
            self.assertEqual(sum(int(x["strict_hold"]) for x in g),24)
            self.assertAlmostEqual(np.median([float(y["std_um_s"]) for y in g]),sd,delta=.01)
        self.assertGreater(max(float(x["peak_gf"]) for x in t),1.)
