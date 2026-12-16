"""The physical load must supply both linear and angular impulse."""
from dataclasses import replace
import unittest
import numpy as np

from revc.held import Mismatch
from ..offset import CAP,CENTRE,SEED,inspect,slow,run,INPUT,FS
from ..rim import Pad
from ..ring_test import screen,LARGE


class Shift(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pad=replace(CAP,scatter=False)
        cls.y,cls.leg,cls.parts=slow(2,4.,cls.pad,SEED)

    def test_energy_and_momentum(self):
        y=self.y
        u,w,c,z=self.parts
        result=inspect(y,self.parts)
        self.assertLess(result["pressure_nJ"],.2)
        self.assertGreater(max(y.post_peak),.7)
        self.assertGreater(max(y.tilt),.014)
        mv=FS*(w["tip_mass"]*np.diff(y.foot_speed)+w["face_mass"]*np.diff(y.speed))
        np.testing.assert_allclose(y.beam_force[1:],mv+y.actual[1:],atol=2.e-9,rtol=0.)
        # A fixed normal contact point sees the combination of both motions.
        np.testing.assert_allclose(y.height,y.finger-self.pad.arm*y.tilt,rtol=0.,atol=1.e-14)
        expected=FS*w["rim_inertia"]*np.diff(y.tilt_rate)
        np.testing.assert_allclose(expected,self.pad.arm*y.actual[1:]-y.moment[1:],atol=2.e-11)
        self.assertGreater(max(abs(expected)),.00001)

    def test_static_limit(self):
        y=self.y
        a=self.leg[0][1]["at"]
        v=Pad(ring=8,disk=self.pad.size.radius,depth=.004,spring=self.pad.size.stiffness)
        trial=v.solve(y.actual[a-900:a].mean(),self.pad.arm)
        # Different equilibrium solver and eight vs 64 film samples.
        self.assertAlmostEqual(trial["tilt_deg"],np.rad2deg(y.tilt[a-900:a].mean()),delta=.001)
        travel=1000.*(y.foot[a-900:a]-y.finger[a-900:a]).mean()
        self.assertAlmostEqual(trial["centre_mm"],travel,delta=.0001)

    def test_symmetric_limit(self):
        y,leg,(x,w,c,z)=slow(2,4.,replace(CENTRE,scatter=False),SEED)
        self.assertLess(max(abs(y.tilt)),1.e-10)
        copy={k:v for k,v in w.items() if not k.startswith("rim")}
        fixed=run(x,copy,c,z)
        # Compare first touch before noise-sensitive feedback decisions.
        j=np.nonzero(y.actual>0.)[0][0]
        np.testing.assert_allclose(y.actual[:j+8],fixed.actual[:j+8],atol=5.e-8)
        self.assertGreater(max(fixed.actual),3.9)

    def test_detected_bad_input(self):
        x,w,c,z=self.parts
        for changes in (dict(rim_inertia=0.),dict(rim_lever=.01),dict(rim_slope=.00099)):
            with self.assertRaises(Mismatch):run(x[:20],w|changes,c,z)
        bad=x[:10].copy()
        bad[0,list(INPUT).index("tangent")]=1.
        with self.assertRaises(Mismatch):run(bad,w,c,z)

    def test_actual_peak(self):
        hit=screen(8,LARGE,SEED)
        self.assertTrue(hit["late_hit"])
        self.assertFalse(hit["pass_touch"])
        self.assertGreater(hit["peak_gf"],1.8)
        smooth=screen(8,CAP,SEED)
        self.assertTrue(smooth["pass_touch"])
        self.assertLess(smooth["peak_gf"],1.2)

    def test_seating_impact(self):
        from ..rocking import strike
        first,y=strike(23,6,refine=2)
        reduced,z=strike(23,6,boost=4.,refine=2)
        self.assertLess(first["fast_gf"],.8)
        self.assertGreater(first["post_ms"],30.)
        self.assertGreater(first["peak_gf"],1.55)
        self.assertLess(first["read_gf"],.9)
        self.assertLess(abs(first["peak_ms"]-first["post_ms"]),1.)
        self.assertGreater(first["post_speed"],8.)
        self.assertLess(reduced["post_speed"],5.)
        self.assertLess(reduced["peak_gf"],1.2)
        self.assertGreater(reduced["post_ms"],first["post_ms"])
        self.assertLess(reduced["settle_ms"],50.)
