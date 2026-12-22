"""Preserve hidden calibration versus delivered mechanical change."""
import unittest
import numpy as np
from .test_balance import rows,EVIDENCE,manifest,json,Counter


class LiveScale(unittest.TestCase):
    def test_error_budget(self):
        metadata=json.loads((EVIDENCE/'load_standard.json').read_text())
        for k in ('inputs','outputs'):self.assertEqual(manifest(metadata[k]),metadata[k])
        station=rows('load_standard-station')
        self.assertEqual(len(station),156)
        def key(t):return (int(t['index']),int(t['spec']))
        devices={key(t):t for t in station if t['winner'] and not int(t['joint_stopped'])}
        self.assertEqual(len(devices),140)
        self.assertEqual(sum(int(t['admitted']) for t in station),17)
        cases={}
        for t in rows('load_standard-changes'):
            k=key(t)
            s=devices[k]
            self.assertEqual(s['winner'],t['selected'])
            self.assertEqual(s['admitted'],t['admitted'])
            self.assertNotIn(t['name'],cases.get(k,{}))
            self.assertAlmostEqual(float(t['total_pct']),
                np.hypot(float(t['increment_pct']),float(t['mean_pct'])),places=6)
            self.assertEqual(int(t['extra_ms']),200*int(t['name'].endswith('_long')))
            self.assertEqual(bool(int(t['pass_absolute'])),bool(int(t['accepted']) and
                       float(t['total_pct'])<=50 and float(t['peak_load_Nm'])<=
                       1.2*(float(t['bias'])+float(t['tone_Nm']))))
            if t['name']=='perfect':
                self.assertEqual(t['zero'],t['sensor_error'])
                self.assertEqual(t['slope'],t['base_gain'])
            cases.setdefault(k,{})[t['name']]=int(t['pass_absolute'])
        self.assertEqual(set(cases),set(devices))
        self.assertTrue(all(len(q)==9 and q['perfect']==q['pair'] for q in cases.values()))
        self.assertEqual(Counter((q['as_received'],q['pair']) for q in cases.values()),
                Counter({(0,0):67,(1,1):65,(0,1):6,(1,0):2}))
        self.assertEqual(sum(q['single'] for q in cases.values()),19)
        for summary in rows('load_standard-results'):
            self.assertEqual(sum(q[summary['name']] for q in cases.values()),int(summary['passing']))
