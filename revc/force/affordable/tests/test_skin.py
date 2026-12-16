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
