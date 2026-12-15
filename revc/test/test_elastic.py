import math
import unittest
import numpy as np
from revc.elastic import Mechanics,Policy,Loop,FastDamping,motion,held
from revc.held import Mismatch


class TorqueDynamics(unittest.TestCase):
    def test_static_and_frequency_balance(self):
        # Compare the dynamical equations with independent torque balance.
        for fixture in (0.,25.,100.,250.):
            m=Mechanics(fixture=fixture,load=1.5,rotor=.7)
            A,b,link,out=motion(m)
            for f in (0.,1.,20.,50.,100.,163.,500.):
                state=np.linalg.solve((2j*math.pi*f)*np.eye(len(b))-A,b)
                result=np.array([out@state,link@state,state[1]])
                np.testing.assert_allclose(result,m.harmonic(f),rtol=2.e-12,atol=2.e-13)
                if not f:
                    self.assertAlmostEqual(result[0].real,1.)
                    self.assertAlmostEqual(result[1].real,1.)
                    self.assertAlmostEqual(result[2].real,1./m.K+(1./m.Kf if fixture else 0.))

    def test_pure_hold(self):
        # With no feedback only command delay matters. Include intervals
        # shorter than the latency and a noninteger number of samples.
        for age,apply in ((0.,0.),(300.,100.),(612.3,540.6),(350.,2400.)):
            m=Mechanics(fixture=250.)
            p=Policy(sense_us=age,apply_us=apply)
            f=np.array([0.,10.,39.,51.,125.,380.,950.])
            gain=Loop(m,p).frequency(f)[0]
            expected=m.harmonic(f)[0]*np.sinc(f*p.T)*np.exp(-2j*math.pi*f*(apply*1e-6+.5*p.T))
            np.testing.assert_allclose(gain,expected,atol=1.e-11)

    def test_fast_and_slow_agree_when_velocity_is_unused(self):
        for age,apply in ((0.,0.),(300.,100.),(400.,100.),(800.,350.),(350.,2400.)):
            m=Mechanics(fixture=100.)
            p=Policy(kp=.12,ki_hz=8.,sense_us=age,apply_us=apply)
            f=(0.,3.,20.,50.,100.,125.,275.,500.)
            x=Loop(m,p)
            y=FastDamping(m,p)
            self.assertAlmostEqual(x.radius,y.radius,places=10)
            np.testing.assert_allclose(x.frequency(f)[:3],y.frequency(f)[:3],
                                       rtol=1.e-10,atol=1.e-11)

    def test_reconstruct_one_interval(self):
        # Preload the mechanism, filter and delayed targets differently.
        # Recompute the switch in target at an explicit tick.
        p=Policy(hz=2000,sense_us=800.,apply_us=100.,kp=.15,ki_hz=8.,damper=.5)
        m=Mechanics(fixture=100.)
        loop=FastDamping(m,p)
        init=np.array([.5,3.e-6,.015,2.e-6,.012,2.e-6,.02,.03,.125,-.5])
        F,G=held(m,.00005)
        actual=init[:5].copy()
        xlast=init[5]
        velocity=init[6]
        commands=[]
        for j in range(10):
            force=(-.5 if j<8 else .125)-p.B*velocity
            commands.append(force)
            velocity+=loop.alpha*((actual[1]-xlast)*20000.-velocity)
            xlast=actual[1]
            actual=F@actual+G*force
        reference=.45
        err=reference-loop.output@init[:5]
        next_i=.03+p.T*(2.*math.pi)*p.ki_hz*err
        next_u=reference+p.kp*err+next_i
        out=loop.A@init+loop.b*reference
        np.testing.assert_allclose(out,[*actual,xlast,velocity,next_i,next_u,.125],atol=5.e-13)
        np.testing.assert_allclose(commands,loop.fast@np.r_[init,reference],atol=1.e-12)

    def test_reject_invalid(self):
        for m,p in [(Mechanics(rotor=0.),Policy()),(Mechanics(fixture=-1.),Policy()),
                    (Mechanics(),Policy(point='unknown')),(Mechanics(),Policy(hz=0)),
                    (Mechanics(),Policy(sense_us=125.))]:
            with self.assertRaises(Mismatch):
                FastDamping(m,p)
        with self.assertRaises(Mismatch):
            Loop(Mechanics(),Policy()).frequency(1500.)

    def test_resonance_and_delay(self):
        m=Mechanics()
        self.assertGreater(abs(Loop(m,Policy()).frequency(164.)[0][0]),4.)
        p=Policy(kp=.15,ki_hz=8.,damper=.4)
        self.assertGreater(Loop(Mechanics(fixture=250.),p).radius,1.)
        self.assertLess(FastDamping(Mechanics(fixture=250.),p).radius,1.)
