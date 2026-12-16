"""Persistent failures from high-speed and passive-load simulations."""
import unittest
from dataclasses import replace
import numpy as np

from revc.held import Mismatch
from ..finger import schedule,run
from ..ratings import (ceiling,requirement,hypotheses,REFERENCE,OHMS,BUS,
                       LIMIT,ROTOR,KM)
from ..track_math import Point,stability,response
from ..spin_control import FIT,PLAIN,WIDE,run_one
from ..tracking import TRIM,conditions
from ..hush import study
from ..ringing import hold
from ..intent import forecast,flight,wall
from ..receiver import entry
from ..aperture import compare
from ..trigger import CLEAN,SEED
from ..clock_calibrate import devices


class TestMotionCurrent(unittest.TestCase):
    def test_motor_crosscheck(self):
        k=dict(hypotheses())
        self.assertAlmostEqual(k["motor constant"],k["six step"],places=9)
        self.assertAlmostEqual(k["motor constant"],REFERENCE,places=7)
        self.assertAlmostEqual(ROTOR/KM**2,.00256,delta=.000005)
        self.assertGreater(k["phase peak"]/k["motor constant"],1.15)
        self.assertNotEqual(k["ideal 255"],k["ideal 290"])
        for kt in k.values():
            for amp in (0.,.0013,1.4,5.):
                bound=ceiling(kt,amp,OHMS+.037)
                self.assertAlmostEqual(requirement(kt,bound,amp,OHMS+.037),
                                       LIMIT*BUS/np.sqrt(3.),places=10)
            self.assertEqual(ceiling(kt,9.),0.)
        with self.assertRaises(Mismatch):ceiling(-1.,2.)

    def test_encoder_packet_age_not_motion(self):
        for cpu in (True,False):
            with entry(cpu):
                w=FIT.world(cpu,1,0.,.13)
                c=FIT.loop(cpu,.13)
                u=schedule(.003,surface=1.)
                y=run(u,w|dict(dry=100.),c)
                self.assertFalse(np.any(y.angle_fault))
                for actual,frame in ((5000.,2),(20000.,1)):
                    y=run(u,w|dict(rate=actual,dry=100.),c)
                    self.assertTrue(np.all(y.encoder==y.encoder[0]))
                    self.assertEqual(y.angle_fault[frame],2.)
                    self.assertTrue(np.all(y.current_fault[frame:]>0))
                    self.assertTrue(np.all(y.digital[frame:]>0))
                # A wrong phase step must not be smoothed away.
                z=run(u,w|dict(sigma_deg=30.),c)
                self.assertTrue(np.any(z.angle_fault))
                self.assertTrue(np.any(z.digital))
                with self.assertRaises(Mismatch):run(u,w,c|dict(phase_points=1.))
                with self.assertRaises(Mismatch):run(u,w,c|dict(phase_observer=20.))
                with self.assertRaises(Mismatch):run(u,w,c|dict(track_hz=2000.))
                if not cpu:
                    with self.assertRaises(Mismatch):run(u,w,c|dict(phase_speed=1.))

    def test_rotation_cut_and_ripple(self):
        a,b,c=[run_one(True,cfg,.9,1.4) for cfg in (PLAIN,FIT,WIDE)]
        self.assertTrue(a["deg_rms"]>7. and b["deg_rms"]<.1)
        self.assertGreater(a["rms_mA"],2*b["rms_mA"])
        self.assertGreater(b["rms_mA"],3*c["rms_mA"])
        self.assertGreater(b["stale_pct"],10.)
        self.assertEqual(c["stale_pct"],0.)
        self.assertGreater(c["iq_pp_A"],b["iq_pp_A"])
        self.assertGreater(run_one(True,WIDE,1.,1.4)["rms_mA"],100.)

    def test_identifiability(self):
        x=compare(next(iter(devices(1,SEED))),"standard",CLEAN)
        self.assertEqual(x["accepted"],1)
        self.assertGreater(x["bias_ns"],150.)
        self.assertLess(x["fit_pct"],1.)
        self.assertGreater(x["exact_pct"],x["fit_pct"])

    def test_stability_can_disagree_with_tracking(self):
        p=Point(spring=200000.,load=.01,r=1.05,kt=.032909*1.1,sensor=.98)
        self.assertLess(stability(p,0.)[0],1.)
        rho,hz=stability(p,420.)
        self.assertGreater(rho,1.)
        self.assertTrue(189.<hz<194.)
        self.assertLess(abs(1.-response(Point(),420.,1,25.)),
                        .05*abs(1.-response(Point(),0.,1,25.)))
        self.assertLess(stability(replace(p,drag=8.),420.)[0],1.)
        # Controller arithmetic still has authority while contact separates.
        for cpu in (True,False):
            with entry(cpu):
                base=hold(FIT,arm=cpu)
                bad=hold(TRIM,arm=cpu)
                self.assertEqual(max(bad.digital),0.)
                self.assertTrue(max(bad.peak)>12. and min(bad.least)==0.)
                self.assertTrue(max(base.peak)<4.5 and min(base.least)>3.5)
                self.assertLess(max(abs(bad.sent_A)),.12)
                self.assertLess(max(bad.max_amp),.1)

    def test_force_witness_and_frozen_channel(self):
        data=list(study(True,TRIM,0,True,"fixture"))
        current,strict,steady,loose,frozen,*_=data
        self.assertFalse(current["trigger"])
        self.assertTrue(steady["trigger"])
        self.assertLess(steady["after_N"],4.6)
        self.assertGreater(steady["min_N"],3.4)
        self.assertGreater(loose["after_N"],steady["after_N"])
        self.assertLess(strict["start_ms"],steady["start_ms"])
        self.assertTrue(frozen["free"])
        self.assertEqual(frozen["after_N"],frozen["before_N"])

    def test_planned_and_external_are_distinct(self):
        signal=1.4*np.sin(np.arange(1200)*.003)
        alt=signal.copy()
        alt[900:]*=-1.
        x=forecast(signal)
        self.assertTrue(np.array_equal(x[:900],forecast(alt)[:900]))
        self.assertTrue(np.all(abs(x)<=.060))
        self.assertFalse(np.any(forecast(np.zeros_like(signal))))
        for cpu in (True,False):
            with entry(cpu):
                ref=flight(cpu,"plain","line")
                fast=flight(cpu,"plain","intent")
                hit=flight(cpu,"hit","intent")
                self.assertLess(fast["rms_mA"],.1*ref["rms_mA"])
                self.assertGreater(hit["rms_mA"],5.*fast["rms_mA"])
                self.assertEqual(hit["peak_extra_mA"],fast["peak_extra_mA"])
        rapid=wall(True,"intent",200000.)
        slow=wall(True,"intent",200000.,8)
        self.assertTrue(rapid["overload"] and not slow["overload"])
        self.assertLess(rapid["sense_ms"],.5)
        self.assertGreater(rapid["max_N"],7.*slow["max_N"])
        self.assertEqual(rapid["after_mA"],0.)
        self.assertNotEqual(conditions(0),conditions(1))
