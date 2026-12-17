import unittest
from dataclasses import replace
import numpy as np
from revd import events as e


class Events(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ps=e.R.V.inputs(0,e.R.R.STAGED,e.R.SEED)

    def test_adverse_example(self):
        z=e.R.F.grip(self.ps,0,e.R.SEED,e.R.policy(0,'correct',e.R.BUMP))
        self.assertTrue(z.alarm.max())
        q=e.R.F.grip(self.ps,0,e.R.SEED,e.R.policy(0,'correct',e.R.BUMP),edge=e.EDGE)
        self.assertFalse(q.alarm.max())
        onset=int(np.argmax(z.alarm))
        np.testing.assert_array_equal(q[:onset],z[:onset])
        self.assertLess(np.max(q.peak),6.)

    def test_drop(self):
        a=e.build(0,'either','bump',e.R.SEED)
        z=e.F.grip(self.ps,0,e.R.SEED,**a)
        q=e.F.grip(self.ps,0,e.R.SEED,drop=.02,**a)
        np.testing.assert_array_equal(q[:e.P.EVENT],z[:e.P.EVENT])
        self.assertTrue(q.alarm.max())
        self.assertLess(np.argmax(q.alarm)-e.P.EVENT,200)

    def test_same_plant(self):
        for scene in e.SCENARIOS:
            a=e.build(48,'either',scene)
            b=e.build(48,'level',scene)
            self.assertEqual(a['settings'],b['settings'])
            self.assertEqual(a['rate'],b['rate'])
        with self.assertRaises(ValueError):
            e.F.grip(self.ps,0,e.R.SEED,edge=replace(e.EDGE,interval=32))
