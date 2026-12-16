"""Check nonlinear equilibrium and the resistor order independently."""
import unittest
import numpy as np

from ..hub_warp import Moving
from ..post import examples,interpolate,solve_grid,arbitrary
from ..post import unit
from ..ladder import taps,convert,sample,VOLTS,MIX,COARSE,SIGMA
from .. import GF


class Motion(unittest.TestCase):
    def test_linear_limit_and_appearance_of_side_load(self):
        q=Moving()
        example=examples()
        idx=np.array([12,15,19,21])
        p,f=example.where[idx],example.push[idx]
        load,_=q.run(p,f)
        self.assertLess(q.history[-1],1.e-8)
        reading=np.mean(q.bridges(load),axis=1)
        miss=(reading/reading[0]-1.)*10.5/GF
        self.assertLess(miss[1],-.20)
        self.assertGreater(miss[2],.70)
        quiet,_=q.run(p,f*.001,tolerance=2.e-11)
        linear,_=q.run(p,f*.001,linear=True)
        self.assertLess(np.max(abs(quiet-linear))/np.max(abs(linear)),1.e-4)
        self.assertLess(np.max(abs(q.grids(quiet)-q.grids(linear,True))),2.e-11)

    def test_grid_interpolation(self):
        q=Moving()
        a=arbitrary([4.,10.5],2,34)
        g,_=solve_grid(q,a)
        d=np.random.default_rng(33).uniform(-.075,.075,(4,2))
        reference=q.grids(q.run(a.where,a.push)[0],shift=d)
        np.testing.assert_allclose(interpolate(g,d),reference,atol=1.e-11)


class Wires(unittest.TestCase):
    def test_balanced_and_perturbed_ladder(self):
        R=np.full((4,2,1),120.)
        yy=R.copy()
        yy[:,0]+=1.
        yy[:,1]-=1.
        v=taps(R)
        np.testing.assert_allclose(v,[[1.2,2.4,3.6]*2])
        delta=taps(yy)-v
        z,t,s=convert(np.column_stack((delta,delta[:,1]-delta[:,4])))[:3]
        np.testing.assert_allclose(z,[VOLTS/120.])
        np.testing.assert_allclose(t,0.,atol=1.e-14)
        np.testing.assert_allclose(s,0.,atol=1.e-14)
        yy=R.copy()
        yy[0]+=.05
        yy[2]-=.05
        delta=taps(yy)-v
        z,t,s=convert(np.column_stack((delta,delta[:,1]-delta[:,4])))[:3]
        np.testing.assert_allclose(z,0.,atol=1.e-13)
        np.testing.assert_allclose(t,0.,atol=1.e-13)
        np.testing.assert_allclose(s,[[VOLTS*.05/(2.*120.),0.]],atol=1.e-13)

    def test_common_scaling_and_noise_aperture(self):
        wire=unit(13)
        strain=np.random.default_rng(128).normal(size=(4,2,20))*.0004
        a=sample(wire,strain)
        b=sample(wire,strain,exc=3.3)
        np.testing.assert_allclose(a/VOLTS,b/3.3,atol=1.e-15)
        err=MIX.apply(np.zeros_like(a),np.ones_like(a),10.)
        np.testing.assert_allclose(err[0,:6],COARSE/np.sqrt(80.))
        self.assertAlmostEqual(err[0,6],SIGMA/np.sqrt(72.))
