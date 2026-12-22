"""Check the exact electrical bound, frozen track and alternate contact surfaces."""
import unittest
from math import nan
from dataclasses import replace
import numpy as np

from .test_balance import EVIDENCE,manifest,json,rows
from ..lab import brush as b,brush_catch as policy
from ..controller import pulse_dc as p


def matches(test,name):
    m=json.loads((EVIDENCE/(name+'.json')).read_text())
    for key in ('inputs','outputs'):test.assertEqual(manifest(m[key]),m[key])
    return m['results']


class Brushed(unittest.TestCase):
    def test_bound(self):
        meta=matches(self,'brush')
        self.assertEqual(meta['tests'],207360)
        for a in rows('brush-interval'):
            if not a['width']:
                self.assertEqual(float(a['back_V']),2.5)
                continue
            self.assertLessEqual(float(a['envelope_A']),.75)
            self.assertGreater(float(a['early_A']),.75)
            self.assertGreater(float(a['motion_A']),.75)
        design=b.bound(40000,0.,.7)
        self.assertEqual(design.ticks(1024),97)
        for change in [dict(resistance=0.),dict(frequency=nan),dict(peak=-1.),dict(extra_seconds=30.),
                       dict(back_emf=2.5),dict(voltage=0.),dict(inductance=1.e-15)]:
            with self.assertRaises(p.Unsupported):replace(design,**change).ticks(1024)
        for n in [8.,0,True,16.5,2**30]:
            with self.assertRaises(p.Unsupported):design.ticks(n)

    def test_repeating_steps_independent(self):
        self.assertEqual(len(rows('brush-periodic')),144)
        for t in rows('brush-periodic'):
            m=float(t['mean_limit'])
            r=float(t['series'])
            L=(float(t['added_uH'])+float(t['winding_uH'])*(.8 if t['condition']!='nominal' else 1))*1.e-6
            f=1000*float(t['kHz'])
            v=float(t['voltage'])
            d=m*r/v
            high=v/r*(1.-np.exp(-r*d/L/f))/(1.-np.exp(-r/L/f))
            self.assertAlmostEqual(high,.75)
        self.assertEqual(set(b.stock(False,False)),set(b.ITEMS))

    def test_replay_and_applied_peaks(self):
        matches(self,'brush_stack')
        self.assertEqual(len(rows('brush_stack-replay')),105)
        matches(self,'brush_trials')
        data=rows('brush_trials-checks')
        self.assertEqual(len(data),190)
        for t in data:
            actual=max(float(t['control_A']),float(t['cut_A']))
            self.assertEqual(float(t['physical_A']),actual)
            self.assertEqual(bool(int(t['over'])),actual>.75)
            self.assertEqual(int(t['usable']),0)
        a=[t for t in data if t['case']=='stock']
        self.assertEqual(len(a),10)
        self.assertTrue(all(float(t['before_A'])<.75<float(t['after_A']) for t in a))

    def test_late_response(self):
        for stage,n in [('selection',9),('challenge',10),('confirmation',23)]:
            stem='grip_late_'+stage
            m=matches(self,stem)
            self.assertEqual(m['chosen'],'old')
            data=rows(stem+'-trials')
            self.assertEqual(len(data),n*len(policy.TYPES[stage])*len(policy.designs(stage)))
            for a in data:
                self.assertGreater(float(a['physical_A']),.75)
                self.assertFalse(int(a['usable']))
                self.assertEqual(bool(int(a['hazard'])),any(int(a[k]) for k in
                    ('over_force','trip','gated','over','false')))
            if stage=='challenge':
                self.assertEqual(sum(int(a['false']) for a in data if a['model']=='bump'),10)
            if stage=='confirmation':
                for model in policy.TYPES[stage]:
                    self.assertEqual(sum(int(a['correct']) for a in data if a['model']==model),4)
