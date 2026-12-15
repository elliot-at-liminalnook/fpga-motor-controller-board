"""Preserve both the physical conditions and interrupted operating cases."""
from dataclasses import replace
from unittest.mock import patch
import math
import unittest

import numpy as np

from revc import operating_audit as a
from revc.held import Mismatch
from revc.test.test_flex_arm import read


class Operating(unittest.TestCase):
    def test_required_observations(self):
        item=next(a.trials())
        with patch.object(a.f,'score',return_value=self.blank()),patch.object(a,'residual',
                return_value=(0.,0.,0.,0.,0.)):
            result=a.score(item,None)
        for key in ('H_stop','arm_stop','H_flags','arm_flags','H_peak_A','arm_peak_A',
                    'tip_peak_mm','net_J','force_N'):
            self.assertIn(key,result)

    @staticmethod
    def blank():
        fields=('tip_peak_mm tip_end_mm net_J in_J back_J H_peak_A arm_peak_A H_stop arm_stop '
                'H_flags arm_flags H_trip arm_trip H_max_residual arm_max_residual H_spare arm_spare '
                'H_clips arm_clips balance_J balance_check_J force_N')
        return {k:0. for k in fields.split()}

    def test_matrix(self):
        cases=list(a.trials())
        self.assertEqual((len(cases),len(set(x.label for x in cases))),(66,66))
        self.assertEqual(sum(4*x.frames for x in cases),1278240)
        for job in a.LAYOUTS:
            for v in a.SUPPLIES:
                for inductance in a.COILS:
                    subset=[t for t in cases if (t.layout,t.supply,t.L)==(job,v,inductance)]
                    expected={(1940,'high',1),(1360,'high',1),(1360,'first',1)}
                    if job=='region':expected|={(1940,'high',2),(1360,'high',2)}
                    self.assertEqual({(t.travel,t.gate,t.steps) for t in subset},expected)
        linked=next(x for x in cases if x.layout=='local' and x.L==8.8 and x.supply==37.8)
        self.assertEqual(linked.motor('H').inductance,8.8)
        self.assertEqual(linked.motor('arm').supply,37.8)
        self.assertEqual(linked.motor('arm').gear,8)
        self.assertEqual(linked.motor('H').gear,12)

    def test_reference_and_bad_samples(self):
        # An elbow bent by 90 degrees gives a tip at (240,160) mm.
        # The straight target is (400,0). Input is 2+1 A for six frames.
        item=replace(next(a.trials()),rest=6)
        z=np.zeros(6)
        u=np.ones(6)
        c=np.arange(6)<3
        t=dict(H_q=z,H_target=z,arm_target=z,arm_q=math.pi/2*u,H_dc=2*u,arm_dc=u,
             V=item.supply*u,H_stop=(~c)*8,H_active=c,arm_stop=z,arm_active=u)
        peak,end,energy,draw,give=a.residual(item,t)
        self.assertAlmostEqual(peak,160.*math.sqrt(2.))
        self.assertAlmostEqual(end,peak)
        self.assertAlmostEqual(energy,3.*item.supply*.0003)
        self.assertEqual((draw,give),(3.,3.))
        for fields in (dict(V=u),dict(H_active=u),dict(H_stop=[0,0,0,1,0,0])):
            bad={**t,**{k:np.array(v) for k,v in fields.items()}}
            with self.assertRaises(Mismatch):a.residual(item,bad)

    def test_baseline(self):
        rows=read('operating-audit-results')
        groups=a.compare(rows)
        self.assertEqual(len(groups),12)
        baseline=next(k for k in rows if k['case']=='region_26100_160_normal')
        for updates in (dict(supply_V=37.8),dict(H_peak_A=0.),dict(net_J=0.),
                        dict(completed=0),dict(steps=3),dict(balance_J=.1)):
            changed=[{**r,**updates} if r is baseline else r for r in rows]
            with self.assertRaises(Mismatch):a.compare(changed)
        with self.assertRaises(Mismatch):a.compare(rows[1:])

    def test_placement_claims(self):
        rows=read('operating-audit-results')
        self.assertEqual(sum(int(q['completed']) for q in rows),54)
        self.assertTrue(all(t['H_trip']==t['arm_trip']==-1 for t in rows))
        self.assertTrue(all((q['H_stop']==531)==(q['layout']=='local' and q['move']=='fast') for q in rows))
        for q in rows:
            if q['move']=='fast' and q['layout']!='local' and q['steps']==1:
                self.assertEqual(q['shoulder_space'],0.)
                self.assertGreater(q['phase_allowance_A'],1.5)
        for z in a.compare(rows):
            self.assertEqual(z['step_check'],'within')
            if z['move']=='normal':
                self.assertTrue(44.5<z['saving_pct']<45.2)
                self.assertEqual(z['ranking'],'nearby first')
            else:
                self.assertEqual(z['saving_pct'],'')
                self.assertEqual(z['ranking'],'interrupted')
        # A numerical comparison may fail without invalidating the original rows.
        fine=next(k for k in rows if k['case']=='region_26100_160_fast_fine')
        changed=[{**r,'net_J':r['net_J']+.25} if r is fine else r for r in rows]
        self.assertEqual(sum(x['step_check']=='unresolved' for x in a.compare(changed)),1)
