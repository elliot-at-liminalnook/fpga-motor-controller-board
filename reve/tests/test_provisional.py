import csv
import gzip
import json
import unittest

from .test_approach import rows,EVIDENCE,manifest
from ..lab import provisional as p


class TwoWitnesses(unittest.TestCase):
    def test_no_permission_by_implication(self):
        data=json.loads((EVIDENCE/'provisional.json').read_text())
        for k in ('inputs','outputs'):self.assertEqual(data[k],manifest(data[k]))
        table=rows('provisional')
        self.assertEqual(len(table),204)
        good={}
        for key,r in zip(p.cases(),table,strict=True):
            action,mode=key[-1].rsplit('_',1)
            self.assertEqual((mode,action),(r['mode'],r['variation']))
            self.assertEqual(r['unearned'],'0')
            self.assertEqual(r['tol'],'2548')
            trip=int(r['trip'])
            self.assertEqual(int(r['checked_commands']),2*(trip if trip>=0 else int(r['frames'])))
            if trip>=0:self.assertEqual(int(r['cut']),trip+2)
            if '_bogus_' in action:
                self.assertEqual((trip,r['witness'],r['pending']),(1310,'-1','10'))
            if '_missing_' in action or '_late_' in action:
                self.assertGreater(trip,0)
            if '_base_' in action and key[5]>=7840:
                self.assertEqual(r['complete'],'1')
                good.setdefault((mode,float(r['retreat_mm'])),[]).append(float(r['final_N']))
        self.assertEqual([len(x) for x in good.values()],[32]*3)
        self.assertEqual(max(good['taper',2.]),0.)
        self.assertEqual(sum(x>0 for x in good['taper',.5]),8)

    def test_less_peak_current_can_still_do_more_positive_work(self):
        selected=[x for x in rows('provisional') if x['case']=='pairedresponse0' and
                x['profile']=='sweep' and x['variation']=='2_bogus_1.1']
        x,y=sorted(selected,key=lambda r:r['mode'])
        self.assertGreater(float(x['event_H_A']),20.)
        self.assertLess(float(y['event_H_A']),12.)
        self.assertGreater(float(y['positive_window_mJ']),4.*float(x['positive_window_mJ']))
        with gzip.open(EVIDENCE/'provisional-signals.csv.gz','rt') as f:
            earlier={(a['mode'],int(float(a['j']))):a for a in csv.DictReader(f)
                    if a['case']=='pairedresponse0' and a['profile']=='sweep' and
                       a['variation']=='2_bogus_1.1'}
        for motor in ('H_A','E_A'):
            prior=float(earlier['full',1299][motor])
            self.assertEqual(float(earlier['taper',1299][motor]),prior)
            self.assertLess(float(earlier['full',1300][motor]),0.)
            for j in range(10):
                taper=float(earlier['taper',1300+j][motor])
                self.assertAlmostEqual(taper,prior*(9-j)/10.,delta=1.e-6)
            self.assertEqual(float(earlier['taper',1312]['on']),0.)
