"""Independent tests for the arm stimulus, state scoring and failure injections."""
import math
import unittest
from dataclasses import replace

import numpy as np

from revc import arm_trial as u
from revc.held import Mismatch


def fake(t):
    x = {k:np.zeros(t.frames) for k in u.HEAD}
    x['V'][:] = t.supply
    x['frame'][:] = np.arange(t.frames)
    for p,a in zip(u.AXES,u.STROKE):
        x[p+'_target'],x[p+'_target_w'] = u.reference(t.frames,a,t.travel)
        x[p+'_active'][:] = 1.
        for k in u.PHASE:x[p+'_'+k][:] = 700
    return x


class Arm(unittest.TestCase):
    def test_sweep(self):
        cases = list(u.cases())
        self.assertEqual(len(cases),63)
        self.assertEqual(len({t.label for t in cases}),len(cases))
        self.assertEqual(sum(t.frames*2 for t in cases),565560)
        self.assertTrue(set(u.VIEW)<=set(t.label for t in cases))
        for t in cases:
            fields = t.line().split()
            self.assertEqual(len(fields),106)
            self.assertEqual((fields[27],fields[67]),(t.shoulder,t.elbow))
            self.assertEqual([int(fields[i]) for i in (38,78)],[12,8])
            self.assertEqual(fields[34],fields[74])
            self.assertEqual(fields[33],fields[73])
            self.assertEqual([int(fields[i]) for i in (32,72)],[1344,1344] if t.shift else [2068,1680])

    def test_cross_motion(self):
        q = u.Trial('test')
        hh,he,ee,h,e,upper,lower = u.geometry(q.body())
        mass = upper+lower
        # A wrist mass changes every element of the symmetric matrix.
        for x in (.01,.5,1.):
            data = u.geometry(replace(q,load=x).body())
            for a,b in zip(data,(hh+mass*mass*x,he+lower*mass*x,ee+lower*lower*x,
                                 h+9.80665*mass*x,e+9.80665*lower*x,upper,lower)):
                self.assertAlmostEqual(a,b)
        v = replace(q,load=.5,model_load=0.)
        self.assertEqual(q.body(),v.body(True))
        self.assertNotEqual(q.body(),v.body())

    def test_independent_target(self):
        t = u.Trial('both')
        x = fake(t)
        q,v = x['H_target'],x['H_target_w']
        self.assertEqual(q[u.START-1],0.)
        self.assertAlmostEqual(q[u.START+t.travel//2-1],.04)
        self.assertAlmostEqual(v.max(),.08*1.875/.097)
        self.assertAlmostEqual(v.min(),-.08*1.875/.097)
        self.assertEqual(q[t.end-1],0.)
        self.assertAlmostEqual(q.max(),.08)
        result = u.score(t,x)
        self.assertAlmostEqual(result['H_peak_mrad'],80.)
        self.assertAlmostEqual(result['arm_peak_mrad'],40.)
        x['H_target'][6] += 1.e-5
        with self.assertRaises(Mismatch):u.score(t,x)

    def test_linear_space(self):
        a = u.Trial('test').body()
        for h,e,s,t in [(0.,0.,.4,0.),(math.pi/2.,-math.pi/2.,.16,.24),
                        (0.,math.pi,.08,0.),(math.pi/2.,0.,0.,.4)]:
            r = u.fingertip(h,e,a)
            self.assertAlmostEqual(r[0],s)
            self.assertAlmostEqual(r[1],t)

    def test_persistence(self):
        x = np.zeros(220)
        self.assertEqual(u.settled(x,20,.08),0.)
        self.assertEqual(u.settled(x[:-1],20,.08),'')
        x[20] = -.00161
        self.assertEqual(u.settled(x,20,.08),'')
        self.assertAlmostEqual(u.settled(np.r_[x,0.,0.],20,.08),.1)
        x[20] = .0016
        self.assertEqual(u.settled(x,20,.08),0.)
        self.assertEqual(u.settled(x,20,.04),'')

    def test_missed_defect(self):
        t = u.Trial('test',shoulder='writer',after=500)
        x = fake(t)
        x['H_expected'][t.fault:] = 5.
        x['H_request_uA'][t.fault:] = -5000000.
        x['H_mean'][t.fault+1:] = -5.
        data = u.score(t,x)
        self.assertEqual(data['H_worst_current_A'],10.)
        self.assertEqual(data['H_stop'],-1)
        x['H_request_uA'][t.fault:] *= -1.
        with self.assertRaises(Mismatch):u.score(t,x)

    def test_power_meter(self):
        t = u.Trial('test')
        x = fake(t)
        k = 100
        x['H_dc'][k:k+2] = [10.,-2.]
        x['arm_dc'][k:k+2] = [-2.,-3.]
        for a in u.AXES:x[a+'_energy'] = np.cumsum(x[a+'_dc']*t.supply*u.DT)
        y = u.score(t,x)
        self.assertAlmostEqual(y['in_J'],8.*t.supply*u.DT)
        self.assertAlmostEqual(y['back_J'],5.*t.supply*u.DT)
        self.assertAlmostEqual(y['net_J'],3.*t.supply*u.DT)
        x['arm_energy'][k] *= -1.
        with self.assertRaises(Mismatch):u.score(t,x)

    def test_damaged_trace(self):
        t = u.Trial('test')
        for k in ('H_q','H_shaft','mismatch','H_stop','H_p1w','arm_residual','arm_p2v','arm_trip'):
            x = fake(t)
            x[k][101] += .1
            with self.assertRaises(Mismatch):u.score(t,x)
        for key,value in [('law',3),('travel',120),('steps',0),('limit',61.),('layout','buy'),
                          ('elbow','fake'),('after',-1),('sag',-1.)]:
            with self.assertRaises(Mismatch):replace(t,**{key:value}).line()
