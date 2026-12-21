import csv
import gzip
import json
import unittest

import numpy as np

from reve.lab import shapes,sar
from reve.lab.records import EVIDENCE,digest


class Motion(unittest.TestCase):
    def test_closed_loop_denominators_and_failures(self):
        m=json.loads((EVIDENCE/'shapes.json').read_text())
        for box in ['inputs','outputs']:
            for path,token in m[box].items():
                self.assertEqual(digest(path),token,path)
        self.assertEqual(m['results']['scenarios'],49248)
        counts={r['method']:r for r in m['results']['summary']}
        self.assertTrue(all(r['attempts']==11880 for r in counts.values()))
        self.assertEqual([counts[k]['missed_any'] for k in shapes.METHODS],[960,1658,40,16])
        with gzip.open(EVIDENCE/'shapes-trials.csv.gz','rt') as file:
            failure=[r for r in csv.DictReader(file) if r['method']=='matched'
                     and int(r['band_miss'])]
        self.assertEqual(len(failure),16)
        self.assertEqual(set(r['index'] for r in failure),{'638'})
        self.assertTrue(all(r['converter']=='successive' for r in failure))
        with open(EVIDENCE/'shapes-stress.csv') as f:
            failed=sum(int(r['missed_any']) for r in csv.DictReader(f) if r['condition']=='skew')
        self.assertEqual(failed,152)

    def test_fresh_stream_and_templates(self):
        for name in shapes.FAMILIES:
            d=shapes.source('H',name,620)
            alt=shapes.source('H',name,620,'selection')
            self.assertFalse(np.array_equal(d.drift,alt.drift))
            s=shapes.study(d,'challenge',620,'H',20,10.)
            a=shapes.study(d,'challenge',620,'H',20,-10.,'hold')
            self.assertEqual(s.lead_us,a.lead_us)
            self.assertEqual(s.angle,a.angle)
            self.assertNotEqual(s.hold_us,a.hold_us)
            self.assertEqual(isinstance(s,sar.Discrete),name=='successive')
            self.assertAlmostEqual(s.motion*56,40*np.pi)
            self.assertEqual(sar.wavefront(d,60.).shape,(3,4097))

    def test_missing_data_is_never_good(self):
        b=shapes.result({'stop':-10},'P',.005)
        self.assertEqual((b['mean_miss'],b['band_miss'],b['wrong']),(1,1,''))
        self.assertIsNone(shapes.path(None,None,None))
