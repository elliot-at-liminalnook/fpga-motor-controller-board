from collections import Counter
import csv
import json
import unittest

import numpy as np

from reve.controller import identify,trim
from reve.lab import trim_check as study
from reve.lab.records import EVIDENCE,digest


class Drift(unittest.TestCase):
    def setUp(self):
        theta=np.arange(2000)*np.pi/500
        self.i=10.*np.cos(theta[:,None]-np.arange(3)*2.*np.pi/3)

    def test_inverse_error_and_unobservable_scale(self):
        gain=np.array([1.001,1.0005,.999])
        target=(1/gain)/np.mean(1/gain)
        for shared in (1.,1.02):
            y=self.i*gain*shared
            z=trim.analyze(y,100)
            np.testing.assert_allclose(1.+z.correction,target,atol=2.e-13,rtol=0.)
            self.assertLess(z.rms_A,1.e-12)
            self.assertGreater(abs((y*(1.+z.correction)-self.i).max()),.001)

    def test_correlated_pickup_creates_fake_gain(self):
        y=self.i+.001*self.i[:,0,None]
        np.testing.assert_allclose(self.i,y-y.mean(axis=1,keepdims=True),atol=1e-13)
        proposal=trim.analyze(y,100)
        np.testing.assert_allclose(proposal.correction,[-.002,.001,.001],atol=1e-12)
        self.assertLess(proposal.rms_A,1e-12)

    def test_coverage_and_drift_guards(self):
        changing=self.i.copy()
        changing[1000:,2]*=1.002
        for x in [self.i[:1200],self.i*.05,self.i+1,np.tile(self.i[0],(2000,1)),
                  self.i*np.nan,np.zeros((2000,4)),changing,self.i*[1.,1.03,1.]]:
            with self.assertRaises(identify.Refusal):
                trim.analyze(x,100.)

    def test_comparison_coverage(self):
        stamp=json.loads((EVIDENCE/'trim.json').read_text())
        for group in ('inputs','outputs'):
            for path,d in stamp[group].items():self.assertEqual(digest(path),d)
        with open(EVIDENCE/'trim-fit.csv') as f:rows=list(csv.DictReader(f))
        n=len(study.DEVICES)*len(study.TEMP)*2
        expected={k:n for k in ('large','working','polluted')}
        self.assertEqual(Counter(r['method'] for r in rows),expected)
        self.assertEqual(len(stamp['results']['summary']),len(study.MODES))
        for r in stamp['results']['summary']:
            self.assertEqual(r['trials'],n*2*len(study.POSES)*9)
            if r['method'] in expected:
                refused=sum(int(p['accepted'])==0 for p in rows if p['method']==r['method'])
                self.assertGreaterEqual(r['stopped'],refused*2*len(study.POSES)*9)
