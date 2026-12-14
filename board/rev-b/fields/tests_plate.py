"""Closed-form tests of thermal transport, electrical loading and contact integrity."""
import math
import unittest

import numpy as np
import shapely as s
from heat_load import auxiliary, cases, devices, fraction, states, Grid
from plate import surface, spread
import plate
from plate_solve import Plate


def column(gap,air=0.,pad=2.,mass=1.):
    n=len(gap)+1
    return Plate(np.empty((n,1,0)),np.empty((n,0,1)),np.array(gap).reshape(-1,1,1),
                 np.ones((n,1,1)),np.ones((1,1),bool),1.,air=air,pad=pad,mass=mass)


class Material(unittest.TestCase):
    def test_clean_output_directory(self):
        # A first run of the geometry generator has no prior heat output.
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        with TemporaryDirectory() as tmp, patch.object(plate,'Cache'), \
             patch.object(plate,'dimple_check',return_value=0), \
             patch.object(plate,'raster',return_value=(None,2.)), \
             patch.object(plate,'plane',return_value=dict(h=2.)):
            target=Path(tmp)/'out'/'heat'
            plate.generate(target,pitches=(2.,))
            with np.load(target/'primary_2.npz') as data:
                self.assertEqual(float(data['h']),2.)

    def test_hole_on_cell_corner(self):
        # A symmetric hole centered at the common corner of four equal
        # cells has one quarter of its wall in each one.
        d=.3
        tube=plate.tubes(np.array([[1.,1.,d]]),1.,2,2)
        np.testing.assert_allclose(tube,math.pi*.025*(d-.025)*1.e-6/4,rtol=1.e-12)

    def test_in_plane_links(self):
        foil=np.ones((4,8),bool)
        self.assertAlmostEqual(spread(foil,4,1.,9.).item(),10.)
        foil[:,3]=False
        self.assertAlmostEqual(spread(foil,4,1.,9.).item(),4/(1.+.3))
        foil[:]=False
        self.assertAlmostEqual(spread(foil,4,1.,9.).item(),1.)

    def test_heat_lands_and_contact(self):
        _,w=fraction(Grid(pitch=1.),s.box(0.,1.,1.5,2.))
        np.testing.assert_allclose(w,[[2/3,1/3]])
        for h in (2.,1.,.5):
            self.assertAlmostEqual(surface(h).sum()*h*h,13952.)

    def test_conduction(self):
        # 3 W across five equal 2 W/K links gives 7.5 K. The 1.5 W/K
        # interface drops 2 K. The 2 K/W frame rises by 6 K.
        col=column([2.]*5,pad=1.5)
        q=np.zeros((6,1,1))
        q[0]=3.
        t,sink=col.factor()(q,2.)
        self.assertAlmostEqual(sink,6.)
        np.testing.assert_allclose(t.ravel(),np.arange(15.5,7.9,-1.5))

    def test_dynamic(self):
        # One cell with no plate contact. C = hA = 1, P = 2.
        # The exact rise is 2(1-exp(-t)) K.
        col=column([],air=1.,pad=0.)
        q=np.full((1,1,1),2.)
        t,answer=next(col.transient(q,{'frame':2.},[(.01,100)]))
        self.assertAlmostEqual(t,1.)
        self.assertLess(abs(answer['frame'][0].item()-2*(1-math.exp(-1))),.0001)
        self.assertEqual(answer['frame'][1],0.)

    def test_weighting(self):
        for amp in (30,60):
            active,zero,signed=states(amp)
            self.assertAlmostEqual(2*zero+active,1.)
            self.assertEqual(sum(x*x for x in signed.values()),3.*amp**2)
            src=cases(amp)
            for net,modes in src.items():
                self.assertLessEqual(sum(d for _,d,_ in modes),1.+1e-12)
                for _,_,current in modes:
                    self.assertEqual(sum(current.values()),0.)
            # With 10 W channel and diode conduction at every phase, no
            # switch event loss, the twelve devices together dissipate 60 W.
            fixture=dict(baseline_W=10.,idleForward_W=10.,idleEdge_uJ=0.,activeEdge_uJ=0.)
            fixture.update({n+'_uJ':0. for n in ('SNH','SNL','BK','BK2','DC0','DC1','DC2','DC3','DAMP')})
            parts=devices(amp,{i:fixture for i in signed.values()})
            self.assertAlmostEqual(sum(w for p,w in parts.items() if '.Q' in p),60.)
            self.assertAlmostEqual(sum(parts.values()),60.+(3.+4*active)*amp*amp*.0005)
        loads,sensor=auxiliary()
        # Reconcile against the previous hand check rather than copying
        # the solver's new total. 48 V input, six active phase legs. The
        # 3.9k charging paths draw for half a cycle. Only the upper ones
        # use the converter at 30% efficiency. DRV15 runs at 88%.
        v15=15.388376753507014
        upper=.5*15.275**2/3900.
        lower=.5*v15**2/3900.
        for leg in ('AU','AV','AW','BU','BV','BW'):
            self.assertAlmostEqual(loads[leg+'.AUXH'],upper,places=10)
            self.assertAlmostEqual(loads[leg+'.AUXL'],lower,places=10)
        charge=6*(upper/.30+lower)/.88
        # New 5 V sequencer, its divider, and the enable network.
        v5=5.003921568627451
        start=v5*(6.e-6+v5/13830.+v5/30000.)/(.91*.88)
        self.assertAlmostEqual(sensor,4*.075*v5,places=10)
        # 3V3 drives 396.112 mA of fixed loads, the zero/threshold
        # dividers, six 25 °C thermistors, and now the 66.4k divider.
        old=3.288
        new=.5*(1.+56.2/10.2)
        g=1/600+1/40700+6/20000+1/109760+1/103320
        logic=((new-old)*.396112+(new**2-old**2)*g+new**2/66400.)/(.90*.91*.88)
        expected=15.9982838045+charge+start+logic
        self.assertAlmostEqual(sum(loads.values())+sensor,expected,places=8)


if __name__=='__main__':
    unittest.main()
