from collections import Counter
import csv
import json
import gzip
import unittest

from reve.lab.records import EVIDENCE,digest


def get(name):
    p=EVIDENCE/('decay-'+name)
    f=gzip.open(str(p)+'.csv.gz','rt') if 'trials' in name else open(str(p)+'.csv')
    with f:return list(csv.DictReader(f))


class Trials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.norm=get('check-trials')
        cls.fault=get('fault-trials')

    def test_archived(self):
        stamp=json.loads((EVIDENCE/'decay-check.json').read_text())
        for group in ['inputs','outputs']:
            for p,d in stamp[group].items():self.assertEqual(digest(p),d)
        for row in get('refine'):
            self.assertEqual(row['accept_1'],row['accept_4'])
            self.assertEqual(row['correct_1'],row['correct_4'])
            self.assertLess(float(row['peak_delta_A']),1.e-5)

    def test_outcomes(self):
        self.assertEqual(len(self.norm),7128)
        self.assertEqual(len(self.fault),4560)
        for data,label,key in [(self.norm,'check','supply'),(self.fault,'fault','condition')]:
            for item in get(label):
                b=[r for r in data if r[key]==item[key] and r['method']==item['method']]
                self.assertEqual(len(b),int(item['attempts']))
                self.assertEqual(sum(int(x['false_accept']) for x in b),int(item['bad']))
                total=0
                for r in b:
                    if r['estimated']=='0':
                        self.assertEqual(r['accepted'],'0')
                        continue
                    ok=float(r['error_R'])<=.05 and float(r['error_L'])<=.05
                    self.assertEqual(ok,r['credible']=='1')
                    total+=ok and r['accepted']=='1'
                self.assertEqual(total,int(item['admitted_good']))

    def test_failures(self):
        issued=[r for r in self.fault if r['method']=='timed' and r['accepted']=='1']
        self.assertFalse(any(r['condition'] in ('drop','phase_map','differential','short',
                                  'moved','stale','unplugged','saturating') for r in issued))
        self.assertEqual(Counter(r['condition'] for r in issued if r['false_accept']=='1'),
                         Counter({'gain':37,'bus_error':37}))
        self.assertEqual(sum(float(r['extrapolation_lower'])>.24 for r in issued
                             if r['condition']=='loaded'),37)
        low=[r for r in self.norm if r['supply']=='low' and r['method']=='gap']
        self.assertEqual(len(low),594)
        self.assertEqual(sum(int(r['accepted']) for r in low),576)
        self.assertFalse(any(int(r[k]) for r in low for k in
                   ('peak_over','shaft_excess','winding_excess','torque_excess','false_accept')))
