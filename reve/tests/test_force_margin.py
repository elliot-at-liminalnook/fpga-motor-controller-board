import csv
import gzip
import json
import math
import unittest

from ..lab import approval
from .test_approach import EVIDENCE,manifest,rows


class Thresholds(unittest.TestCase):
    def test_paired_baseline(self):
        info=json.loads((EVIDENCE/'approval.json').read_text())
        for k in ('inputs','outputs'):self.assertEqual(info[k],manifest(info[k]))
        group=rows('approval')
        self.assertEqual(len(group),104)
        pairs=list(zip(approval.cases(),group,strict=True))
        primary={}
        for key,x in pairs:
            self.assertEqual((x['case'],x['variation']),(key[-2],key[-1]))
            self.assertEqual(int(x['unearned']),0)
            self.assertEqual(x['tol'],'2548')
            if x['trip']!='-1':
                self.assertEqual(int(x['cut']),int(x['trip'])+2)
                self.assertEqual(x['complete'],'0')
            if x['air']=='1':
                self.assertEqual(float(x['peak_N']),0.)
                self.assertEqual(x['witness'],'-1')
                self.assertEqual(int(x['trip']),1310 if x['variation'] in
                    ('2_bogus_1.1','2_stuck_1.1') else -1)
            if x['variation']=='2_base_1.1':primary[key[:-1]]=x
        self.assertEqual(len(primary),32)
        self.assertEqual(sum(int(x['complete']) for x in primary.values()),30)
        old=[(x,primary[k[:-1]]) for k,x in pairs if x['variation']=='3_base_2']
        self.assertEqual(len(old),16)
        self.assertEqual(sum(int(t['complete']) for t,x in old),4)
        self.assertTrue(all(x['complete']=='1' for t,x in old))

    def test_distance_after_common_error_is_not_the_error_itself(self):
        trace={}
        with gzip.open(EVIDENCE/'approval-signals.csv.gz','rt') as fh:
            for v in csv.DictReader(fh):
                if v['case']=='approach0' and float(v['height_mm'])==58 and v['profile']=='sweep':
                    trace[(v['variation'],int(float(v['j'])))]=v
        def pair(j):
            return trace[('2_bogus_1.1',j)],trace[('2_blur_1.1',j)]
        for j in range(1295,1300):
            x,y=pair(j)
            self.assertEqual(x['H_A'],y['H_A'])
            self.assertEqual(x['z_mm'],y['z_mm'])
        def distance(j):
            x,y=pair(j)
            return math.hypot(*(float(x[k])-float(y[k]) for k in ['x_mm','z_mm']))
        self.assertLess(distance(1311),.00014)
        self.assertGreater(distance(1400),.13)
        data=[pair(j) for j in range(1300,1312)]
        self.assertGreater(max(float(x['peak_A']) for x,y in data),20.8)
        self.assertLess(max(float(y['peak_A']) for x,y in data),12.)
        self.assertEqual(float(pair(1312)[0]['on']),0.)
