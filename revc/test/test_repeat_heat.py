"""Periodic states compared with an independent solve and time stepping."""
import math
import unittest
from dataclasses import replace
import numpy as np
from revc import repeat_heat as r
from revc.held import Mismatch


class RepeatHeat(unittest.TestCase):
    def setUp(self):
        self.u=r.Use('H','x1',12,'fan_12v')

    def test_periodic(self):
        # Close an asymmetric heat cycle by direct composition.
        dt=(.002,.015,.59,.004,.037)
        q=np.random.default_rng(721).uniform(.1,12.,size=(5,2,6))
        for plate in (False,True):
            for actual in (False,True):
                h,view=r.j.network('x1',plate,actual)
                model=r.dynamics('x1',plate,dt,actual)
                offset=r.wave(q,model)
                for z in range(2):
                    expected=h.periodic(dt,q[:,z,:])@view.T
                    np.testing.assert_allclose(offset[:,z,:],expected,atol=1.e-8)

    def test_uniform(self):
        dt=(.02,.10,.02,.15)
        q=np.tile(np.arange(6.),(4,1,1))
        for k in (False,True):
            r0=r.wave(q,r.dynamics('x1',k,dt))
            h,view=r.j.network('x1',k,True)
            expected=view@h.steady@np.arange(6.)
            np.testing.assert_allclose(r0[:,0,:],np.tile(expected,(5,1)),atol=1.e-8)

    def test_board_power_integral(self):
        dt,n=r.times(.5,2)
        y=r.board(self.u,dt,n)
        # Integrate the exact exponential in each step. At steady use, the
        # average heat leaving the board must equal its average loss.
        resistance,capacity=self.u.rc
        heat=0.
        for k,d in enumerate(dt):
            i=self.u.pair[int(k<n)]
            p=r.shop.loss_w('x1',37.8,15000,i)
            x=(y[k]-40.)/resistance-p
            t=resistance*capacity
            heat+=p*d+x*t*(1.-math.exp(-d/t))
        ideal=sum(t*r.shop.loss_w('x1',37.8,15000,i) for t,i in zip((.3,.2),self.u.pair))
        self.assertAlmostEqual(heat,ideal,places=7)

    def test_long_cooling(self):
        # Compare an unclipped isolated step against a separate one-ms loop.
        u=self.u
        estimate=r.screen(u,1200.,72,2)
        ref=r.j.timed('x1',37.8,15000,u.cooler,True,20.,40.,angles=72,dt=.001,
                      coupled=True,path=u.path,slew=1.e6)
        self.assertEqual(ref['state'],'full request')
        self.assertLess(abs(estimate['end_hot_C']-ref['end_hot_C']),.01)
        self.assertLess(abs(estimate['board_C']-ref['end_sensor_C']),.0001)

    def test_stationary_choice(self):
        a=r.screen(replace(self.u,gear=8),10.)
        b=r.screen(self.u,10.)
        self.assertEqual(a['limit'],'switch')
        self.assertLess(a['demand_margin_K'],0.)
        self.assertGreater(b['demand_margin_K'],30.)
        self.assertGreater(b['demand_margin_K'],r.screen(self.u,.5)['demand_margin_K'])

    def test_limits(self):
        for u in r.options():
            for i in u.pair:
                b,h=r.limits(u,i)
                self.assertGreaterEqual(r.j.thermal_limit(u.name,b,h),i-1.e-6)
                self.assertLessEqual(b,r.shop.M[u.name]['maxTemp'])
                self.assertLessEqual(h,r.shop.M[u.name]['maxJunctionTemp'])

    def test_n1_and_c1(self):
        n=r.Use('arm','n1',8,'fan_5v')
        self.assertEqual(r.screen(n,2.)['limit'],'board')
        self.assertLess(r.screen(n,.5)['demand_margin_K'],0.)
        d=r.screen(replace(n,ambient=50.),10.)
        self.assertEqual(d['status'],'steady unavailable')
        self.assertEqual(d['max_hot_C'],'')
        c=r.Use('P','c1',10,'none')
        self.assertLess(r.screen(c,.5)['demand_margin_K'],0.)
        self.assertGreater(r.screen(replace(c,cooler='fan_5v'),.5)['demand_margin_K'],0.)

    def test_fan_loss(self):
        a=r.cooling_failure(r.Use('arm','n1',8,'fan_5v'))
        self.assertAlmostEqual(a['board_s'],28.84,places=2)
        b=r.cooling_failure(r.Use('arm','x1',8,'fan_5v'))
        self.assertEqual(b['board_s'],'')
        self.assertEqual(b['state'],'no board crossing')
        with self.assertRaises(Mismatch):r.times(.2)
        with self.assertRaises(Mismatch):r.cooling_failure(replace(self.u,cooler='none'))
