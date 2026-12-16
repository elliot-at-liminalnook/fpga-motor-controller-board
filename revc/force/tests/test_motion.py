"""Inertial bias, reference timing and actual acceleration are different signals."""
import unittest

import numpy as np

from ...held import Mismatch
from ..finger import DT,FS,schedule,run,balance
from ..inertial import G,pose,sample,reference,weigh,calibration,clock
from ..motion import experiment,LOCALIZED,Strategy,result


class MotionTests(unittest.TestCase):
    def test_independent_rotational_acceleration(self):
        # Differentiate the inertial-frame Cartesian trajectory twice
        # instead of using the simulator's rotating-frame expressions.
        for task in ("quick","turn","away","toward"):
            movement=pose(18000,task)
            x,y=movement.radius if task!="away" else (.031,-.008)
            s,c=np.sin(movement.theta),np.cos(movement.theta)
            ax=np.diff(x*c-y*s,n=2)/DT**2
            ay=np.diff(x*s+y*c,n=2)/DT**2+G
            a=np.column_stack((c[1:-1]*ax+s[1:-1]*ay,-s[1:-1]*ax+c[1:-1]*ay))
            m=movement.at((x,y))[1:-1]
            # Exclude the smooth stop, which has discontinuous jerk.
            mask=abs(np.arange(1,len(s)-1)*DT-.34)>.0001
            np.testing.assert_allclose(m[mask],a[mask],rtol=0.,atol=3.e-6)

    def test_sample_hold_and_no_future_motion(self):
        n=18000
        for rate in (1600,2000):
            for phase in (0.,.1,.87):
                for lag in (0.,.00005,.00019):
                    take,send=clock(n,rate,phase,lag)
                    age=np.arange(n)-take[send]
                    self.assertGreaterEqual(age.min(),lag*FS-1.e-9)
                    self.assertLessEqual(age.max(),lag*FS+1+FS/rate)
        p=pose(n,"quick",offset=.3)
        for name in ("near","gyro","pair"):
            a,cl=reference(p,145,name,temp=4.)
            self.assertFalse(cl)
            z,_=reference(pose(n,"still"),145,name,temp=4.)
            np.testing.assert_array_equal(a[:6001],z[:6001])
        _,cl=sample(np.ones((n,2))*3*G,145)
        self.assertTrue(cl)

    def test_mass_identification(self):
        for i in range(16):
            coeff,y,raw=calibration(i)
            self.assertLess(max(abs(raw@coeff[:2]+coeff[2]-y)),.04)
            m,z=weigh(i,.005,9500.,29.)
            self.assertLess(abs(m-.005),.000015)
            self.assertLess(abs(z),.0025)

    def test_frame_impulses_and_work(self):
        u=schedule(.04,surface=1.,base_accel=4.)
        w=dict(magnet=0.,viscous=0.,load_mass=.010,tip_mass=.004,series=800.,
               face_mass=.0003,face_spring=80.,face_dash=.3)
        y=run(u,w,dict(drive=0.))
        # Integrate reaction on each mass independently, starting at rest.
        dy=np.diff(y.carrier_speed,prepend=0.)/DT
        dz=np.diff(y.speed,prepend=0.)/DT
        np.testing.assert_allclose(y.inward-y.actual,(dz+4.)*.0003,atol=2.e-10)
        np.testing.assert_allclose(y.joint-y.inward,(dy+4.)*.010,atol=2.e-10)
        np.testing.assert_allclose(y.bridge,y.inward+(dy+4.)*.004,atol=2.e-10)
        np.testing.assert_allclose(y.work,4.*(.010*y.carrier+.0003*y.finger),atol=1.e-12)
        self.assertLess(max(abs(balance(y))),2.e-11)
        with self.assertRaises(Mismatch):
            run(u,w,dict(sag=1.))

    def test_opposite_carriage_virtual_work(self):
        # Use the individual forces on the two sliders, without the
        # combined generalized-mass formula used by the main simulation.
        p=pose(1300,"quick",offset=-.28)
        x=schedule(1300./FS,surface=1.)
        p.apply(x,np.zeros(len(x)))
        arm=.65
        m,M=.013,.016
        h,H=.003,.004
        delta=np.array([.005,-.007])
        w=dict(load_mass=m+M*arm**2,tip_mass=h+H*arm**2,series=740.,
            opposed=M*(arm+arm**2),opposed_tip=H*(arm+arm**2),counter_arm=arm,
            counter_dx=delta[0],counter_dy=delta[1],viscous=0.,magnet=0.)
        y=run(x,w,dict(drive=0.))
        a=np.diff(y.carrier_speed,prepend=0.)/DT
        # The carriage coordinate changes slightly during one frame.
        # Use the average over six left endpoints for the centrifugal term.
        old=np.r_[0.,y.carrier[:-1]]
        avg=old+5./12.*(y.carrier-old)
        v=p.at(p.radius)[:,0]+a-avg*p.velocity**2
        reverse=p.at(p.radius+delta)[:,0]-arm*(a-avg*p.velocity**2)
        np.testing.assert_allclose(y.joint,m*v-arm*M*reverse,atol=4.e-8)
        np.testing.assert_allclose(y.bridge,h*v-arm*H*reverse,atol=4.e-8)
        self.assertLess(max(abs(balance(y))),1.e-10)

    def test_delayed_prediction_matches_sample_calculation(self):
        from scipy.signal import lfilter
        v=np.sin(14.*np.arange(800)*DT)
        y=run(schedule(.04,reference_a=v,surface=.4),loop=dict(time_lead=.0023))
        b=-np.expm1(-2.*np.pi*90.*DT)
        def filtered(x):
            return lfilter([b],[1.,b-1.],x)
        extra=filtered(filtered(np.diff(v,prepend=0.)/DT))
        np.testing.assert_allclose(y.acceleration,filtered(v+.0023*extra),atol=1.e-10)

    def test_guide_restoring_force_and_geometry(self):
        from ..guide import Leaf
        l=Leaf()
        d=.00005
        f,y,s=l.bend(d)
        self.assertAlmostEqual(f/(d*l.k),1.,delta=3.e-6)
        self.assertAlmostEqual(y/(.6*d**2/l.length),1.,delta=1.e-5)
        self.assertAlmostEqual(s/(3.*l.E*d*l.t/l.length**2),1.,delta=3.e-6)
        self.assertAlmostEqual(Leaf(t=2.*l.t).axial/l.axial,8.)
        with self.assertRaises(Mismatch): l.bend(d,l.axial)
        a=l.bend(.008,.4,13)
        b=l.bend(.008,.4,54)
        np.testing.assert_allclose(a,b,rtol=1.e-8)

    def test_measurement_path_around_the_guide(self):
        u=schedule(.04,surface=.5,base_accel=4.)
        w=dict(magnet=0.,viscous=0.,load_mass=.010,tip_mass=.004,series=800.,
               guide_k=42.,guide_b=.025,output_dry=.001)
        a=run(u,w,dict(drive=0.))
        b=run(u,w|dict(guide_read=1.),dict(drive=0.))
        np.testing.assert_array_equal(a.carrier,b.carrier)
        np.testing.assert_allclose(b.bridge-a.bridge,b.guide,atol=5.e-11)
        dv=np.diff(b.carrier_speed,prepend=0.)/DT
        np.testing.assert_allclose(b.joint-b.guide,(dv+4.)*.01,atol=1.e-9)
        self.assertLess(max(abs(balance(b))),1.e-10)

    def test_bounded_compensation_and_no_truth_input(self):
        u=schedule(.02,base_accel=0.,surface=1.,reference_a=800.)
        y=run(u,loop=dict(trim_mass=.005))
        self.assertGreater(y.acceleration[-1],19.)
        self.assertLessEqual(y.acceleration.max(),2.*G)
        self.assertAlmostEqual(y.corrected[-1]-y.sensed[-1],-.005*y.acceleration[-1])
        y=run(schedule(.02,surface=1.,base_accel=5.),loop=dict(trim_mass=.005))
        np.testing.assert_array_equal(y.corrected,y.sensed)
        r=result(2,"away","without",Strategy(source=""))
        self.assertFalse(r["contact"])
        y,row,_,_=experiment(2,"away",LOCALIZED)
        self.assertGreater(row["trim_g"],4.)
        self.assertGreater(y.actual[8620],.008)


if __name__=="__main__":
    unittest.main()
