"""Require a progress check to use only delivered history, with a positive target."""
from dataclasses import replace
import math
import unittest

import numpy as np

from revc import progress as p
from revc.held import Mismatch
from revc.test.test_flex_arm import read


class Progress(unittest.TestCase):
    def test_inventory(self):
        cases=list(p.cases())
        self.assertEqual((len(cases),len(set(t.label for t in cases))),(96,96))
        self.assertEqual(sum(4*t.frames for t in cases),2387840)
        self.assertTrue(set(p.SELECT)<={t.label for t in cases})
        self.assertIn('2150 counter histories',p.analytic()['reference'])
        for t in cases:
            self.assertEqual(t.line().split()[-2:],[str(int(t.check_motion)),str(t.percent)])
        for bad in (dict(strategy=0),dict(check_motion=3),dict(percent=45)):
            with self.assertRaises(Mismatch):replace(cases[0],**bad).line()

    def test_thresholds(self):
        plan=np.arange(180)*.06
        for v,expect in [(1.,False),(.251,False),(.249,True),(0.,True),(-1.,True)]:
            mask=p.reconstruct(plan*v,plan)
            self.assertFalse(np.any(mask[:17]))
            self.assertTrue(np.all(mask[17:]==expect))
        self.assertTrue(np.all(p.reconstruct(plan*.69,plan,70)[17:]))
        self.assertFalse(np.any(p.reconstruct(plan*.71,plan,70)))
        self.assertFalse(np.any(p.reconstruct(plan*.69,plan,25)))
        for shift in (0.,.037,-.06):
            self.assertFalse(np.any(p.reconstruct(plan*0.,1.+np.arange(180)*shift)))

    def test_independent_decision(self):
        item=p.make('blind','slow',multiplier=0.)
        frames=item.frames
        zero=np.zeros(frames)
        time=np.arange(frames)
        tick=time//10*10
        plan=np.where(tick>0,p.a.planned(item)[tick-1],0.)
        # Joint words stay fixed from the start. Derive the trip from
        # the first full window of a sufficiently large request.
        k=next(j for j in range(80,frames,10) if plan[j]*480.>=1. and
               (plan[j]-plan[j-80])*480.>=.30)
        angle=-item.retreat_mm/480.
        t={'H_q':zero,'arm_q':zero}
        x={'h':np.where(tick<k,plan,angle),'force':zero,'seen':zero,
           'latch':np.where(time<k,-1,k)}
        x['e']=x['h']*.5
        self.assertEqual(p.audit(item,t,x,zero,zero),(k,'motion'))
        # An active motor angle is not available here. A future sample
        # may change without affecting the chosen retreat.
        changed=zero.copy()
        changed[k-1:]=math.radians(.25)
        self.assertEqual(p.audit(item,{**t,'H_q':changed},x,zero,zero),(k,'motion'))
        changed[k-11]=math.radians(.25)
        with self.assertRaises(Mismatch):p.audit(item,{**t,'H_q':changed},x,zero,zero)
        for key in x:
            signal=x[key].astype(float)
            signal[k]+=.0001
            with self.assertRaises(Mismatch):p.audit(item,t,{**x,key:signal},zero,zero)

    def test_matches_prior_trials(self):
        rows=read('progress-results')
        p.check(rows)
        for label,key,value in [('slow_clear','latch',0),('sweep_seen','pulse_Ns',0.),
                                ('slow_old','force_N',0.),('sweep_blind','reason','none')]:
            changed=[{**r,key:value} if r['case']==label else r for r in rows]
            with self.assertRaises(Mismatch):p.check(changed)

    def test_backstop_and_counterexamples(self):
        rows={x['case']:x for x in read('progress-results')}
        self.assertTrue(rows['slow_old']['late_N']>69)
        for key,low,high in [('slow_seen',8,10),('slow_blind_70',21,22),('slow_blind',33,35)]:
            self.assertTrue(low<rows[key]['force_N']<high)
            self.assertEqual(rows[key]['late_N'],0.)
        for suffix,misses,unexpected in [('',{'slow_soft','slow_end'},set()),
                ('_70',{'slow_end'},{'slow_free_model','slow_free_more'})]:
            subset={k:rows[k+suffix] for k in rows if k.startswith('slow_') and
                    not k.endswith('_70') and rows[k]['check_motion'] and not rows[k]['gain']}
            self.assertEqual(sum(v['contact']<0 for v in subset.values()),9)
            self.assertEqual({k for k,v in subset.items() if v['contact']<0<=v['latch']},unexpected)
            self.assertEqual({k for k,v in subset.items() if v['latch']<0<=v['contact']},misses)
        self.assertGreater(rows['sweep_soft_70']['late_N'],18)
        self.assertTrue(rows['sweep_blind_70']['H_stop']>rows['sweep_blind_70']['latch']>0)
