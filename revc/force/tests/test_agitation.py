"""Check mean force under a periodic load without using an acceleration oracle."""
import unittest
import numpy as np

from ..agitation import excitation,Shape,DIRECT,PREVIOUS,EXTRA,learn
from ..stand import measure
from ..weights import fits
from .. import GF


class Calibration(unittest.TestCase):
    def test_means_are_independent_of_motion(self):
        x,blocks=excitation(DIRECT,137228)
        self.assertGreater(len(blocks),32)
        peaks=[]
        mask=np.zeros(len(x))
        for s,label in blocks:
            self.assertLessEqual(abs(x[s].mean()-label),.007*GF+35.e-6*label)
            mask[s]+=1
            peaks.append(np.ptp(x[s]))
        self.assertEqual(mask.max(),1.)
        self.assertGreater(max(peaks),.065)

    def test_prior_method_preserved(self):
        seed=139246
        spec=Shape(**DIRECT.__dict__)
        self.assertEqual(fits(DIRECT,seed)["history"],learn(spec,seed,PREVIOUS))
        self.assertNotIn("cal_path",learn(spec,seed,PREVIOUS))
        self.assertEqual(learn(spec,seed,EXTRA)["cal_path"],450.)

    def test_reversal_laws_preserve_history_differently(self):
        # Saturate the slow state, back off slightly, then cycle inside
        # the existing envelope. A distributed stop retains its memory.
        # The 0.2 N retreat keeps the slow branch well above its zero
        # crossing, so a loss of positive history is observable.
        p=np.linspace(0.,2.*np.pi,501)
        ramp=np.linspace(0.,5.,1000)
        off=np.linspace(5.,4.8,500)
        f=np.r_[ramp,off,np.tile(4.8+.03*np.sin(p[:-1]),40),4.8,4.8]
        states=[]
        for mode in [0,1,2]:
            y=measure(DIRECT.nominal|dict(gauge_turn=GF,gauge_radius=.05,
                  gauge_minor=.2,gauge_path=mode),{},f)
            self.assertLessEqual(np.max(abs(y.memory)),.5*GF)
            states.append(y.memory[-1]-y.memory[2001])
        self.assertLess(abs(states[1]),1.e-10)
        self.assertGreater(abs(states[0]),.03*GF)
        self.assertGreater(abs(states[2]),.03*GF)
