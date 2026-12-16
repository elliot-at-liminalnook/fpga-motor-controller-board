"""The sensor deployment boundary excludes rig geometry and scale data."""
import csv
import unittest
import numpy as np

from .. import skin as s, pattern as p


class TestSkin(unittest.TestCase):
    def test_physical_gain(self):
        # A magnet 10% closer to a reader on-axis makes the field 1/0.9^3
        # times as strong, with either polarity. No transverse field here.
        a=np.zeros((5,5,3))
        a[:,:,2]=[2.,-3.,4.,-5.,6.]
        a[2:4,:,2]*=.9**-3
        raw=s.Raw(np.array([1,0,0,0,1],bool),a)
        u,v,d=s.displacement(raw)
        np.testing.assert_allclose(u[2],.1,atol=1.e-13)
        np.testing.assert_array_equal(v,0.)
        np.testing.assert_array_equal(u[-1],0.)
        b=s.back(u,raw.reset,2)
        np.testing.assert_array_equal(b[-1],0.)
        # Filling in a future measurement must never change the past.
        x=s.features(raw,"history")
        a[3]*=.8
        np.testing.assert_array_equal(s.features(raw,"history")[:3],x[:3])

    def test_conditional_gain(self):
        # 5 observations at 100 g with truth 2x prior yield a half-way
        # correction from an equal-weight nominal prior of 1.
        known=np.full(5,200.)
        pre=np.full(7,100.)
        mask=np.arange(7)<5
        adj=s.adapt(pre,None,known,mask,"scalar")
        self.assertAlmostEqual(adj[0],1.5,places=12)
        with self.assertRaises(ValueError):
            s.adapt(pre,None,np.full(7,250.),mask,"scalar")
        np.testing.assert_array_equal(s.calibrated(pre,None,adj),150.)

    def test_held_finger(self):
        class Dummy:
            name="g"
        with self.assertRaises(ValueError):
            s.fit_model([Dummy()],"history")

    def test_preserve_timing_defect(self):
        # A second appearance of the same delivery changed the inferred force.
        with (s.EVIDENCE/"pattern_develop.csv").open() as f:
            rows=list(csv.DictReader(f))
        a={r["change"]:float(r["rms_gf"]) for r in rows
           if r["copy"]=="d2" and r["ordering"]=="mixed" and r["group"]=="all"
           and r["name"]=="history_broad" and r["law"]=="scalar"}
        self.assertAlmostEqual(a["same"],10.47,places=2)
        self.assertAlmostEqual(a["double"],29.17,places=2)
        self.assertGreater(a["thin"],a["double"])

    def test_unpaid_channels(self):
        from types import SimpleNamespace
        field=np.ones((5,5,3))*4.
        reg=lambda x:x[:,0:1]
        for name,k in (("one",1),("three",3)):
            field[:,k:]=np.nan
            c=SimpleNamespace(sensor=s.Raw(np.array([1,0,0,0,0],bool),field))
            y,aux=s.predictions(c,name,reg)
            self.assertTrue(np.all(np.isfinite(y)))
            self.assertIsNone(aux)
            field[:]=4.

    def test_friction_memory(self):
        from .. import elastic_memory as m
        x=np.array([0.,.1,.4,.6,.48,.38,.25,.18,0.])
        z=m.play(x,np.r_[True,[False]*7,True],(.2,))[:,0]
        np.testing.assert_allclose(z,[0.,.1,.2,.2,.08,-.02,-.15,-.2,0.],atol=1.e-14)

    def test_sensor_repeat(self):
        from .. import elastic_memory as m
        phase=np.arange(35)
        field=np.random.default_rng(417).normal(0.,.3,(35,5,3))
        field[:,:,2]+=5.
        a=s.Raw(phase%7==0,field)
        b,ix=p.new_time(a,2)
        for name in ("static","peak","spring","small"):
            np.testing.assert_array_equal(m.features(a,name),m.features(b,name)[ix])
            np.testing.assert_array_equal(m.features(a,name)[:19],m.features(s.Raw(a.reset[:19],field[:19]),name))

    def test_old_baseline_reaches_correction(self):
        from types import SimpleNamespace
        field=np.ones((6,5,3))*4.
        field[3:]*=1.20
        raw=s.Raw(np.array([1,0,0,1,0,0],bool),field)
        reg=lambda x:x[:,0:1]
        y,aux=p.shifted(SimpleNamespace(sensor=raw),reg,"history_broad","old")
        self.assertGreater(y[3],0.)
        self.assertGreater(aux[3,1],0.)
