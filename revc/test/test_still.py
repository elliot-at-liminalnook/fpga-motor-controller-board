import math
import unittest
import numpy as np
from revc import still as s
from revc.held import Mismatch


class QuietStand(unittest.TestCase):
    def test_bin_edges(self):
        x=np.arange(s.WINDOW)*math.tau/s.RATE
        # DC and tones above 100 Hz must contribute zero to this band.
        v=7.+4.*np.cos(20*x)-3.*np.sin(100*x)+5.*np.sin(120*x)
        self.assertAlmostEqual(s.bandwidth(v),5./math.sqrt(2.),places=11)
        self.assertAlmostEqual(s.bandwidth(v-7.),s.bandwidth(v),places=11)
        self.assertAlmostEqual(s.bandwidth(np.ones_like(v)),0.,places=14)
        with self.assertRaises(Mismatch):s.bandwidth(v[:-1])

    def test_stand_with_offsets(self):
        names=['finger','shunt','hall_7_tone','hall_7_step','hall_20early_tone','hall_20early_step']
        trials=[t for name in names for t in s.cases(name)]
        self.assertEqual(len(set(t.name for t in trials)),216)
        for trial in trials:
            self.assertEqual(trial.analog.run.speed,0.)
            self.assertIn(trial.analog.run.angle,s.ANGLES)
            self.assertTrue(trial.line())
        self.assertTrue(any(t.analog.run.angle==90. and t.analog.offset==.060 for t in trials))
