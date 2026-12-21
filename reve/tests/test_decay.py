from dataclasses import replace
from itertools import product
import json
import csv
import unittest

import numpy as np
from scipy.linalg import expm,logm
from scipy.integrate import solve_ivp

from reve.controller import decay as d
from reve.controller.identify import Refusal
from reve.lab.records import EVIDENCE,digest


def independent():
    # Synthetic ideal, supported machine with different resistance axes
    # and inductance axes. No active pulse model or fitted timing data.
    e=d.Envelope('TEST',40.,20.,2.,10.,.7,.001,True,True,True)
    R=np.array([[.031,.004],[.004,.028]])
    L=np.array([[14.,-1.8],[-1.8,9.]])*1e-6
    w=np.array([1.e-6,2.e-6,3.e-6])
    t=(np.arange(64)*10.+25)*1.e-6
    phases=np.stack([np.cos(np.arange(3)*2*np.pi/3),np.sin(np.arange(3)*2*np.pi/3)],axis=1)
    amp=np.zeros((6,3,1,len(t),3))
    bus=np.full((6,3,1),36.)
    delay=125e-9
    for k,z in enumerate([[1,0,0],[0,1,0],[0,0,1],[0,1,1],[1,0,1],[1,1,0]]):
        for j,seconds in enumerate(w):
            applied=(np.array(z)@phases)*24.
            gen=solve_ivp(lambda _,x:np.linalg.solve(L,applied-R@x),
                          (delay,seconds),np.zeros(2),rtol=1.e-12,atol=1.e-13)
            free=solve_ivp(lambda _,x:np.linalg.solve(L,-R@x),
                          (seconds,t[-1]),gen.y[:,-1],t_eval=t,rtol=1.e-12,atol=1.e-13)
            amp[k,j,0,:,:]=free.y.T@phases.T
    edge=d.EXCITE[:,None,None,:]*w[None,:,None,None]
    rec=d.Record('TEST',w,t,amp,bus,delay,edge,0.,1.,1.,.1,10.,True)
    return e,rec,R,L


class Decay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.e,cls.v,cls.R,cls.L=independent()

    def test_noncommuting(self):
        self.assertGreater(np.linalg.norm(self.R@self.L-self.L@self.R),1.e-10)
        for mode,n in product(('difference','gap','timed'),(1,2,4,8)):
            r=d.infer(self.v,self.e,mode,n)
            self.assertEqual(r.diagnostic(),'')
            self.assertLess(r.validation,1e-10)
            self.assertLess(r.holdback,1e-10)
            for a,b in [(r.R,self.R),(r.L,self.L)]:
                np.testing.assert_allclose(a,b,rtol=1e-10,atol=1e-17)
        r=d.infer(self.v,self.e,'single')
        self.assertGreater(r.validation,.04)
        self.assertTrue(r.diagnostic())

    def test_analytic_actions(self):
        cases=[np.eye(2),np.array([[1.,.17],[0.,1.]]),np.array([[1.,.17],[-.15,1.]]),
               np.array([[1.,.17],[.15,1.]])]
        for g,t in product(cases,[.0001,.005,.3,.9]):
            with self.subTest(g=g,t=t):
                expected=expm(-g*t)
                np.testing.assert_allclose(d.matrix_log(expected),logm(expected),atol=1e-11)
                np.testing.assert_allclose(d.decay(g,t),expected,atol=1e-12)

    def test_refuse(self):
        for item in [dict(verified_support=False),dict(independently_stopped=False),
                     dict(separate_veto=False),dict(case='UNRELATED'),dict(current_ceiling=9.),
                     dict(reaction_Nm=.1),dict(duration_s=.05),dict(energy_J=.5),
                     dict(bus_ceiling=35.),dict(energy_J=np.inf),dict(travel_rad=0.)]:
            with self.assertRaises(Refusal):
                d.infer(self.v,replace(self.e,**item))
        for item in [dict(amp=self.v.amp[...,1:]),dict(amp=self.v.amp*np.nan),
                     dict(complete=False),dict(amp=self.v.amp*0.),dict(movement_rad=.02),
                     dict(falling_s=None),dict(group_s=self.v.group_s[::-1]),
                     dict(bus=self.v.bus*1.2),dict(falling_s=self.v.falling_s[...,::-1])]:
            with self.assertRaises(Refusal):
                d.infer(replace(self.v,**item),self.e,'timed')

    def test_identical_scale_blind_spot(self):
        v=replace(self.v,amp=self.v.amp*.90)
        r=d.infer(v,self.e)
        self.assertEqual(r.diagnostic(),'')
        np.testing.assert_allclose(r.R,self.R/.90,rtol=1e-9)
        np.testing.assert_allclose(r.L,self.L/.90,rtol=1e-9)

    def test_fine_and_failed_coarse_models(self):
        stamp=json.loads((EVIDENCE/'pulse-model.json').read_text())
        for group in ('inputs','outputs'):
            for path,dig in stamp[group].items():
                self.assertEqual(digest(path),dig)
        with open(EVIDENCE/'pulse-model.csv') as f:rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),7)
        self.assertGreater(max(float(r['coarse_A']) for r in rows),.08)
        self.assertLess(max(float(r['nonlinear_reading_A']) for r in rows),.00005)
