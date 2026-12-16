"""Exercise the smooth squeeze, load split and bounded travel estimate."""
import unittest

import numpy as np

from revc.held import Mismatch
from .. import GF
from ..finger import INPUT,run,schedule,balance,FS
from ..transition import Cycle,cycle,measure,record_suite,DEVELOP
from ..grip_drive import gear,TRAVEL,FLEX,FACE,MATCH
from ..encounter import specimen
from ..grip_edges import readback
from ..grip_panel import change,selected
from ..transition import PANEL
from ..unseen import spectrum


class GripCycleTest(unittest.TestCase):
    def test_work_and_momentum_on_both_sides_of_the_backing(self):
        # A heavy 3 g test mass in free space crosses every backing gap.
        for visc in (0.,1.):
            w=FACE|dict(face_mass=.003,face_dash=0.,face_visc=visc,series=3000.,
               magnet=0.,viscous=0.,load_mass=.012,inertia=.000002,
               radius=.04,ratio=4.,extension=.002,refine=4.)
            y=run(schedule(.02,surface=.05),w,dict(drive=0.))
            z=y.carrier-y.finger
            self.assertGreater(max(z),FLEX.ramp+FLEX.gap)
            self.assertLess(min(z),0.)
            self.assertEqual(max(y.actual),0.)
            momentum=.02*y.v+.012*y.carrier_speed+.003*y.speed
            self.assertLess(max(abs(momentum)),1.e-10)
            self.assertLess(max(abs(balance(y))),1.e-10)
            self.assertTrue(np.all(np.diff(y.layer_J)>=0.))
            self.assertEqual(y.layer_J[-1]>0.,visc>0.)

    def test_force_request_is_defined_before_contact(self):
        a,b,c,d,e,n=MATCH.marks()
        x=MATCH.inputs(.0003)
        y=MATCH.inputs(.0017)
        np.testing.assert_array_equal(x[:,0],y[:,0])
        np.testing.assert_allclose(x[[a,b,c,d,e],0],[GF,4.,4.,GF,0.],atol=1.e-15)
        self.assertTrue(np.all(np.diff(x[a:b+1,0])>0.))
        self.assertTrue(np.all(np.diff(x[c:d+1,0])<0.))
        self.assertEqual(len(x),n)
        self.assertFalse(np.any(x[:e,list(INPUT).index("withdraw")]))
        self.assertTrue(np.all(x[e:,list(INPUT).index("withdraw")]))
        with self.assertRaises(Mismatch): Cycle(shape=0.).inputs(.001)
        with self.assertRaises(Mismatch): record_suite("transition",[],0,42,True)

    def test_feedback_never_sees_a_future_grip_change(self):
        a,b,c,d,e,_=MATCH.marks()
        k=gear(8)
        i=3
        gap,w=specimen(i,k["stage"],DEVELOP)
        w["tip_mass"]*=k["place"]
        u=MATCH.inputs(gap)
        y=cycle(i,**k)
        start=b-300
        u[start:,0]=.04
        r=run(u[:b+100],w|k["extra"],k["law"],spectrum(i,True,DEVELOP))
        np.testing.assert_array_equal(y[:start],r[:start])
        self.assertGreater(max(abs(y.request[start:b]-r.request[start:b])),1.)
        self.assertLessEqual(max(abs(y.planned)),k["law"]["velocity_limit"])
        self.assertGreater(max(y.scale)-min(y.scale),.1)
        self.assertGreaterEqual(min(y.scale),.36)
        self.assertLessEqual(max(y.scale),1.95)
        self.assertEqual(max(abs(y.planned[:a])),0.)
        self.assertEqual(max(abs(y.planned[e:])),0.)
        self.assertLess(measure(y,MATCH)["balance_uJ"],.01)

    def test_first_observation_is_real_and_grading_is_independent(self):
        settings=selected()
        rival=change(settings,plan_light=0.)
        y=cycle(5,seed=PANEL,**settings)
        z=cycle(5,seed=PANEL,**rival)
        start,top,end,back,opening,n=MATCH.marks()
        np.testing.assert_array_equal(y.actual[:start],z.actual[:start])
        self.assertGreater(y.probe[start-1],0.)
        self.assertEqual(z.probe[start-1],0.)
        self.assertEqual(z.scale[start-1],1.)
        self.assertGreater(abs(y.scale[start-1]-1.),.1)
        self.assertGreater(max(abs(y.actual[start:top]-z.actual[start:top])),.0001)
        self.assertEqual(readback(y)["completed"],1)
        self.assertAlmostEqual(readback(y)["up_error_gf"],measure(y,MATCH)["up_error_gf"],places=6)
        self.assertTrue(np.all((y.least>0.)==(y.free_fraction==0.)))
        self.assertTrue(np.all((y.peak==0.)==(y.free_fraction==1.)))
        self.assertTrue(np.all(y.least<=y.actual+1.e-12))
        self.assertTrue(np.all(y.peak>=y.actual-1.e-12))
        # Removing a single integration substep must count as a loss.
        y.least[top]=0.
        y.free_fraction[top]=1./6.
        self.assertEqual(readback(y)["completed"],0)
        self.assertAlmostEqual(measure(y,MATCH)["separated_ms"],1./120.)
        y.least[top]=y.actual[top]
        y.free_fraction[top]=0.
        y.actual[end-1]+=GF
        self.assertEqual(readback(y)["completed"],0)
        y.request[start]+=.0001
        with self.assertRaises(Mismatch): readback(y)

    def test_contact_gate_and_bounds(self):
        # A ramp through empty space does not generate motion credit.
        u=schedule(.1,surface=.5,target=np.linspace(GF,.3,FS//10))
        y=run(u,dict(noise_uV=0.,magnet=0.),TRAVEL)
        self.assertEqual(max(y.actual),0.)
        self.assertEqual(max(abs(y.planned)),0.)
        for change in (dict(plan_hz=0.),dict(plan_lag=-.1),dict(plan_slew=0.),
                       dict(plan_support=1.,plan_ramp=0.)):
            with self.assertRaises(Mismatch): run(u,None,TRAVEL|change)
        for stage in (dict(face_span=.001),dict(face_web=45.),dict(face_ramp=.01)):
            with self.assertRaises(Mismatch): run(u,stage)


if __name__=="__main__":
    unittest.main()
