import csv
import json
import unittest
from dataclasses import replace
import numpy as np

from ..lab import marked as a
from ..lab.records import EVIDENCE,manifest


class WheelReference(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        lot='development'
        cls.r=a.hr.fixture(lot,8102)
        cls.fit=a.hs.predict(cls.r,lot,8102)
        cls.record=a.record(cls.r,lot,8102,47,8.,1,-.391)

    def recover(self,k):
        x,hall=a.change(*self.record,self.fit,k)
        return a.w.estimate(self.fit,x,hall,self.r.drive.case)

    def test_sign_and_timing(self):
        self.assertEqual(self.recover('clean').crossing(),'')
        self.assertTrue(self.recover('frozen').crossing())
        self.assertEqual(self.recover('frozen').warning(),'')
        for fault in ('permuted','polarity','cycle'):
            self.assertTrue(self.recover(fault).warning())
        for fault in ('reverse','wrong_turn'):
            with self.assertRaises(a.identify.Refusal):self.recover(fault)
        x,hall=self.record
        for t,h in [(replace(x,valid=False),hall),(replace(x,sign=True),hall),
                     (replace(x,code=x.code*0),hall),(x,hall*0),
                     (replace(x,line=np.full_like(x.line,np.nan)),hall),
                     (replace(x,line=x.line*0),hall)]:
            with self.assertRaises(a.identify.Refusal):
                a.w.estimate(self.fit,t,h,self.r.drive.case)

    def test_rotor_does_not_supply_origin(self):
        x,hall=self.record
        test=replace(x,code=(x.code+1307)%3200)
        self.assertEqual(self.recover('clean'),a.w.estimate(self.fit,test,hall,self.r.drive.case))

    def test_truth_is_scored_separately(self):
        for name in ('hall_start','marked'):
            rec=json.loads((EVIDENCE/(name+'.json')).read_text())
            for k in ('inputs','outputs'):self.assertEqual(rec[k],manifest(rec[k]))
        with (EVIDENCE/'hall_start-summary.csv').open() as f:
            table={r['case']:r for r in csv.DictReader(f)}
        self.assertEqual(len(table),13)
        self.assertEqual(int(table['nominal']['reversed']),0)
        self.assertLess(float(table['nominal']['initial_worst']),.76)
        self.assertEqual(int(table['both']['passed_wrong']),262144)
        self.assertEqual(int(table['polarity']['passed_wrong']),0)
        self.assertGreater(int(table['shared_shift']['passed_wrong']),250000)
        with (EVIDENCE/'marked-summary.csv').open() as f:
            data={(float(r['arc_deg']),r['case']):r for r in csv.DictReader(f)}
        self.assertEqual(len(data),len(a.ANGLES)*len(a.CHANGES))
        for k in a.CHANGES:
            q=data[8,k]
            self.assertEqual(int(q['trials']),128)
            if k in ('shared_adaptor','external_flip'):self.assertEqual(q['strict_reverse'],'128')
            elif k=='paired':self.assertEqual(q['strict_reverse'],'0')
            elif k=='replug':self.assertEqual(q['strict_reverse'],'65')
            elif k=='clean':
                self.assertEqual(q['strict'],'128')
                self.assertLess(float(q['strict_fit']),1.)
            else:self.assertEqual(q['strict'],'0')
        self.assertEqual(data[8,'frozen']['admit'],'128')
        self.assertGreater(int(data[1,'swap']['admit']),0)
