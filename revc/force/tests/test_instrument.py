"""Check energy and momentum of the new degree of freedom."""
import unittest
import numpy as np

from ...held import Mismatch
from ..calibrated import Readout,configure
from ..alternates import DIRECT,mount
from ..finger import FS,run,balance


class BeamDynamics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        meta,legs,(u,w,c,z)=configure(2,4.,Readout(DIRECT),moving=True)
        mount(w,210000.,damping=.01)
        cls.w=w
        cls.law=c
        cls.maps=z
        cls.u=u
        cls.tr=run(u,w,c,z)

    def test_momentum_and_loss(self):
        w=self.w
        y=self.tr
        start=w.get("v0",0.)-w.get("relative",0.)
        a=np.diff(y.foot_speed,prepend=start)*FS
        acceleration=(y.beam_force-y.inward-y.foot_load)/w["tip_mass"]
        self.assertLess(max(abs(a-acceleration)),1.e-9)
        self.assertLess(max(abs(balance(y))),2.e-9)
        self.assertTrue(np.all(np.diff(y.beam_loss)>=0.))
        self.assertGreater(y.beam_loss[-1],0.)
        self.assertLess(max(abs(y.carrier-y.foot)),.000025)
        self.assertGreater(max(abs(y.carrier-y.foot)),.000018)

    def test_average_speed_equals_integrated_dashpot(self):
        y,w=self.tr,self.w
        gap=y.carrier-y.foot
        drop=np.diff(gap,prepend=0.)*FS*w["beam_b"]
        self.assertLess(max(abs(y.beam_force-y.bridge-drop)),5.e-12)
        # The total reaction must agree with momentum even if the
        # electronics include a dashpot component in the signal.
        v=run(self.u[:2000],w|dict(beam_read_b=1.),self.law,self.maps)
        np.testing.assert_array_equal(v.bridge,v.beam_force)

    def test_no_double_counting(self):
        for change in (dict(tip_mass=0.),dict(tip_mass=self.w["load_mass"]),
                dict(guide_read=1.),dict(sense_link=1.),dict(beam_k=0.),
                dict(beam_b=-1.),dict(beam_read_b=1.1)):
            with self.assertRaises(Mismatch):
                run(self.u[:10],self.w|change,self.law,self.maps)
