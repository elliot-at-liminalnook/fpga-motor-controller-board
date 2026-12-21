import csv
import gzip
import json
import unittest
from collections import Counter

from reve.lab import aperture
from reve.lab import feedback as f
from reve.lab.records import EVIDENCE,digest


def raw(name):
    with gzip.open(EVIDENCE/(name+'-trials.csv.gz'),'rt') as src:
        return list(csv.DictReader(src))


class CurrentEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=raw('aperture')

    def test_no_empty_inclusions(self):
        stamp=json.loads((EVIDENCE/'aperture.json').read_text())
        for box in ['inputs','outputs']:
            for k,v in stamp[box].items():
                self.assertEqual(digest(k),v,k)
        self.assertEqual(len(self.rows),10800)
        self.assertEqual(len(raw('spin')),1296)
        self.assertFalse(any(int(r['fault']) or int(r['cycles'])!=2000 for r in self.rows))
        self.assertLess(max(float(r['residual_J']) for r in self.rows),1e-12)

    def test_schedule(self):
        cases=list(aperture.scenarios())
        for (meta,t),r in zip(cases,self.rows,strict=True):
            for key,x in meta.items():
                self.assertEqual(x,r[key] if isinstance(x,str) else float(r[key]))
            index=t.m-(t.method!='end')
            self.assertAlmostEqual(50-index*(50/t.n)-t.plan,float(r['spare_us']),5)
            self.assertLessEqual(float(r['age_us']),50)
            self.assertGreater(float(r['spare_us']),16.)
            self.assertTrue(2100%t.n==0 and t.n<=128)
        with self.assertRaises(ValueError):
            f.fixture(f.Trial(),'end',1)

    def test_hold_and_step_can_give_a_false_positive(self):
        worst=Counter(r['condition'] for r in self.rows if
                      r['method']=='moment' and int(r['wrong_sign']))
        self.assertEqual(worst,Counter({'hold':15,'held lag':15}))
        matched=[r for r in self.rows if r['motor']=='M83' and
                 float(r['speed'])==96 and r['condition']=='lag' and
                 float(r['carrier_kHz'])==60]
        by={(r['method'],float(r['request_A'])):float(r['mean_A']) for r in matched}
        self.assertLess(by['end',.05],-.03)
        self.assertAlmostEqual(by['end',.05]-by['end',0],.05,delta=.001)
        self.assertAlmostEqual(by['moment',.05],.05,delta=.001)
        self.assertTrue(any(r['method']=='moment' and r['miss']=='0' and
                       float(r['worst_ms_A'])>.95 for r in self.rows))
