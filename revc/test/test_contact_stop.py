"""Check contact causality, effective mass and deliberately missed events."""
import csv
import math
import unittest
from dataclasses import replace

import numpy as np
from revc import contact_stop as m
from revc.held import Mismatch


def records():
    def num(v):
        try:return float(v)
        except ValueError:return v
    with (m.EVIDENCE/'contact-stop-results.csv').open() as f:
        return [{k:num(v) for k,v in r.items()} for r in csv.DictReader(f)]


class Contact(unittest.TestCase):
    def test_coverage(self):
        cases=list(m.cases())
        self.assertEqual((len(cases),len({i.label for i in cases})),(50,50))
        self.assertEqual(sum(4*t.frames for t in cases),682480)
        for t in cases:self.assertEqual(len(t.line().split()),198)
        for bad in (dict(height_mm=-1),dict(delay=20),dict(strategy=3),
                    dict(multiplier=-.01),dict(scale=1.01),dict(trigger=0)):
            with self.assertRaises(Mismatch):replace(cases[0],**bad).line()

    def test_horizontal(self):
        t=m.Probe('test')
        a,b,d,_,_,u,v=m.arm.geometry(t.body())
        expected=(a*d-b*b)/(d*(u+v)**2-2*b*(u+v)*v+a*v*v)
        self.assertAlmostEqual(m.apparent(t,0.,0.),expected)
        self.assertAlmostEqual(m.apparent(t,.5,0.),expected/math.cos(.5)**2)

    def test_perfectly_quiet(self):
        trial=m.Probe('test')
        n=trial.frames
        zero=np.zeros(n)
        x=dict(force=zero,seen=zero,latch=zero-1.)
        data=dict(H_q=zero,arm_q=zero)
        for key,angle in zip(('h','e'),m.arm.STROKE,strict=True):
            x[key]=np.repeat(np.r_[0.,m.arm.reference(n,angle,trial.travel)[0][9::10]],10)[:n]
        self.assertEqual(m.validate(trial,data,x,zero,zero),-1)
        for key in x:
            bad=x[key].copy()
            bad[800]+=.001
            with self.assertRaises(Mismatch):
                m.validate(trial,data,{**x,key:bad},zero,zero)

    def test_missed_and_spurious_events(self):
        rows=records()
        m.check(rows)
        for label,column in [('slow_broken','net_J'),('full_retreat','first_contact'),
                             ('slow_biased','latch'),('full_fine','force_N')]:
            damaged=[dict(r,**{column:-2.}) if r['case']==label else r for r in rows]
            with self.assertRaises(Mismatch):m.check(damaged)

    def test_following(self):
        d={r['case']:r for r in records()}
        self.assertLess(d['slow_retreat']['force_N'],d['full_retreat']['force_N'])
        self.assertLess(d['full_retreat']['last5_N'],d['full_follow']['last5_N'])
        for key,r in d.items():
            if r['latch']>0:
                self.assertEqual(r['latch']%10,0)
                self.assertGreaterEqual(r['wait_ms'],r['delay_ms'])
            if r['first_contact']>=0:
                self.assertGreaterEqual(r['peak'],r['first_contact'])
                self.assertAlmostEqual(r['elastic_N'],r['speed_m_s']*math.sqrt(
                     r['mass_kg']*r['wall_N_per_m']),places=4)
