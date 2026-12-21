"""Compare width perturbations, causal time evolution and a complex gain."""
import unittest

import numpy as np
from scipy.linalg import expm

from ..lab import sample_window as sw,carrier_fit as cf,slot_check as sc,window_check as wc


def derivative(x,m,n,d):
    # Independent integration of a rectangular pulse. The filter's first
    # state follows current plus a derivative. The second follows the first.
    L,r,*_=sw.b.constants(x,d)
    a,b,h=m.constants()
    A=np.zeros((5,5))   # i, f1, f2, integral(i), held voltage
    A[0,[0,4]]=[-r/L,1./L]
    A[1,:]=h*A[0,:]/a
    A[1,0]+=1./a
    A[1,1]=-1./a
    A[2,1]=1./b
    A[2,2]=-1./b
    A[3,0]=1.
    times=(sw.start(n)+.5+np.arange(n))/25.
    def simulate(w):
        v=np.zeros(5)
        rise=.5*(1.-w)+m.latency*1.e-9/sw.TS
        fall=rise+w
        t=0.
        result=[]
        for j in range(3):
            samples=[]
            knots=[(k,'sample') for k in times]+[(1.,'end')]
            if not j:knots.extend([(rise,'rise'),(fall,'fall')])
            for k,event in sorted(knots):
                v=expm(A*(k+j-t))@v
                t=k+j
                if event=='rise':v[4]=1.
                if event=='fall':v[4]=0.
                if event=='sample':samples.append(v[2])
            result.append([v[3],v[0],x.read*np.mean(samples)])
            v[3]=0.
        return np.array(result)
    delta=.000002
    return (simulate(m.duty+delta)-simulate(m.duty-delta))/(2.*delta)


class Sampling(unittest.TestCase):
    def test_physical_step_both_directions_and_rates(self):
        for k in (1,3):
            w=np.full((2400,k),3.)
            w[400:700]+=1.
            w[700:]-=1.
            r=wc.transition(w,3.,1.,k)
            self.assertTrue(r['clear'])
            self.assertAlmostEqual(r['down'],.05/k)
            w[700,0]=1.6
            overshoot=wc.transition(w,3.,1.,k)
            self.assertAlmostEqual(overshoot['high'],.2)
            self.assertFalse(overshoot['clear'])
            w[700,0]=2.
            w[-1,-1]=2.05
            late=wc.transition(w,3.,1.,k)
            self.assertEqual(late['down'],-1.)
            self.assertFalse(late['clear'])

    def test_center_and_early_budget(self):
        for n in range(1,26):
            left=sw.start(n)
            center=(left+.5*n)/25.
            self.assertAlmostEqual(.5+sw.b.SHIFT-center,sw.shift(n))
            self.assertLessEqual(left+n,25)
            self.assertTrue(center in (.5,.52))
        self.assertAlmostEqual(sw.spare(25),1./3.)
        self.assertAlmostEqual(sw.spare(1),25./3.)
        for n in [-1,0,26]:
            with self.assertRaises(ValueError):sw.start(n)

    def test_motion_sweep_includes_the_prior_profile(self):
        t=np.linspace(-.002,.13,1000)
        for case in ('sweep_417','vibrate'):
            a=sc.trajectory(case,45.,1.2,.7)(t)
            b=sc.prior('vibrate',45.,1.2,.7)(t)
            np.testing.assert_allclose(a,b,rtol=1.e-10,atol=1.e-10)

    def test_against_two_finite_changes(self):
        d=cf.methods()['fast_full']
        for n,k,angle in ((25,'BW',.5),(17,'D50',.65),(12,'M83',.35),
                          (1,'GBM',.8),(2,'N34',.12)):
            model=sw.Meter(angle,112.,1.4,.22)
            x=sw.b.rp.Cell(k,.72,1.35,1.01)
            expected=derivative(x,model,n,d)
            p=sw.build(x,model,n,d)
            z=np.zeros(3)
            actual=[]
            for k in range(3):
                val=int(k==0)
                end=z*p.decays+p.source*val
                actual.append([p.amp*z[0]+p.during*val,end[0]/p.scale,
                                p.read*(p.measured@z+p.direct*val)])
                z=end
            np.testing.assert_allclose(actual,expected,atol=2.e-8,rtol=2.e-8)

    def test_timing_in_both_cuts(self):
        d=cf.methods()['fast_mid']
        for axis in ('q','u'):
            x=sw.b.rp.Cell('MAD',.72,.78,.99,axis=axis)
            for n in (1,4,13,25):
                p=sw.build(x,sw.Meter(.625,150.),n,d)
                f,N,G,S,A,Y=sw.response(x,p,d)
                M,B,C,D=sw.matrix(x,p,d)
                for k in (35,101,208,401,720,1518):
                    q=np.exp(2j*np.pi*sw.TS*f[k])*np.eye(len(M))-M
                    sim=C@np.linalg.solve(q,B)+D
                    np.testing.assert_allclose(sim[[0,1,3],0],[S[k],A[k],Y[k]],atol=2.e-11,rtol=1.e-11)
                    np.testing.assert_allclose(sim[2,1:],[-N[k]/(1.+N[k]),-G[k]/(1.+G[k])],
                                               atol=2.e-11,rtol=1.e-11)
