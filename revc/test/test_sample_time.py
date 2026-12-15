"""Reconcile relative switch timing, extra shunts and paired observations."""
import csv
import unittest
from dataclasses import replace
from collections import Counter
from revc import sample_time as m
from revc.held import Mismatch


class Timing(unittest.TestCase):
    def test_cases(self):
        r=m.testset()
        self.assertEqual((len(r),len({t.label for t in r})),(447,447))
        self.assertEqual(sum(2*t.case.frames for t in r),1364400)
        self.assertEqual(len({x.seed for x in r if x.block=='candidate'}),120)
        self.assertTrue(all(t.seed!=645851 for t in r if t.block!='training'))

    def test_charge_splitting(self):
        t=m.experiment('light','P','slow6')
        detailed=t.line().split()
        simple=replace(t,path='capture').line().split()
        self.assertEqual(float(detailed[16]),.003)
        self.assertEqual(float(simple[16]),.005)
        def series(v):return float(v[15])+float(v[16])
        self.assertAlmostEqual(series(detailed),series(simple))
        self.assertEqual(len(simple),49)
        self.assertEqual(len(detailed),70)

    def test_phase(self):
        t=m.experiment('trim','H','middle6',fraction=2,speed=24.,L=8.8)
        nominal=replace(t,fraction=0).line().split()
        changed=t.line().split()
        self.assertEqual([i for i,(x,y) in enumerate(zip(nominal,changed,strict=True)) if x!=y],[20])
        self.assertAlmostEqual(float(changed[20]),14.+2./.168)
        self.assertEqual(changed[6],'2068')
        self.assertEqual(changed[10],'8.8')
        for q in (dict(delta_ns=11.),dict(fraction=3),dict(hold=4),dict(path='guess')):
            with self.assertRaises(Mismatch):replace(t,**q).line()

    def records(self):
        def cast(v):
            try:return float(v)
            except ValueError:return v
        with (m.EVIDENCE/'sample-time-trials.csv').open() as f:
            return [{k:cast(v) for k,v in r.items()} for r in csv.DictReader(f)]

    def test_match(self):
        rows=self.records()
        self.assertEqual(len(m.matched(rows)),144)
        self.assertEqual(len(list(m.summary(rows))),12)
        r=next(y for y in rows if y['group']=='candidate')
        r['seed']+=1
        with self.assertRaises(Mismatch):m.matched(rows)
        rows.remove(r)
        with self.assertRaises(Mismatch):list(m.summary(rows))

    def test_independent_score(self):
        d=Counter()
        for r in self.records():
            d[r['job']]+=1
            err=(r['mean_A']-r['target_A'])*1000.
            self.assertAlmostEqual(err,r['mean_error_mA'],delta=.001)
            self.assertEqual(r['adc_samples'],r['samples']*r['frames']*3)
            self.assertEqual(r['adc_last']+r['shift'],8400-4200/r['samples'])
            if r['analog']>=0. or r['first_stop']>=0.:self.assertEqual(r['assessment'],'stopped')
            elif r['job']=='arm':self.assertEqual(r['assessment'],'unscored')
            else:
                bound=(2. if r['job']=='P' else 20.)+.005*abs(r['target_A'])*1000.
                self.assertEqual(r['assessment'],'inside' if abs(err)<=bound else 'outside')
        self.assertEqual(set(d),set(m.ROUTES))
