"""Mechanics checks with no controller, then exact standalone replay."""
import unittest
import numpy as np

from revc.held import Mismatch
from .. import EVIDENCE
from ..finger import FS, DT, run, schedule
from ..pinch import Finger, path, simulate
from ..reserve import fixture, CENTER, FIRST, SEED
from ..unseen import spectrum, stimulus
from ..traction import SLIDERS, elements

FREE=Finger(dict(magnet=0.),dict(drive=0.),dict(drag=0.))


def slide(lift,skin=None,**settings):
    # Unreachable lift-off. Check traction for prescribed indentation.
    f=FREE._replace(skin=FREE.skin|(skin or {}))
    u=path(len(lift)/FS,lift=lift,**(dict(load_a=2.,mu_a=.5)|settings))
    return simulate(f,FREE,u,dict(mass=1.,isolated=1.)).block


class PairTest(unittest.TestCase):
    def test_drop_and_landing(self):
        y=.02
        t=np.arange(1,2201)*DT
        q=simulate(FREE,FREE,path(len(t)/FS),dict(mass=.33,height=y)).block
        np.testing.assert_allclose(q.height,np.maximum(0.,y-.5*9.80665*t*t),atol=1.e-14)
        self.assertAlmostEqual(q.ground_J[-1],.33*y*9.80665,places=12)
        self.assertAlmostEqual(q.floor[-1],.33*9.80665,places=12)
        self.assertEqual(q.floor[0],0.)
        self.assertLess(max(abs(q.balance_J)),1.e-12)

    def test_contact_velocity_and_energy(self):
        # One tangential spring and a free block, no gravity. With input
        # h=v*t, relative motion is exactly v/omega * sin(omega*t).
        speed=.024
        m=.2
        omega=100.
        t=np.arange(1,3001)*DT
        previous=np.inf
        for refine in (1,2,4):
            q=simulate(FREE,FREE,path(.15,lift=speed*t,load_a=4.),
                dict(weight=0.,mass=m,refine=refine,isolated=1.)).block
            delta=max(abs(q.relative-speed/omega*np.sin(omega*t)))
            self.assertLess(delta,2.e-8)
            self.assertLess(delta,previous*.26)
            self.assertLess(max(abs(q.balance_J)),5.e-11)
            self.assertAlmostEqual(q.slip_a[-1],0.,places=12)
            previous=delta

    def test_elastic_slip_cycle(self):
        # Travel y -> 3y -> -3y -> 0. A 1 N spring yields at .5 mm.
        x=np.linspace(0.,.0015,601)[1:]
        q=slide(np.r_[x,.0015-2.*x,-.0015+x])
        self.assertEqual(max(q.height),0.)
        self.assertAlmostEqual(q.shear_a[499],1.)
        self.assertAlmostEqual(q.shear_a[1199],-1.)
        self.assertAlmostEqual(q.slip_a[599],.001,places=14)
        self.assertAlmostEqual(q.slip_a[1199],-.001,places=14)
        self.assertAlmostEqual(q.heat_J[-1],.0035,places=12)
        self.assertLess(max(abs(q.balance_J)),1.e-13)
        self.assertAlmostEqual(q.relative[-1]-q.slip_a[-1],q.bulk_a[-1],places=13)
        self.assertEqual(max(abs(q.delta_a)),0.)

    def test_falling_normal_force_dissipates(self):
        h=np.r_[np.linspace(0.,.001,200),np.full(60,.001)]
        load=np.r_[np.full(200,2.),np.linspace(2.,0.,60)]
        for kind in range(4):
            for fraction in (.68,1.):
                q=slide(h,dict(kind=kind,kinetic=fraction),load_a=load)
                self.assertEqual(q.shear_a[-1],0.)
                self.assertEqual(q.bulk_a[-1],0.)
                self.assertLess(max(abs(q.balance_J)),1.e-12)
                self.assertGreaterEqual(min(np.diff(q.heat_J)),-1.e-16)
                self.assertLess(max(abs(q.shear_a)-load*.5),1.e-12)

    def test_partial_motion_and_independent_contact_models(self):
        h=.0005*np.arange(1,1001)*.001
        q=slide(h,dict(kind=2.))
        np.testing.assert_allclose(q.delta_a,np.maximum(0.,h-.0005*.55),atol=2.e-15)
        self.assertAlmostEqual(q.slip_a[-1],0.,places=13)
        self.assertAlmostEqual(q.partial_a[-1],.000225,places=13)
        # Independent analytic elastic half-space at selected knots.
        q=slide(np.r_[SLIDERS*.0005,.0005],dict(kind=3.))
        endpoint=1.-(1.-SLIDERS)**1.5
        np.testing.assert_allclose(q.shear_a[:-1],.5*(np.r_[0,endpoint[:-1]]+endpoint),atol=1.e-12)
        self.assertAlmostEqual(q.shear_a[-1],1.,places=12)
        # Opposite corner. A missed patch can give a false warning.
        q=slide(h,dict(kind=2.,share=0.))
        self.assertAlmostEqual(q.delta_a[-1],.0005,places=13)
        self.assertAlmostEqual(q.slip_a[-1],0.,places=13)

    def test_human_loading_curve_matches_independent_fit(self):
        data=np.loadtxt(EVIDENCE/"shear_weights.csv",skiprows=1,delimiter=",")
        np.testing.assert_array_equal(SLIDERS,data[:,0])
        y=elements(SLIDERS)@data[:,1]
        q=slide(np.r_[SLIDERS*.0005,.0005],dict(kind=1.))
        np.testing.assert_allclose(q.shear_a[:-1],.5*(np.r_[0.,y[:-1]]+y),atol=2.e-9,rtol=0.)
        self.assertAlmostEqual(q.shear_a[-1],1.,places=12)

    def test_standalone_axes_match_bit_for_bit(self):
        def setup(i,s):
            w=fixture(i,CENTER)|dict(switched=s,sample_phase=0. if s else .5)
            return Finger(w,FIRST,dict(kind=2.),spectrum(i,True,SEED))
        l,r=setup(0,0),setup(5,1)
        x,y=stimulus("one")[:2182],stimulus("gentle")[:2182]
        pair=simulate(l,r,path(len(x)/FS),actuation=(x,y))
        for actual,u,f in ((pair.left,x,l),(pair.right,y,r)):
            solo=run(u,f.world,f.law,f.lookup)
            self.assertEqual(actual.tobytes(),solo.tobytes())

    def test_lateral_motion_preserves_force_balance(self):
        # Mirrored translational dynamics must conserve total horizontal
        # momentum in free motion without disturbances.
        t=np.arange(1,801)*DT
        q=simulate(FREE,FREE,path(.04,side=.11),dict(translation=1.,mass=.22),
              (schedule(.04,surface=.02),)*2).block
        np.testing.assert_allclose(q.lateral,.5*t,atol=1.e-13)
        np.testing.assert_allclose(q.center,.25*t*t,atol=1.e-13)
        self.assertLess(max(abs(q.cross_J)),1.e-15)

    def test_conflicting_commands_and_parameters(self):
        with self.assertRaises(Mismatch):
            simulate(FREE,FREE,path(.01,load_a=3.))
        with self.assertRaises(Mismatch):
            simulate(FREE,FREE,path(.01),dict(translation=1.,isolated=1.))
        for spec in (dict(kinetic=1.1),dict(first=0.),dict(share=-.1),dict(stiffness=0.)):
            with self.assertRaises(Mismatch):
                slide(np.array([0.]),spec)
