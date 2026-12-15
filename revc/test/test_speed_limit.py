"""Independent speed, saturation and return-energy checks."""
import csv
import itertools
import math
import unittest
from dataclasses import replace

import numpy as np
from revc import speed_limit as m
from revc.held import Mismatch


class SpeedRange(unittest.TestCase):
    def test_zero_limit(self):
        for gear,sign,bus in itertools.product((8,10,12),(-1.,1.),(24.795,26.1,37.8)):
            t=m.make('speed',speed=sign*24.,volts=bus,gear=gear)
            self.assertAlmostEqual(m.critical(t),.84*bus*math.sqrt(3.)/(2.*.08*gear))
            self.assertAlmostEqual(m.voltage(t,sign*24.),2.*.08*gear*24./math.sqrt(3.))

    def test_loaded(self):
        # Solve the positive root directly with the 12 to 1 motor inputs.
        v=m.make('loaded',request=60.)
        a=(7*12*8.8e-6*60.)**2+.64**2
        r=.039+.0062510713+.0005+.00123
        b=2.*r*60.*.64
        c=(r*60.)**2-(26.1*.84)**2/3.
        expected=(math.sqrt(b*b-4.*a*c)-b)/(2.*a)
        self.assertAlmostEqual(m.critical(v),expected)
        self.assertLess(m.critical(v),m.critical(m.make('idle')))

    def test_bursts(self):
        for mode in m.POLICIES:
            self.assertEqual(m.predicted(mode,np.zeros(35,dtype=bool)),-1)
        a=np.array([1,1,0,1,1,0,1,0,0],dtype=bool)
        self.assertEqual([m.predicted(s,a) for s in m.POLICIES],[-1,0,-1,6])
        a[2]=True
        self.assertEqual([m.predicted(s,a) for s in m.POLICIES],[-1,0,3,3])

    def test_bad_inputs(self):
        cases=list(m.cases())
        self.assertEqual((len(cases),len({r.case.label for r in cases})),(161,161))
        self.assertEqual(sum(2*r.case.frames for r in cases),701732)
        for change in (dict(accel=0.),dict(policy='late'),dict(target=44.),dict(delay=-1),dict(change=-1)):
            with self.assertRaises(Mismatch):replace(cases[0],**change).line()

    def records(self):
        def number(s):
            try:return float(s)
            except ValueError:return s
        with (m.EVIDENCE/'speed-limit-results.csv').open() as f:
            return [{k:number(v) for k,v in r.items()} for r in csv.DictReader(f)]

    def test_hold_failures(self):
        rows=self.records()
        m.check(rows)
        for label,column in [('fixed_24_control','last_q_A'),('fine30','flags'),('fixed_30_four','last_source_W')]:
            damaged=[dict(r,**{column:0}) if r['tag']==label else r for r in rows]
            with self.assertRaises(Mismatch):m.check(damaged)

    def test_energy_and_direction(self):
        for r in self.records():
            self.assertLess(r['balance_J'],2.e-6)
            self.assertAlmostEqual(r['available_span_V'],.84*r['supply_end'],places=5)
            self.assertEqual(r['first_clip']<0,r['clips']==0)
            if r['flags']==8192:
                self.assertGreaterEqual(r['first_stop'],r['first_clip'])
                self.assertGreaterEqual(r['clips'],1 if r['policy']=='first' else 4)
            if r['tag'].startswith('fixed_') and r['first_stop']>=0:
                self.assertLess(r['last_source_W'],.01)
