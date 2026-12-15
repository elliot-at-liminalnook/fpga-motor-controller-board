"""Independent motion, force and passivity tests at the fingertip."""
import unittest

import numpy as np

from revc.held import Mismatch
from ..finger import DT, WORLD, balance, run, schedule

M = WORLD["inertia"]*(WORLD["ratio"]/WORLD["radius"])**2
D = WORLD["load_mass"]
BASE = dict(magnet=0., viscous=0.)
IDEAL = dict(drive=0., factor=WORLD["kt"]*WORLD["ratio"]/WORLD["radius"])


def elapsed(y):
    return (np.arange(len(y))+1)*DT


class JointTest(unittest.TestCase):
    def test_static_interval_and_kinetic_step(self):
        for f in (.01, -.01, .079, -.079):
            y=run(schedule(.1, target=f),BASE|dict(dry=.08, sliding=.7),IDEAL)
            np.testing.assert_array_equal(y.x,0.)
            np.testing.assert_array_equal(y.stuck,1.)
            np.testing.assert_allclose(y.resistance,f,atol=1e-14)
        y=run(schedule(.05,target=.081,surface=1.),BASE|dict(dry=.08, sliding=.7),IDEAL)
        z=.5*(.081-.08*.7)*elapsed(y)**2/(M+D)
        np.testing.assert_allclose(y.x,z,rtol=1.e-10)
        np.testing.assert_allclose(y.drag_J,z*.08*.7,rtol=1.e-10)

    def test_crossing_zero_uses_an_event(self):
        for sgn in (-1.,1.):
            speed=.028
            for opposing in (.0,.03,.13):
                y=run(schedule(.04,external=sgn*opposing,surface=1.),
                      BASE|dict(v0=sgn*speed,dry=.09),IDEAL)
                t=elapsed(y)
                stop=(M+D)*speed/(.09+opposing)
                distance=.5*speed*stop
                more=.5*max(0.,opposing-.09)/(M+D)*np.maximum(0.,t-stop)**2
                advance=distance-.5*(.09+opposing)/(M+D)*np.maximum(0.,stop-t)**2
                np.testing.assert_allclose(y.x,sgn*(advance-more),atol=4.e-15)
                self.assertAlmostEqual(y.drag_J[-1],.09*(distance+more[-1]),places=16)
                self.assertLess(max(abs(balance(y))),4.e-16)
                if opposing<.09:
                    self.assertEqual(y.v[-1],0.)
                    self.assertAlmostEqual(np.sum(y.stuck)*DT,t[-1]-stop,places=12)

    def test_two_free_masses(self):
        force=.15
        k=12000.
        omega=np.sqrt(k*(1/M+1/D))
        prior=1.
        for refine in (1,2,4):
            w=BASE|dict(series=k,refine=refine)
            y=run(schedule(.02,target=force,surface=1.),w,IDEAL)
            t=elapsed(y)
            center=.5*force*t*t/(M+D)
            dist=force/M/(omega*omega)*(1-np.cos(omega*t))
            np.testing.assert_allclose((M*y.x+D*y.finger)/(M+D),center,atol=1.e-14)
            error=max(abs(y.x-y.finger-dist))
            self.assertLess(error,1.e-9)
            self.assertLess(error,prior*.252)
            prior=error
            self.assertLess(max(abs(balance(y))),5.e-15)

    def test_fixed_load_does_not_observe_bearing_bias(self):
        # The extra 0.01 N in the link is supported at the output joint.
        w=BASE|dict(series=1000.,x0=.00051,extension=.00031, pad=.001,
                    power=1.,gap=.0002,output_dry=.02,noise_uV=0.)
        a=run(schedule(.05,target=.21),w,IDEAL)
        b=run(schedule(.05,target=.21),w|dict(sense_link=1.),IDEAL)
        np.testing.assert_allclose(a.finger,.0002,atol=2.e-14)
        np.testing.assert_allclose(a.actual,.2,atol=2.e-12)
        np.testing.assert_allclose(b.actual,a.actual,atol=2.e-12)
        np.testing.assert_allclose(a.resistance,.01,atol=2.e-12)
        self.assertAlmostEqual(b.sensed[-1]-a.sensed[-1],.01,delta=2.e-5)

    def test_slack_and_higher_stiffness(self):
        speed=.01
        for gap in (.000193,.000211):
            w=BASE|dict(v0=speed,relative=speed,gap=gap,series=1000.,
                        progressive=50000.,knee=3.e-6)
            y=run(schedule(.055,surface=1.),w,IDEAL)
            before=elapsed(y)*speed<.5*gap-1e-10
            np.testing.assert_array_equal(y.finger[before],0.)
            peak_relative=.5*M*D/(M+D)*speed**2
            x=np.sqrt(2*peak_relative/1000.)
            self.assertLess(max(y.x-y.finger)-.5*gap,.8*x)
            self.assertGreater(max(y.x-y.finger)-.5*gap,w["knee"])
            self.assertLess(max(abs(balance(y))),3.e-15)

    def test_first_micro_motion_is_elastic(self):
        force=.0003
        scale=4.e-6
        k=.06/scale*.83/.79*sum([12.,2.5,.71,.79])
        w=BASE|dict(pre=scale,dry=.06)
        y=run(schedule(.013,surface=1.,target=force),w,IDEAL)
        exact=force/k*(1.-np.cos(elapsed(y)*np.sqrt(k/(M+D))))
        self.assertLess(max(abs(y.x-exact)),2.e-11)
        self.assertEqual(y.drag_J[-1],0.)
        self.assertLess(max(abs(balance(y))),5.e-20)

    def test_energy_load_change_and_slack(self):
        t=np.arange(2200)*DT
        u=schedule(.11,target=.4*np.sin(341.*t),surface=1.)
        for pre in (0.,2.e-6,42.e-6):
            w=BASE|dict(dry=.042,per_load=.02,series=28000.,gap=4.e-5,
                        transfer=2.1,pre=pre,hard_share=.1 if pre else 0.,
                        sliding=.82,stribeck=.001,viscous=.33,output_dry=.005)
            y=run(u,w,IDEAL)
            self.assertGreater(y.drag_J[-1],1.e-5)
            self.assertTrue(np.all(np.diff(y.drag_J)>=0.))
            self.assertLess(max(abs(balance(y))),2.e-13)

    def test_viscous_feedback_at_breakaway(self):
        # Driving just above the stationary limit will start a slide,
        # even when moving drag then brings net effort below that limit.
        # Re-evaluating the stationary threshold during the implicit
        # step used to alternate forever between the two branches.
        y=run(schedule(.002,target=.09000001,surface=1.),
              BASE|dict(dry=.09,sliding=.8,viscous=1.),IDEAL)
        terminal=(.09000001-.09*.8)
        expected=terminal*(1.-np.exp(-elapsed(y)/(M+D)))
        np.testing.assert_allclose(y.v,expected,rtol=5.e-9)
        self.assertGreater(y.v[0],0.)

    def test_refuse_invalid_link_settings(self):
        for args in [dict(gap=.01),dict(series=1000.,load_mass=0.),dict(sliding=1.5),
                     dict(pre=1.e-6),dict(transfer=1.),dict(output_dry=-.1),
                     dict(sense_link=1.),dict(hard_share=.5)]:
            with self.assertRaises(Mismatch):
                run(schedule(.001),args,IDEAL)
