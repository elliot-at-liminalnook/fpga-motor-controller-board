"""Negative controls and independent energy and response checks."""
from types import SimpleNamespace
import unittest

import numpy as np

from revc.held import Mismatch
from .. import GF
from ..admittance import mode, endpoint, refine
from ..finger import FS, DT, run, balance, schedule
from ..hunt import CENTER, FIRST, best, decode, encode, local, tangent
from ..persistence import compare
from ..reserve import fixture, order, SEED
from ..unseen import trial
from .test_joint import IDEAL, BASE, M, D


class SpringTest(unittest.TestCase):
    def test_gap_and_quadratic_spring(self):
        for x in (-.0012,.0012,.00001):
            w=BASE|CENTER|dict(transfer=0.,gap=.00013,extension=x,relative=.3)
            y=run(schedule(.026,surface=1.),w,IDEAL)
            def stored(d):
                s=np.maximum(0.,np.abs(d)-w["gap"]*.5)
                return .5*w["series"]*s*s+w["curve"]*s**3/6.
            d=y.x-y.finger
            energy=stored(d)+.5*(M*y.v**2+D*y.speed**2)
            self.assertLess(min(d),-w["gap"])
            self.assertGreater(max(d),w["gap"])
            np.testing.assert_allclose(energy,.5*D*.3**2+stored(x),atol=2.e-14,rtol=0.)
            self.assertLess(max(abs(balance(y))),2.e-14)
        with self.assertRaises(Mismatch):
            run(schedule(.01),dict(curve=1.))
        with self.assertRaises(Mismatch):
            run(schedule(.01),dict(series=1.,curve=-1.))

    def test_tangent_is_not_secant(self):
        for x in (-.003,-.0004,.0002,.001):
            def force(u):
                return u*(CENTER["series"]+.5*CENTER["curve"]*abs(u))
            slope=(force(x+1.e-7)-force(x-1.e-7))/2.e-7
            self.assertAlmostEqual(slope,tangent(CENTER,force(x)),places=6)
        with self.assertRaises(Mismatch):
            mode(CENTER,local(FIRST,.12),1200.)
        with self.assertRaises(Mismatch):
            endpoint(10.,CENTER,FIRST)

    def test_both_filters_and_partial_tracking(self):
        w=dict(magnet=0.,bits=22,shape_deg=0.,third_deg=0.,sigma_deg=0.,rate=FS,
               read_us=30.,viscous=2.,noise_uV=0.,lag_us=.85,load_mass=.012,
               series=900.,transfer=2.,tip_mass=.010)
        c=FIRST|dict(boost_below=0.,boost_error=.2,follow_above=0.,
                     follow_share=.62,follow_speed=.2,cog=0.)
        # Independently excite the full compiled dynamics. A positive
        # resisting force enters both the acceleration and sensor inputs.
        t=np.arange(FS//2)*DT
        last=slice(FS*3//10,None)
        for hz in (5.,20.,55.,160.,800.,1150.):
            u=.04*np.cos(2*np.pi*hz*(t+DT*.5))
            guess=endpoint(hz,w,c)[0]
            y=run(schedule(.5,external=u,fault=u,surface=.5),w,c)
            self.assertEqual(max(y.actual),0.)
            v=-(2/.04)*np.mean(np.exp(-2j*np.pi*hz*(t[last]+DT))*y.speed[last])
            self.assertLess(abs(v/guess-1.),.01)
        w["tip_mass"]=.0036
        roots=refine(np.geomspace(.5,4000,991),w,c)
        self.assertEqual(len(roots),2)
        for k,f in roots:
            growth,observed=mode(w,c,k)
            self.assertLess(abs(growth),.1)
            self.assertLess(abs(observed-f),.02)
        self.assertGreater(mode(w,c,2800.)[0],1.)
        for law in (FIRST,c|dict(follow_share=1.05)):
            with self.assertRaises(Mismatch):
                endpoint(5.,w,law)
            with self.assertRaises(Mismatch):
                mode(w,law,1800.)

    def test_schedules_near_equilibrium(self):
        self.assertAlmostEqual(local(FIRST,.0825)["boost"],.5*FIRST["boost"])
        self.assertAlmostEqual(local(FIRST,.255)["follow_share"],.5)
        self.assertEqual(local(FIRST,.12)["boost"],0.)
        self.assertEqual(local(FIRST,.12)["follow_hz"],0.)
        self.assertEqual(local(FIRST,4.)["follow_share"],1.)
        for k in (0.,.1,.19,.25,1.):
            self.assertEqual(local(FIRST,k),local(FIRST,-k))

    def test_ambient_drift_can_imitate_the_full_step(self):
        def series(values):
            f=np.repeat(values,FS//10)*GF
            return SimpleNamespace(actual=f,request=np.ones_like(f)*GF,
                                   digital=[0],over=[0],x=np.zeros(1),finger=np.zeros(1))
        drift=series([1.,1.25,1.])
        r=compare(drift,drift,.1,.1,.25)
        self.assertAlmostEqual(r["step_error_gf"],0.)
        self.assertEqual(r["causal_error_gf"],.25)
        fixed=series([1.,1.,1.])
        r=compare(fixed,series([1.,.75,1.]),.1,.1,.25)
        self.assertEqual(r["step_error_gf"],.25)
        self.assertAlmostEqual(r["causal_error_gf"],0.)
        with self.assertRaises(Mismatch):
            compare(drift,series([1.01,1.,1.]),.1,.1,.25)

    def test_fresh_pairing(self):
        self.assertEqual(set(order()),set(range(64)))
        stage,c=best()
        a,b=decode(encode(stage,c))
        self.assertEqual(a,stage)
        self.assertEqual(b,c)
        for i in range(64):
            original=trial(i,True,SEED)
            v=fixture(i,stage)
            self.assertEqual(original,{k:v[k] for k in original})
            self.assertTrue(.7<=v["tip_mass"]/v["load_mass"]<=.95)
            w=fixture(i,stage,"bearing")
            self.assertEqual(set(w)-set(v),{"output_dry","gap"})
            self.assertEqual({k:w[k] for k in v},v)
