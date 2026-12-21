import csv
import gzip
import json
import unittest

import numpy as np

from reve.lab import closed,meter
from reve.lab.records import EVIDENCE,digest


class Closed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with gzip.open(EVIDENCE/'closed-trials.csv.gz','rt') as src:
            cls.rows=list(csv.DictReader(src))

    def test_inputs_and_independent_frequency_check(self):
        stamp=json.loads((EVIDENCE/'closed.json').read_text())
        for box in ['inputs','outputs']:
            for path,expected in stamp[box].items():
                self.assertEqual(digest(path),expected,path)
        self.assertEqual(len(stamp['results']['independent']),3)
        for r in stamp['results']['independent']:
            self.assertLess(max(r['errors'].values()),1e-10)

    def test_plant_and_calibration_are_separate(self):
        paths=meter.calibrate('H','fast','selection',200,25,True)
        self.assertIs(paths['relative'].actual,paths['zero'].actual)
        self.assertFalse(np.array_equal(paths['relative'].correction,paths['zero'].correction))
        self.assertGreater(paths['zero'].correction.nbytes,12000)
        self.assertEqual(paths['zero'].actual.shape,(3,4097))
        p0=closed.build_setting('H',200,12,.05,'base')
        p1=closed.build_setting('H',200,12,-.05,'base')
        self.assertEqual(p0.angle,p1.angle)
        self.assertEqual(p0.lead_us,p1.lead_us)

    def test_mean_hides_motion_and_hold(self):
        base=[r for r in self.rows if r['calibration']=='recheck' and r['condition']=='base']
        self.assertEqual(len(base),1440)
        self.assertTrue(all(int(r['stop'])==0 and r['mean_miss']=='0' for r in base))
        failures=[r for r in base if int(r['band_miss'])]
        self.assertEqual(len(failures),97)
        self.assertTrue(all(r['motion']=='12' and r['request'] in ['working','return'] for r in failures))
        bad=[r for r in self.rows if r['motor']=='M83' and r['condition']=='hold' and r['wrong']=='1']
        self.assertEqual(len(bad),15)
        self.assertTrue(all(abs(float(r['mean'])-float(r['asked_A']))>.05 for r in bad))
