"""Check momentum, work, packet delay and free-object early-contact failures."""
from dataclasses import replace
import unittest
import numpy as np

from ...held import Mismatch
from .. import GF
from ..finger import INPUT,FS
from ..flight import witness,causal
from ..lift import Task,NEW
from ..hoist import setup
from ..meeting import summary,prepare,TOUCH
from ..reciprocal import shear


class Lift(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec=Task(asymmetry=None,sign_b=-1.)
        cls.scene=prepare(8,cls.spec,NEW)
        cls.scene.sensors.update(whole_std=0.,total_scale=1.)
        cls.g=cls.scene.run()

    def test_two_instruments_and_support(self):
        a,b,z=self.g
        # Each frame uses the prior averaged interface load. Directions
        # on the two synthetic sensors point oppositely.
        np.testing.assert_array_equal(z.applied_a[1:],z.shear_a[:-1])
        np.testing.assert_array_equal(z.applied_b[1:],-z.shear_b[:-1])
        self.assertGreater(max(abs(z.bend_a)),.5e-6)
        self.assertGreater(max(abs(z.bend_b)),.5e-6)
        for sign,trace,x,reading in ((1.,a,z.shear_a,z.side_a),(-1.,b,z.shear_b,z.side_b)):
            inds=np.arange(len(x)//20-3)*20
            average=np.mean(x.reshape(-1,20),axis=1)
            np.testing.assert_allclose(reading[inds+60],sign*average[:-3],rtol=0.,atol=1.e-13)
            np.testing.assert_array_equal(reading[inds+79],reading[inds+60])
            np.testing.assert_array_equal(reading[:60],0.)
            self.assertGreater(max(abs(trace.side_adjust)),.03*GF)
        self.assertAlmostEqual(z.side_age[60],.002)
        self.assertAlmostEqual(z.side_age[79],.00295)
        self.assertEqual(z.side_age[59],-1.)

    def test_reciprocal_energy_and_dynamics(self):
        a,b,z=self.g
        d=self.scene
        # Recover the separate contact deflections and stored energies.
        for j,(orient,y,q,travel) in enumerate(((1.,a,z.applied_a,z.bend_a),(-1.,b,z.applied_b,z.bend_b))):
            w=d.devices[j].world
            n=int(w["gain"]>.95)+int(w["gain"]>1.05)
            e=d.commands[j][0,list(INPUT).index("offset_mm")]
            normal=y.carrier-y.foot
            np.testing.assert_allclose(orient*travel,shear(n,normal,e,q),rtol=0.,atol=1.e-14)
        r=witness(self.g,d)
        self.assertTrue(r["feasible"])
        self.assertLess(r["reciprocal_nJ"],50.)
        self.assertLess(r["cross_nJ"],10.)
        self.assertLess(r["motor_nJ"],1.)
        self.assertLess(r["vertical_nJ"],.1)
        np.testing.assert_allclose(np.diff(z.lateral,prepend=0.)*FS*d.block["mass"],
            a.actual-b.actual,rtol=0.,atol=1.e-11)
        np.testing.assert_allclose(np.diff(z.speed,prepend=0.)*FS*d.block["mass"],
            z.floor+z.shear_a+z.shear_b-9.80665*d.block["mass"],rtol=0.,atol=1.e-10)

    def test_held_in_air(self):
        s=self.scene
        m=s.moves[1]
        r=causal(s,self.g,m,{})
        self.assertEqual(r["other_lift"],1)
        self.assertLess(abs(r["adjustment_gf"]-1.),.25)
        k=m["at"]
        f=np.mean(self.g.block.shear_a[k-900:k]+self.g.block.shear_b[k-900:k])
        v=self.g.block.speed
        duration=900./FS
        dv=v[k-1]-v[k-901]
        expected=self.spec.mass*(9.80665+dv/duration)
        self.assertAlmostEqual(f,expected,delta=1.e-9)
        # This window looks still, but the block is still vibrating.
        self.assertGreater(abs(f-self.spec.mass*9.80665),.002)
        self.assertLess(np.ptp(self.g.block.height[k-900:k]),.0001)

    def test_one_true_input_only(self):
        for key in ("tangent","side_read","tangent_inc","offset_inc","offset_mm"):
            s=prepare(8,self.spec,NEW)
            s.commands[0][1,list(INPUT).index(key)]=.5
            with self.assertRaises(Mismatch):
                s.run(5)
        s=prepare(8,self.spec,NEW)
        with self.assertRaises(Mismatch):
            s.devices[0].world["along0"]=0.
            s.run(5)

    def test_cannot_claim_first_contact_from_inertial_signal(self):
        bad=prepare(8,self.spec,NEW,dict(landing=1.))
        a,b,z=bad.run(500)
        self.assertEqual(max(a.actual+b.actual),0.)
        self.assertTrue(z.land_a[-1] and z.land_b[-1])
        a,b,z=self.g
        self.assertFalse(z.land_a[499] or z.land_b[499])
        self.assertGreater(np.argmax(z.land_a),np.argmax(a.actual>0.))
        self.assertGreater(np.argmax(z.land_b),np.argmax(b.actual>0.))

    def test_prediction_is_unsafe_during_acquisition(self):
        spec=replace(self.spec,sign_b=1.)
        results=[]
        for law in ({},TOUCH|dict(entry_ff=1.),TOUCH):
            results.append(summary(prepare(8,spec,NEW,law)))
        self.assertGreater(results[0]["peak_gf"],1.9)
        self.assertLess(results[2]["peak_gf"],1.5)
        self.assertGreater(results[1]["peak_planned_mm_s"],10.)
        self.assertLess(results[2]["peak_planned_mm_s"],2.)

    def test_no_strong_grip_if_surface_missing(self):
        scene=prepare(8,replace(self.spec,opening=20.),NEW)
        # A target above the initial pressure limit needs a valid grip.
        a,b,z=scene.run(scene.plan.marks()[1])
        self.assertTrue(z.denied[-1])
        self.assertFalse(np.any(a.actual+b.actual))
        self.assertEqual(a.request[-1]+b.request[-1],0.)
        self.assertTrue(np.all(z.denied[np.argmax(z.denied):]))

    def test_position_correction_cannot_authorize_a_squeeze(self):
        for method,denial in (("careful",1),("stroke",0)):
            s=setup(1,method)
            a,b,z=s.run(s.plan.marks()[1]+1)
            self.assertEqual(z.denied[-1],denial)
            rise=s.plan.marks()[0]
            stable=slice(rise-800,rise)
            # Before the programmed squeeze, a position correction
            # should not ask the fingers to compress the object.
            spread=max(max(abs(v.planned[stable])) for v in (a,b))
            self.assertGreater(min(min(v.actual[stable]) for v in (a,b)),.5*GF)
            if denial:
                self.assertGreater(spread,.01)
                self.assertEqual(a.request[-1],0.)
            else:
                self.assertLess(spread,1.e-10)
                self.assertAlmostEqual(.5*(a.request[-1]+b.request[-1]),4.,places=6)

    def test_shear_velocity_for_the_same_heavy_block(self):
        for method,success in (("stroke",False),("staged",True)):
            s=setup(4,method)
            a,b,z=s.run(s.moves[1]["at"])
            k=np.argmax(z.height>0.)
            launch=FS*(z.lift[k]-z.lift[k-1])
            if success:
                self.assertLess(launch,.012)
                self.assertLess(max(abs(z.slip_a)),.0001)
                self.assertGreater(z.height[-1],.019)
            else:
                self.assertGreater(launch,.030)
                self.assertGreater(max(abs(z.slip_a)),.008)
                self.assertLess(z.height[-1],.010)

    def test_proportional_limit_covers_the_entire_cycle(self):
        from ..sharing import tune,CAP
        s=tune(9,seed=3712246)
        g=s.run()
        a,b,z=g
        goal=s.commands[0][:,0]
        low=goal<=.018
        self.assertLessEqual(max(abs(z.split_N[low])-goal[low]*CAP["low_share"]),1.e-12)
        self.assertLessEqual(max(abs(z.split_N)-goal*.12),1.e-12)
        self.assertLessEqual(max(abs(z.split_N)),.18)
        self.assertFalse(z.denied[-1])
        for m in s.moves[::2]:
            check=causal(s,g,m,{})
            self.assertTrue(check["bilateral"])
            self.assertLess(check["worst_step_gf"],.0625)
        denied=tune(9)
        denied.rule["low_share"]=.13
        with self.assertRaises(Mismatch): denied.run(5)
