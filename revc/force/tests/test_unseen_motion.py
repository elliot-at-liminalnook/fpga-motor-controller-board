"""Verify imposed motion by work and independent endpoint integration."""
import unittest
import numpy as np
from dataclasses import replace

from ..finger import FS,INPUT,balance
from ..unseen_motion import Motion,RAW,MOVE,result,evaluate


class Wall(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m=Motion(scale=25.,kind="bump",active=.002)
        cls.rig,cls.y=result(2,cls.m)

    def test_relative_velocity(self):
        x,w,c,z,meta=self.rig
        y=self.y
        self.assertEqual(w["power"],1.)
        k=meta["first"]+self.m.start
        a=slice(k,k+self.m.length)
        before=slice(k-1,k+self.m.length-1)
        sign=list(INPUT).index
        support=x[a,sign("surface")]
        step=x[a,sign("surface_inc")]
        d0=y.finger[before]-support
        d1=y.finger[a]-(support+step)
        self.assertGreater(min(d0.min(),d1.min()),0.)
        # Exact integral of K*C*d*dd/dt from boundary values. The elastic
        # term needs mean indentation. Endpoint Hermite interpolation
        # misses the high-frequency response to velocity changes.
        elastic=(y.face_mean[a]-support-.5*step)/w["pad"]
        coarse=(.5*(d0+d1)+(y.speed[before]-y.speed[a])/(12.*FS))/w["pad"]
        self.assertGreater(max(abs(coarse-elastic)),5.e-4)
        viscous=.5*FS*w["dissipation"]*(d1*d1-d0*d0)/w["pad"]
        self.assertGreater(max(abs(viscous)),.03)
        np.testing.assert_allclose(y.actual[a],elastic+viscous,atol=2.e-9,rtol=0.)

    def test_energy_at_both_ends(self):
        r=evaluate(self.rig,self.y,self.m,RAW,MOVE)
        self.assertLess(r["balance_nJ"],.1)
        self.assertLess(r["work_error_pJ"],.1)
        self.assertGreater(r["peak_gf"],40.)
        self.assertEqual(r["held"],0)
        self.assertGreater(r["after_gf"],15.)
        self.assertGreater(r["work_uJ"],-100.)
        self.assertLess(r["work_uJ"],0.)
        xs=replace(self.m,kind="rise").motion(2,117,FS)
        self.assertAlmostEqual(xs[-1],-25.e-6)
        self.assertTrue(np.all(np.diff(xs)<=0.))
