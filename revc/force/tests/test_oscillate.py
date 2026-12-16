"""Phase, direction and independent actuator checks at the loaded contact."""
import unittest
import numpy as np

from ...held import Mismatch
from .. import GF
from ..oscillate import Tone,sample,direct,errors,FS


class Periodic(unittest.TestCase):
    def test_known_amplitude_delay_and_drift(self):
        for hz in (2,10,50,125,200):
            t=Tone(Hz=hz)
            k=np.arange(t.window.start,t.window.stop)
            w=2.*np.pi*hz*(k+.5)/FS
            h=1.7*np.sin(w-.7)
            x=t.load+GF*.125+t.size*h+GF*.05*np.cos(2.*w)
            self.assertAlmostEqual(abs(direct(h,t)),1.7)
            a=errors(x,t)
            self.assertAlmostEqual(a["bias_gf"],.125)
            self.assertAlmostEqual(a["other_gf"],.05/np.sqrt(2.))
            self.assertAlmostEqual(a["phase_deg"],np.rad2deg(-.7))
            self.assertAlmostEqual(a["rms_gf"],np.std(np.r_[x-t.load-t.size*np.sin(w),
                                                t.load+t.size*np.sin(w)-x])/GF)
        with self.assertRaisesRegex(Mismatch,"whole samples"): Tone(Hz=73).draw(17)

    def test_high_amplitude_at_a_sensor_null(self):
        r=sample(6,Tone(Hz=80))
        self.assertTrue(r["contact"])
        self.assertLess(r["force_to_read"],.011)
        self.assertGreater(r["pair_gain"],2.6)
        self.assertLess(r["section_gain"],.03)
        self.assertGreater(r["rms_gf"],4.)
        self.assertLess(r["momentum_nN"],.001)
        self.assertLess(r["balance_nJ"],1.)
