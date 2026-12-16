"""The width measurement sees taper and cannot observe parallel tilt."""
import unittest
import numpy as np

from ..caliper import Sweep,mixed,tan_average,compatible,observe,NEW
from ..probe_plane import Read,Scan,replay


class Caliper(unittest.TestCase):
    @staticmethod
    def readings(angles,dy,delta):
        force=np.full((2,3),.01)
        t=np.tan(np.deg2rad(angles))
        # Different zeroes. Unknown lateral motion at every measurement.
        x=np.array([.0006,.0001])[:,None]-np.outer(t,[0.,dy,0.])
        x[0]+=delta
        x[1]-=delta
        return Read(force,np.zeros_like(force),x,True)

    def test_unknown_object_position_drops_out(self):
        for d in (0.,np.array([.002,.0003,.001])):
            for b in (-4.,0.,1.3):
                r=self.readings((b,b),.005,d)
                self.assertAlmostEqual(tan_average(r,.005)[0],b,places=12)
                r=self.readings((-b,b),.005,d)
                self.assertAlmostEqual(tan_average(r,.005)[0],0.,places=12)

    def test_combination_cancels_common_height_error(self):
        for i in range(18):
            angle=np.array(mixed(i,NEW))
            diff=np.array([105.,145.])*1.e-6
            shift=1.e-6/2.55
            cross=.5*diff*np.tan(2.*np.deg2rad(angle))+shift
            raw=.5*np.rad2deg(np.arctan(2.*cross/diff))
            m=dict(theta=raw,h=cross,delta=diff,v=np.array([.00025,.00021]),
                   u=.000355,miss=.15e-6)
            self.assertGreater(min(abs(angle-raw)),.14)
            got=compatible(np.mean(angle),m)
            np.testing.assert_allclose(got,angle,atol=1.e-9,rtol=0.)
            m["delta"][1]=-diff[0]
            self.assertIsNone(compatible(np.mean(angle),m))

    def test_light_scan_and_causal_update(self):
        s,e,g,a,opts=observe(3,(-1.,-1.))
        self.assertTrue(a["visit_ok"])
        self.assertTrue(a["aperture_ok"])
        self.assertLess(abs(a["fit_error_deg"]),.03)
        self.assertGreater(a["abrade_mm"],5.)
        self.assertLess(a["scan_peak_gf"],1.16)
        self.assertLess(a["rise_um"],.1)
        r=replay(s,e,g,opts["aperture"])
        b=replay(s,e,g,None)
        self.assertLess(abs(r["normal_mean_gf"]),.20)
        self.assertGreater(abs(b["normal_mean_gf"]),1.8)
