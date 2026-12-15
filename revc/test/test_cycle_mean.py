"""Independent endpoint, non-periodic and error tests."""
from dataclasses import replace
import math
import unittest
import numpy as np
from scipy.integrate import solve_ivp
from revc import cycle_mean as est
from revc.held import Mismatch


class Endpoint(unittest.TestCase):
    def setUp(self):
        self.p=est.wc.Point(est.wc.ac.Axis('H',series=.005,util=.84,reduction=1.5),
                            37.8,15000,.05,12.)

    def test_independent_nonperiodic(self):
        # Integrate the original phase equations in SI units with a rotating
        # magnet. Start from arbitrary unbalanced q and d. Duty need not be
        # consistent with any requested current. Use the same final phase
        # currents for the next distinct set of widths.
        p=self.p
        dt=1./p.hz
        r=p.axis.Rs
        x=np.array([1.3,7.4,-8.7])
        phi=np.array([0.,-math.tau/3,math.tau/3])+.71
        for k,d in enumerate([[.88,.15,.31],[.24,.29,.44],[.5,.5,.5],[.7,.1,.9]]):
            mid=phi+(k+.5)*p.step
            d=np.array(d)
            ends=np.unique(np.r_[0.,.5*(1.-d),.5*(1.+d),1.])*dt
            state=np.r_[x,0.,0.]
            for a,b in zip(ends,ends[1:]):
                hi=(abs((a+b)/dt-1.)<d).astype(float)
                v=(hi-hi.mean())*p.v
                def ode(t,y):
                    i=y[:3]
                    theta=mid+(t/dt-.5)*p.step
                    di=(v-r*i-p.emf*np.cos(theta))/p.inductance
                    return np.r_[di,(2./(3.*dt))*np.array([i@np.cos(theta),-i@np.sin(theta)])]
                result=solve_ivp(ode,(a,b),state,rtol=1.e-11,atol=1.e-12)
                self.assertTrue(result.success)
                state=result.y[:,-1]
            got=est.estimate(x[None,:],state[None,:3],np.exp(1j*mid)[None,:],
                     d[None,:],r,p.inductance,p.v,p.hz,p.step)
            self.assertLess(abs(got[0]-complex(*state[3:])),1.e-8)
            x=state[:3]

    def test_endpoint_recovery(self):
        for f in (1.,.55):
            for w in (0.,-12.,12.,24.):
                p=replace(self.p,factor=f,speed=w)
                obs=est.signals(p,243)
                for lag in (-24.,0.,24.):
                    fit=est.Fit(shift_ns=lag,known_ns=lag)
                    expected=est.truth(p,obs,lag*1.e-9*p.hz)
                    got=est.reconstruct(p,obs,fit)
                    self.assertLess(abs(got-expected).max(),1.e-8)

    def test_polynomial(self):
        p=replace(self.p,speed=24.,factor=.55)
        obs=est.signals(p,243)
        ref=est.truth(p,obs)
        low=abs(est.reconstruct(p,obs,mode='second')-ref).max()
        high=abs(est.reconstruct(p,obs,mode='fourth')-ref).max()
        self.assertLess(high,.00003)
        self.assertLess(high,low/100.)

    def test_wrong_sign(self):
        rows={r['condition']:r for r in est.compare(replace(self.p,factor=.55),'test','small')}
        self.assertLess(rows['exact']['raw_A'],0.)
        self.assertGreater(rows['exact']['measured_A'],.025)
        self.assertLess(rows['high_L']['measured_A'],0.)
        self.assertEqual(rows['high_L']['reversal'],1)
        self.assertTrue(rows['late']['mean_miss'])
        self.assertFalse(rows['known_late']['mean_miss'])

    def test_no_lookahead_or_command(self):
        p=self.p
        s=est.signals(p,243)
        a=est.reconstruct(p,s)
        np.testing.assert_array_equal(est.reconstruct(replace(p,amps=39.),s),a)

    def test_wrong_pulse_sign(self):
        p=self.p
        obs=est.signals(p,243)
        wrong=(obs[0],1.-obs[1],*obs[2:])
        bias=abs(est.reconstruct(p,wrong)-est.truth(p,obs))
        self.assertGreater(bias.mean(),.05)

    def test_invalid(self):
        with self.assertRaises(Mismatch):est.Fit(L=0.)
        with self.assertRaises(Mismatch):est.Fit(shift_ns=float('nan'))
        p=self.p
        with self.assertRaises(Mismatch):est.reconstruct(p,est.signals(p,243),est.Fit(shift_ns=24000.))
        with self.assertRaises(Mismatch):est.reconstruct(p,est.signals(p,243),est.Fit(known_ns=24.),'fourth')
