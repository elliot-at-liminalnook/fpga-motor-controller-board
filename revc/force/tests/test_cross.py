"""The true load position and tangential force remain hidden from the servo."""
from dataclasses import replace
import unittest

import numpy as np

from ...held import Mismatch
from .. import GF
from ..finger import INPUT,FS,balance,run
from ..reduce_beam import comparison
from ..stress_beam import erase
from ..traverse import channel,Pull,compare,article


class TestSection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tr,cls.stats,cls.legs,cls.model=compare(8,10.5,Pull(linear=True))

    def test_reduced_form_at_new_loads_and_mesh(self):
        size=self.stats["shape"]
        g=comparison(size,self.stats["device"])
        self.assertEqual(g["n"],125)
        self.assertLess(g["read_model_gf"],.012)
        self.assertLess(g["extra_error_um"],.006)
        self.assertGreater(g["original_gf"],.8)

    def test_mechanical_conservation(self):
        y=self.tr
        w=self.model[1]
        a=np.diff(y.foot_speed,prepend=w.get("v0",0.)-w.get("relative",0.))*FS
        np.testing.assert_allclose(y.beam_force-y.inward-y.foot_load,
            w["tip_mass"]*a,atol=1.e-10,rtol=0.)
        self.assertGreater(np.ptp(y.lateral_work),1.e-8)
        self.assertGreater(np.ptp(y.reaction_k),1.)
        self.assertLess(max(abs(balance(y))),2.e-9)
        self.assertTrue(self.stats["supported"])

    def test_distinct_delivery(self):
        u,w,c,z=self.model
        y=self.tr
        r=u[:,list(INPUT).index("side_read")]
        expected=r*(c["side_fit0"]+c["side_fit1"]*y.calibrated+c["side_fit2"]*r)
        np.testing.assert_array_equal(y.side_adjust[y.witness==0],0.)
        np.testing.assert_allclose(y.side_adjust[1:],(expected[1:]*(y.witness[:-1]>0.)),
                                   atol=1.e-14,rtol=0.)
        s=self.stats["onset"]
        p=Pull()
        hold=np.zeros(len(u))
        hold[s:]=1.
        delivered=channel(hold,1023,p)
        change=delivered-channel(0.*hold,1023,p)
        self.assertEqual(np.flatnonzero(change)[0],s+3*(FS//1000))

    def test_no_oracle_when_plant_coupling_absent(self):
        p=Pull(linear=True,rise=.002,migration=True)
        row,legs,(u,w,c,z)=article(8,10.5,p)
        erase("compliance","stroke","lateral")(w,c,u)
        m=row["onset"]+130
        y=run(u[:m],w,c,z)
        r=u[:m].copy()
        for key in ("tangent","offset_mm","tangent_inc","offset_inc"):
            r[:,list(INPUT).index(key)]=0.
        alt=run(r,w,c,z)
        np.testing.assert_array_equal(y.amps,alt.amps)
        np.testing.assert_array_equal(y.actual,alt.actual)
        self.assertTrue(np.any(y.side_adjust))
        self.assertFalse(np.any(alt.sensitivity_N))

    def test_wrong_polarity_beats_display(self):
        p=Pull(linear=True)
        self.assertLess(abs(self.stats["final_error_gf"]),.2)
        for bad,limit in ((replace(p,reversed=True),2.),(replace(p,missing=True),1.),
                          (replace(p,tilt=.05),.4)):
            _,r,_,_=compare(8,10.5,bad)
            self.assertGreater(abs(r["final_error_gf"]),limit)
            self.assertLess(abs(r["final_indicated_gf"]),.1)

    def test_impossible_range_is_an_error(self):
        u,w,c,z=self.model
        for key in ("tangent","offset_mm","tangent_inc","offset_inc"):
            v=u[:10].copy()
            v[0,list(INPUT).index(key)]=30.
            with self.assertRaises(Mismatch):
                run(v,w,c,z)
        with self.assertRaises(Mismatch):
            run(u[:10],w|dict(beam_k=0.,beam_b=0.),c,z)

    def test_reciprocal_energy(self):
        from ..reciprocal import both,shear,terms
        j=self.stats["shape"]
        f,x,q=9.5,-2.1,4.6
        d,z,stored=both(j,f,x,q)
        def complementary(a,b):
            y,v,g=both(j,a,x,b)
            return a*y+b*v-g
        h=.0001
        def F(a): return complementary(f+a,q)
        def Q(a): return complementary(f,q+a)
        self.assertAlmostEqual((F(h)-F(-h))/(2*h),d,delta=1.e-13)
        self.assertAlmostEqual((Q(h)-Q(-h))/(2*h),z,delta=1.e-13)
        self.assertAlmostEqual(z,shear(j,d,x,q),delta=1.e-14)
        C=terms(j,x,q)[0]
        work=.5*(d-terms(j,x,q)[2])**2/C+q*z-terms(j,x,q)[-1]
        self.assertAlmostEqual(stored,work,delta=1.e-14)
