import unittest
from dataclasses import replace
import numpy as np
from revd import fixture as f,recovery as r, profile as p
from revc.force.affordable import pairs as P


class Pairs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.devices=[p.inherited(p.J.sample(r.SEED,i),r.STAGED)[0] for i in (0,1)]
        cls.reference=[p.B.wrap(p.I.lab.reference(p.J.sample(r.SEED,i))) for i in (0,1)]

    def test_candidate_identical(self):
        for drop,delay in ((.55,-1.),(1.,.16)):
            old=P.grip(self.devices,0,r.SEED,drop=drop,rate=240.,delay=delay)
            new=f.grip(self.devices,0,r.SEED,drop=drop,rate=240.,delay=delay)
            for name in P.FIELDS:
                np.testing.assert_array_equal(old[name],new[name],err_msg=name)
            self.assertEqual(new.additionalA.max(),0.)

    def test_reference_identical(self):
        old=P.grip(self.reference,0,r.SEED,drop=.55,rate=240.)
        new=f.grip(self.reference,0,r.SEED,drop=.55,rate=240.)
        for name in P.FIELDS:
            np.testing.assert_array_equal(old[name],new[name],err_msg=name)

    def test_limited_authority(self):
        x=f.grip(self.devices,0,r.SEED,r.PUSH,drop=.03)
        self.assertTrue(x.alarm.max())
        self.assertGreater(x.additionalA.max(),0.)
        self.assertLessEqual(x.additionalA.sum()/20.,.20*10.+1.e-9)
        self.assertTrue((x.additionalA[:P.EVENT]==0.).all())
        with self.assertRaises(ValueError):
            f.grip(self.devices,0,r.SEED,replace(r.PUSH,pulse=.3))

    def test_sensor_controls(self):
        z=f.grip(self.devices,0,r.SEED,r.PUSH,drop=.03,shear=False)
        self.assertEqual(z.alarm.max(),0.)
        self.assertEqual(z.additionalA.max(),0.)
        self.assertEqual(z.height[-1],0.)

    def test_stiffness(self):
        # 6.9 N across the parallel spring combination by hand.
        a=r.STAGED
        extension=(6.9+a.extra*a.knee)/(a.spring+a.extra)
        self.assertAlmostEqual(extension,.0015193548387096774)
        self.assertGreater(.00345-extension,.0019)
