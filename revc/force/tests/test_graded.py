"""Compare a graded support to independent elements at different heights."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

from revc.native import CXX
from revc.held import Mismatch
from ..finger import run,schedule,balance
from ..grip_drive import FACE,TRAVEL
from ..inverse import archived,issue
from ..profiles import TUNING,setup,STAGES
from ..strength import replay
from ..plate import Support,balance as reaction


class GradedTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with TemporaryDirectory() as scratch:
            binary=Path(scratch)/"graded"
            source=Path(__file__).with_name("graded.cpp")
            subprocess.run([*CXX,"-o",binary,source],check=True)
            cls.rows=subprocess.check_output([binary],text=True).splitlines()

    def test_direction_reversal_and_energy(self):
        # Integrate over the gap of each independent spring. Probability
        # density in normalised closure height u is 3*u^2 for this design.
        k=180000.
        h=.0003
        n=0
        for line in self.rows:
            if not line.startswith("substep"): continue
            n+=1
            a,b,force,energy=map(float,line.split()[1:])
            breakpoints=[f/h for f in {a,b} if 0.<f<h]
            def work(u):
                return .5*k*3.*u*u*max(0.,b-u*h)**2
            def mean(u):
                x,y=max(0.,a-u*h),max(0.,b-u*h)
                value=k*x if a==b else .5*k*(y*y-x*x)/(b-a)
                return 3.*u*u*value
            self.assertAlmostEqual(quad(work,0.,1.,points=breakpoints)[0],energy,places=14)
            self.assertAlmostEqual(quad(mean,0.,1.,points=breakpoints)[0],force,places=10)
        self.assertEqual(n,49)

    def test_forecast_uses_only_nominal_curves(self):
        n=0
        for line in self.rows:
            if not line.startswith(("motion","uniform")): continue
            s=Support(stiffness=180000.,gap=.00019,ramp=.0003,
                      order=4 if line.startswith("motion") else 2)
            n+=1
            f,d=map(float,line.split()[1:])
            cord=brentq(lambda x:600.*x+400000.*x*x-f,0.,.1,xtol=1.e-14)
            face=brentq(lambda x:25.*x+900.e6*x**3+s.at(x)-f,0.,.02,xtol=1.e-14)
            self.assertLess(abs(d-cord-face),2.e-12)
        self.assertEqual(n,322)

    def test_reject_inconsistent_models(self):
        u=schedule(.002,surface=.1)
        with self.assertRaises(Mismatch): run(u,dict(face_grade=1.))
        with self.assertRaises(Mismatch): run(u,FACE|dict(face_grade=2.))
        with self.assertRaises(Mismatch): run(u,FACE,TRAVEL|dict(plan_grade=1.,plan_support=0.))
        with self.assertRaises(Mismatch): Support(order=3)

    def test_correct_inverse_preserves_travel_at_engagement(self):
        turns=[[float(v) for v in row.split()[1:]] for row in self.rows if row.startswith("turn")]
        self.assertEqual(len(turns),3)
        for f,w,z in turns:
            cord=brentq(lambda x:600.*x+400000.*x*x-f,0.,.1,xtol=1.e-15)
            self.assertAlmostEqual(w-cord,.00019,places=13)
            self.assertAlmostEqual(z-cord,.00019,places=13)
        self.assertEqual(len(archived("grip_examples")),64)
        self.assertGreater(max(r["missing_um"] for r in issue()),100.)

    def test_axis_curve_integrates_the_same_contact_area(self):
        for profile in (-1,1):
            s=Support(order=4,profile=profile,stiffness=180000.,gap=.00019,ramp=.00030)
            for z in (.00019,.00027,.00039,.00049,.00084):
                f=s.normal(z)
                d=reaction((0.,z,0.),s,f,0.,0.,4096,8,True)
                self.assertLess(max(abs(d["residual"])),.0001)

    def test_almost_static_through_full_engagement(self):
        # A tiny step that straddles full support should approach the
        # tangent to the last linear branch from either direction.
        values=[float(row.split()[-1]) for row in self.rows if row.startswith("cross")]
        self.assertEqual(len(values),4)
        self.assertLess(max(map(abs,values)),2.e-13)
        q=setup(10.5,STAGES["shaped"])
        y,w=replay(0,q,TUNING)
        self.assertEqual(w["refine"],1)
        self.assertGreater(max(y.carrier-y.finger),w["face_knee"]+w["face_ramp"])
        self.assertLess(max(abs(balance(y))),1.e-8)

    def test_free_release_work(self):
        for visc in (0.,.8):
            w=FACE|dict(face_grade=1.,face_mass=.003,face_dash=0.,face_visc=visc,
               face_stiff=161000.,series=3000.,magnet=0.,viscous=0.,load_mass=.012,
               inertia=.000002,radius=.04,ratio=4.,extension=.004,refine=4.)
            y=run(schedule(.02,surface=.05),w,dict(drive=0.))
            z=y.carrier-y.finger
            self.assertGreater(max(z),w["face_knee"]+w["face_ramp"])
            self.assertLess(min(z),0.)
            self.assertLess(max(abs(balance(y))),1.e-10)
            self.assertTrue(np.all(np.diff(y.layer_J)>=0.))
            self.assertEqual(y.layer_J[-1]>0.,visc>0.)


if __name__=="__main__":
    unittest.main()
