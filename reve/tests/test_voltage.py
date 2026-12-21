import csv
import gzip
import json
import unittest
from collections import Counter

from reve.lab.records import EVIDENCE,digest
from reve.lab import voltage_check,voltage_stress
from reve.lab.cohort import PLAN


class Challenge(unittest.TestCase):
    def load(self,name):
        stamp=json.loads((EVIDENCE/(name+'.json')).read_text())
        for k in ['inputs','outputs']:
            for path,token in stamp[k].items():self.assertEqual(digest(path),token,path)
        return stamp['results']

    def test_coverage_and_gates(self):
        stamp=self.load('voltage-check')
        seen=set()
        result=Counter()
        limits=PLAN['signed_phase_peak_A']
        with gzip.open(EVIDENCE/'voltage-check-trials.csv.gz','rt') as f:
            for row in csv.DictReader(f):
                key=tuple(row[k] for k in 'index model degC Hz pose level method condition'.split())
                self.assertNotIn(key,seen)
                seen.add(key)
                model=row['model']
                spec=limits['H' if model=='M83' else model]
                if row['condition']=='base':
                    self.assertTrue(model in ('P','H'))
                    self.assertTrue(int(row['pose']) in range(12))
                    self.assertEqual(float(row['request_A']),float(row['level'])*(5 if model=='P' else 60))
                else:
                    self.assertEqual(abs(float(row['request_A'])),spec['change_A'])
                fail_mean=fail_band=True
                if not int(row['stop']):
                    req=float(row['request_A'])
                    err=float(row['bias'])
                    self.assertAlmostEqual(err+req,float(row['mean']),delta=6e-8)
                    fail_mean=abs(err)>spec['absolute_A']+.005*abs(req)
                    fail_band=float(row['band'])>spec['band_noise_A']
                self.assertEqual(int(row['mean_miss']),int(fail_mean))
                self.assertEqual(int(row['band_miss']),int(fail_band))
                group=row['method'] if row['condition']=='base' else row['condition']
                result[group]+=int(fail_mean or fail_band)
        self.assertEqual(len(seen),94392)
        for part in ['summary','adverse']:
            for r in stamp[part]:
                self.assertEqual(result[r.get('condition',r.get('method'))],r['miss_either'])
        self.assertEqual(len(stamp['summary']),len(voltage_check.MODES))

    def test_counterexamples(self):
        stamp=self.load('voltage-stress')
        with open(EVIDENCE/'voltage-stress.csv') as f:
            data={r['condition']:r for r in csv.DictReader(f)}
        self.assertEqual(len(data),len(voltage_stress.CASES))
        self.assertEqual(sum(int(r['attempts']) for r in data.values()),stamp['attempts'])
        for r in data.values():
            self.assertEqual(int(r['pass_devices'])+int(r['escapes'])+int(r['refused']),int(r['attempts']))
        for key in ['phase reversal','reference +8%','divider pair reversed']:
            self.assertEqual(int(data[key]['refused']),len(voltage_stress.DEVICES))
        for key in ['quiet 50 mA','reference +1%','divider 0.5% high path','post opposed 0.1%']:
            self.assertGreater(int(data[key]['escapes']),0)
