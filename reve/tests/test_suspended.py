"""Recompute the damping choice and require the original grip detector to agree."""
import unittest
from .test_balance import json,EVIDENCE,manifest,rows
from ..lab.driven import choose


class Support(unittest.TestCase):
    def test_tuning(self):
        for name in ('driven','suspended'):
            m=json.loads((EVIDENCE/(name+'.json')).read_text())
            for k in ('inputs','outputs'):self.assertEqual(manifest(m[k]),m[k])
        a=rows('driven-grid')
        self.assertEqual(len(a),1300)
        self.assertEqual(sum(bool(int(t['unstable'])) for t in a),823)
        for row in rows('driven-chosen'):
            def numbers(q):return {k:float(q[k]) for k in ('minimum','volts_N','retain')}
            sample=[numbers(q) for q in a if q['cap']==row['cap'] and q['core']==row['core']]
            self.assertEqual(len(sample),325)
            self.assertEqual(choose(sample),numbers(row))
        self.assertLess(max(float(q['peak_residual']) for q in rows('driven-audit')),1.e-8)

    def test_motion(self):
        data=rows('suspended-outcomes')
        self.assertEqual(len(data),480)
        lookup={}
        for a in data:
            possible=bool(int(a['matched']))
            self.assertEqual(possible,all(int(a[k])<0 for k in ('breakpoint','other')))
            if not possible:self.assertEqual(int(a['rescue']),-1)
            good=possible and int(a['rescue'])==1 and not int(a['guard']) and not int(a['over'])
            self.assertEqual(good,bool(int(a['passed'])))
            self.assertLess(float(a['imbalance']),1.e-9)
            if a['mode'] in ('NCC_cut','NCC_write','NCC_missing','NCC_stale'):
                self.assertEqual(int(a['guard']),1)
            if a['mode']=='fixed':self.assertEqual(float(a['record_mN']),0.)
            if a['mode']=='NCC_narrow':
                self.assertLess(float(a['sag_mm']),.150)
                self.assertEqual(float(a['peak_V']),0.)
            if good:self.assertGreaterEqual(float(a['clearance']),18.)
            lookup.setdefault(a['mode'],{})[a['stage'],a['pair']]=int(good)
        self.assertEqual(len(lookup),24)
        for t in rows('suspended-groups'):
            self.assertEqual(sum(lookup[t['mode']].values()),int(t['passed']))
        self.assertEqual(sum(lookup['fixed'].values()),4)
        self.assertEqual(sum(lookup['NCC_narrow'].values()),15)
        self.assertEqual(sum(lookup['NCC_narrow_active'].values()),10)
        self.assertTrue(all(lookup['NCC_narrow'][k]>=a for k,a in lookup['fixed'].items()))
