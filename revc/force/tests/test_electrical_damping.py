"""Check the grip-only current mode under saturation and untrusted inputs."""
import unittest

import numpy as np

from ..admittance import control
from ..drive_damping import preslide
from ..finger import schedule,run
from ..hold_dynamics import setup
from ..pressure_modes import plant,dominant
from ..stability import schedule as legacy
from ...held import Mismatch


class DriveDampingTests(unittest.TestCase):
    def test_damping_begins_only_with_load(self):
        u,w,c,t,moves,plan=setup(43,4.,0.,"electric")
        low=u[:moves[0]["at"]]
        self.assertFalse(np.any(low[:,0]>1.))
        a=run(low,w,c,t)
        b=run(low,w,c|dict(droop=0.),t)
        self.assertEqual(max(a.portion),0.)
        for key in ("amps","pu","pv","pw","actual","estimated","q_adc"):
            np.testing.assert_array_equal(a[key],b[key])
        for extra in (dict(droop=1.01),dict(rate_share=0.),dict(drive=0.),
                      dict(voltage=1.),dict(current_corner=0.),dict(resist=.5)):
            with self.assertRaises(Mismatch):
                run(schedule(.02),w,c|extra,t)
        with self.assertRaises(Mismatch):
            control(c)
        with self.assertRaises(Mismatch):
            legacy(w,c,2000.)

    def test_sticking_can_reverse_predicted_growth(self):
        u,w,c,t,moves,plan=setup(43,4.,0.,"bounded")
        k=1./w["pad"]
        free=plant(w,4.,k)
        slope=preslide(free.w)
        self.assertTrue(34000.<slope<35000.)
        stuck=plant(w,4.,k,restoring=.25*slope)
        scale=np.mean(run(u,w,c,t).scale[moves[1]["at"]-1200:moves[1]["at"]])
        self.assertLess(dominant(free,c,scale)[0],0.)
        rate,hz=dominant(stuck,c,scale)
        self.assertGreater(rate,20.)
        self.assertAlmostEqual(hz,97.5,delta=5.)

    def test_bad_current_measurement_still_stops_output(self):
        u,w,c,t,moves,plan=setup(43,4.,0.,"electric")
        y=run(u[:moves[1]["at"]],w|dict(witness_gain=1.9),c,t)
        trips=np.flatnonzero(y.digital)
        self.assertGreater(len(trips),0)
        idx=trips[0]
        self.assertTrue(np.all(y.digital[idx:]))
        for key in ("pu","pv","pw"):
            np.testing.assert_array_equal(y[key][idx:],0.)
    def test_current_command_limit_and_saturation(self):
        from ..supply_step import change
        for sign in (1.,-1.):
            i,y=change("electric","wrong",sign*11.)
            # Fault is additive. Subtract the local law's contribution
            # before comparing to a target set exactly at 7 A.
            local=y.amps[i:i+12]-sign*11.
            _,capped=change("electric","wrong",sign*7.-local)
            self.assertGreater(min(sign*y.amps[i:i+12]),7.)
            np.testing.assert_allclose(capped.amps[i:i+12],sign*7.,atol=1.e-9)
            for key in ("pu","pv","pw","q","actual"):
                np.testing.assert_array_equal(y[key],capped[key])
            swing=np.ptp(np.stack([y.pu,y.pv,y.pw]),axis=0)
            self.assertGreater(y.portion[i],.625)
            self.assertAlmostEqual(swing.max(),.84,places=5)
            self.assertLess(np.max(swing[-50:]),.18)
            self.assertLess(y.max_amp.max(),7.)
            # A valid current limit alone cannot prevent a dangerous squeeze.
            self.assertGreater(max(abs(y.actual[i:]-4.)),.5)
            self.assertEqual(max(y.digital),0.)


if __name__=="__main__":
    unittest.main()
