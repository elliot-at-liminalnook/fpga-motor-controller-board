"""Energy, fault handling, gearing and numerical sensitivity of the multi-shaft bench."""
import csv
import math
import unittest
from dataclasses import replace

import numpy as np
from revc import flex_arm as f
from revc.held import Mismatch


def read(stem='flex-arm-results'):
    def convert(x):
        try:return float(x)
        except ValueError:return x
    with (f.EVIDENCE/(stem+'.csv')).open() as file:
        return [{k:convert(v) for k,v in r.items()} for r in csv.DictReader(file)]


class Geartrain(unittest.TestCase):
    def test_reference_dynamics(self):
        self.assertIn('501 matrix states',f.analytic()['reference'])

    def test_inputs(self):
        runs=list(f.cases())
        self.assertEqual((len(runs),len({t.label for t in runs})),(74,74))
        self.assertEqual(sum(4*t.frames for t in runs),1519360)
        self.assertEqual(set(f.SELECT)-{t.label for t in runs},set())
        t=f.Run('test')
        self.assertEqual(len(t.line().split()),234)
        for bad in (dict(cut=120),dict(failed=1),dict(snapped=4),
                    dict(backup=(90,12)),dict(clearance=-1),dict(rate=1.2),
                    dict(band_hz=0.),dict(damping=-.25),dict(timing='instant'),
                    dict(rest=8700),dict(primary=0.)):
            with self.assertRaises(Mismatch):replace(t,**bad).line()

    def test_inertia_reconciliation(self):
        for kind in (f.BASE,f.LIGHT):
            a=f.Run('sample',backup=kind)
            data=list(map(float,a.line().split()[1:8]))
            _,_,_,_,j,c,l=f.arm.lb.body(a.body())
            for i in range(4):
                J,ratio,*_=a.shaft(i)
                if i%2==0:j+=J
                else:
                    j+=J/(ratio*ratio)
                    c+=J/ratio
                    l+=J
            for u,v in zip(data[:3],(j,c,l),strict=True):self.assertAlmostEqual(u,v)

    def test_trajectory_energy(self):
        # One moving state with no springs wound but both elbow rotors
        # translating on the shoulder. Independently build the kinetic sum.
        rig=f.Run('sample')
        n=rig.frames
        zero=np.zeros(n)
        ones=np.ones(n)
        data=dict(H_q=zero,arm_q=zero,H_w=ones,arm_w=2.*ones,loss=zero)
        mat=f.arm.lb.model(rig.body())
        data['stored']=(.5*mat['HH']+2.*mat['HE']+2.*mat['EE'])*ones
        trace={k:zero for k in f.COLUMNS}
        for j,p in enumerate(f.BRANCHES):
            trace[p+'_w']=trace[p+'_max_speed']=ones*(1+j%2)
        self.assertLess(f.verify_energy(rig,data,trace)[0],1.e-12)
        for k in ('backE_w','mainH_q','mainE_heat','mainE_max_speed'):
            wrong=trace[k].copy()
            wrong[2]+=-.1 if 'max' in k else .1
            with self.assertRaises(Mismatch):
                f.verify_energy(rig,data,dict(trace,**{k:wrong}))

    def test_results(self):
        rows=read()
        f.check(rows)
        for key in ('mainH_heat_J','backE_heat_J','balance_check_J','balance_J'):
            with self.assertRaises(Mismatch):f.check([{**rows[0],key:1.},*rows[1:]])
        for row in rows:
            self.assertLess(row['balance_check_J'],2.e-8)
            self.assertLess(row['balance_J'],2.e-4)
            for branch in f.BRANCHES:self.assertGreaterEqual(row[branch+'_damper_J'],0.)
            for job in f.arm.AXES:
                self.assertEqual(row[job+'_flags']==0,row[job+'_stop']<0)
                self.assertGreaterEqual(row[job+'_twist_deg'],0.)
                self.assertTrue(math.isfinite(row[job+'_peak_A']))

    def test_motion_boundaries(self):
        d={q['case']:q for q in read()}
        for key in ('standard','rotor','blend'):
            a,b=d[key],d[key+'_fine']
            for j in ('H_stop','arm_stop'):self.assertEqual((a[j],b[j]),(-1,-1))
            self.assertLess(abs(a['tip_peak_mm']-b['tip_peak_mm']),.05)
            self.assertLess(abs(a['net_J']-b['net_J']),.05)
            self.assertLess(abs(a['H_peak_A']-b['H_peak_A']),.10)
            self.assertGreater(d[key+'_release']['H_stop'],d[key+'_release']['latch'])
            self.assertEqual(d[key+'_close']['H_stop'],-1)
        self.assertEqual(d['standard_quick']['H_max_residual'],2548)
        self.assertGreater(d['standard_soft']['tip_peak_mm'],200.)
        self.assertEqual(d['standard_slack']['H_flags'],33280)
        self.assertEqual(d['blend_slack']['H_flags'],0)
