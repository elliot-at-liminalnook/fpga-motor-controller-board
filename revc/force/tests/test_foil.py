"""Check the light guide against beam theory, work balance and a new mesh."""
from dataclasses import replace
import json
import unittest
from pathlib import Path
import numpy as np

from revc.held import need,Mismatch,digest
from .. import EVIDENCE,GF,foil as f,foil_study as u,foil_stage as fs
from .test_wrist_stage import rows


class ThinStrip(unittest.TestCase):
    def test_linear_stiffness(self):
        l=f.Ribbon()
        k=l.k
        self.assertAlmostEqual(k,2.*l.E*l.width*(l.thickness/l.length)**3,10)
        d=1.e-6
        point=f.Point(d)
        q=f.solve(l,point)
        # Small-deflection matrix condensed onto the common centre.
        term=-k*l.length/2.
        expected=k-term**2/l.pitch_rate
        self.assertLess(abs(q["force"]/d-expected),.00001)
        self.assertLess(abs(q["theta"]/d+term/l.pitch_rate),.00001)
        with self.assertRaises(Mismatch):f.solve(replace(l,pitch=0.),point)
        with self.assertRaises(Mismatch):f.solve(l,replace(point,constraint=-100.))

    def test_receipts(self):
        meta=json.loads((EVIDENCE/"foil.json").read_text())
        self.assertEqual(meta["solver"],digest(Path(f.__file__)))
        self.assertEqual(meta["variation"],digest(Path(u.__file__)))
        model=json.loads((EVIDENCE/"foil_stage.json").read_text())
        self.assertEqual(model["test"],fs.source())
        self.assertEqual(model["frame"],digest(Path(fs.r.__file__)))
        self.assertEqual(len(model["cases"]),516)

    def test_independent_motion(self):
        l=f.Ribbon()
        x=f.Point(.00020)
        q=f.solve(l,x)
        self.assertLess(abs(q["dx"]+.60*x.press**2/l.length),.00000002)
        a=f.solve(l,replace(x,offset=.003,lateral=-.6))
        b=f.solve(l,replace(x,offset=.003,lateral=.6))
        self.assertLess(a["force"],q["force"])
        self.assertGreater(b["force"],q["force"])
        self.assertGreater((b["force"]-a["force"])/GF,.035)

    def test_energy(self):
        series=rows("foil_cases")
        self.assertEqual(len(series),147)
        self.assertLess(max(abs(float(a["mesh_gf"])) for a in series),1.e-6)
        self.assertLess(max(abs(float(a["balance_gf"])) for a in series),.00005)
        self.assertLess(max(float(a["buckle_fraction"]) for a in series),.24)

    def test_torsion(self):
        l=f.Ribbon()
        a,b=l.width,l.thickness
        n=np.arange(1,500,2,dtype=float)
        # Series solution for Saint-Venant torsion of a rectangle.
        j=a*b**3/3.*(1.-192.*b/(a*np.pi**5)*sum(np.tanh(n*np.pi*a/(2.*b))/n**5))
        predicted=2.*j*l.E/(2.*(1.+l.poisson)*l.length)
        residual=l.roll_rate-l.k*(l.pitch*a/(2.*b))**2
        self.assertLess(abs(residual/predicted-1.),.0001)

    def test_physical_and_indicated_outcomes(self):
        z=rows("foil_stage")
        for name,mode,want in (("cross","edge",0),("axis","edge",60),
                ("cross","both",60),("cross","bridge",60),("fast","edge",38)):
            sample=[a for a in z if a["status"]==mode and a["group"]==name and a["law"]=="smooth"]
            self.assertEqual(len(sample),60)
            self.assertEqual(sum(int(x["calibrated_pass"]) for x in sample),want)
        self.assertEqual(sum(int(a["false_pass"]) for a in z if a["group"]=="cross" and
                                  a["status"]=="edge" and a["law"]=="smooth"),60)
        hard=[a for a in z if a["law"]=="abrupt" and a["group"]=="axis"]
        self.assertEqual(sum(int(a["all_tests"]) for a in hard),1)
        self.assertGreater(max(float(a["initial_gf"]) for a in hard),11.)
