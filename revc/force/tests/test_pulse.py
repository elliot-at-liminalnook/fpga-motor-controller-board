"""Independent virtual work, momentum and time resolution checks."""
from dataclasses import replace
import unittest
import numpy as np
from scipy.integrate import solve_ivp

from ..annulus import SHEET,fit
from ..rim import Pad,Rim
from ..vent import VENT,air
from ..crown import PAIR
from ..pulse import measure,exact,SEED,linearize,BUMP
from ..finger import FS,balance,INPUT,run
from ..unseen_motion import result,RAW,MOVE
from revc.held import Mismatch


class Film(unittest.TestCase):
    def test_geometry(self):
        z=.00056
        d=1.e-8
        low,mid,high=list(SHEET.trace([z-d,z,z+d],tol=1.e-10,n=40))
        self.assertAlmostEqual((high["mJ"]-low["mJ"])/2./d,mid["membrane_mN"],places=5)
        a,b=list(SHEET.trace([.0000001,.0000002]))
        self.assertAlmostEqual(b["membrane_mN"]/.0002,SHEET.small,places=5)
        self.assertAlmostEqual(a["mm3"]/.0001,SHEET.volume_area*1.e6,places=4)
        self.assertGreater(SHEET.clamped(),SHEET.small)
        self.assertLess(replace(SHEET,film=1.e-7).clamped()/replace(SHEET,film=1.e-7).small,1.001)
        self.assertLess(max(abs(q["error_pct"]) for q in fit(SHEET)),.55)

    def test_vent(self):
        a,b=air(),air(diameter=.00050)
        self.assertAlmostEqual(a["inertial_mg"]*4.,b["inertial_mg"])
        self.assertAlmostEqual(a["force_gf"]*16.,b["force_gf"])
        self.assertGreater(a["sealed_N_m"],7000.)
        self.assertLess(a["force_gf"],.001)
        r=Rim(radius=.0105)
        self.assertLess(r.case(10.5,.5)["tilt_deg"],4.)
        self.assertGreater(r.case(10.5,.5)["post_pct"],30.)
        self.assertGreater(r.case(4.,0.)["rate_N_mm"],13.)
        for f in (4.,10.5):
            pin=Pad()
            self.assertFalse(pin.solve(f,.001)["small"])
            self.assertLess(abs(pin.solve(f,0.)["tilt_deg"]),1.e-7)
            for n in (16,64):
                p=replace(pin,n=n)
                _,v,w=p.arrays()
                self.assertAlmostEqual(v**2@w,(p.disk/p.inside)**2*.25)
                self.assertAlmostEqual(sum(w),1.)
                self.assertAlmostEqual(v@w,0.)


class Pulse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m=replace(BUMP,active=.0005,smooth=True)
        cls.rig,cls.y=result(2,cls.m,RAW,SEED,MOVE,change=PAIR.apply)

    def test_independent_trajectory(self):
        m=self.m
        u,w,c,z,meta=self.rig
        y=self.y
        a=meta["first"]+m.start
        b=a+m.length
        s=linearize(w,m.load,y.reaction_k[a])
        mean,peak=exact(m,s)
        mass=np.diag(s.masses)
        mass[1,2]=mass[2,1]=s.shared
        inv=np.linalg.inv(mass)
        def ode(t,state):
            h=np.pi/m.active
            x=np.sin(t*h)
            y=np.cos(t*h)
            displacement=-m.scale*1.e-6*x**4
            velocity=-m.scale*1.e-6*4.*h*y*x**3
            u,v=state[:4],state[4:8]
            stretch=np.diff(np.r_[0.,u,displacement])
            speed=np.diff(np.r_[0.,v,velocity])
            F=-stretch*s.springs-speed*s.dampers
            return np.r_[v,inv@(-np.diff(F)),F[-1]]
        times=np.arange(m.length+1)/FS
        ref=solve_ivp(ode,(0.,m.active),np.zeros(9),t_eval=times,method="DOP853",atol=2.e-15,rtol=1.e-11)
        np.testing.assert_allclose(np.diff(ref.y[-1])*FS,mean,atol=2.e-10)
        self.assertLess(max(abs(y.actual[a:b]-y.actual[a-60:a].mean()-mean)),.001)
        self.assertLess(max(abs(balance(y)))*1.e9,.1)
        self.assertLess(abs(y.surface_work[-1]-y.work[-1]+y.work[a-1]),1.e-12)
        h=y.surface_work[b-1]-y.surface_work[a-1]
        self.assertGreater(abs(h-y.actual[a:b]@u[a:b,list(INPUT).index("surface_inc")]),1.e-7)

    def test_guide_momentum(self):
        _,w,*_=self.rig
        y=self.y
        force=y.actual[1:]+y.dead_load[1:]
        force+=FS*((w["tip_mass"]+w["common_mass"])*np.diff(y.foot_speed)
                 +(w["under_mass"]+w["common_mass"])*np.diff(y.under_speed)
                 +w["face_mass"]*np.diff(y.speed))
        np.testing.assert_allclose(y.beam_force[1:],force,atol=1.e-9,rtol=0.)

    def test_preserve_corner_counterexample(self):
        bad=measure(2,replace(self.m,smooth=False),PAIR)
        ok=measure(2,self.m,PAIR)
        self.assertGreater(bad["change_gf"],110.)
        self.assertLess(ok["change_gf"],23.)
        self.assertLess(ok["model_rms_gf"],.05)
        self.assertLess(abs(ok["change_gf"]-ok["analytic_gf"]),.05)
        self.assertGreater(bad["model_rms_gf"],4.)
        hit=measure(2,self.m,VENT)
        self.assertTrue(hit["clip"])
        self.assertFalse(hit["rail"])

    def test_bad_program(self):
        u,w,c,z,_=self.rig
        bad=u[:10].copy()
        bad[0,list(INPUT).index("surface_v0")]=.1
        with self.assertRaises(Mismatch):run(bad,w,c,z)
        for d in (dict(under_mass=0.),dict(under_dash=-.1),dict(common_mass=.1)):
            with self.assertRaises(Mismatch):run(u[:10],w|d,c,z)
