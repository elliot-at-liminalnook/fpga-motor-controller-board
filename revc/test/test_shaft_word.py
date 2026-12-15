"""Keep the raw angle, independent reference and common-cause counterexamples."""
import csv
import unittest
from dataclasses import replace

from revc import shaft_word as m
from revc.held import Mismatch


class Shaft(unittest.TestCase):
    def test_cases(self):
        suite=list(m.trials())
        self.assertEqual((len(suite),len({t.label for t in suite})),(98,98))
        self.assertEqual(sum(4*t.frames for t in suite),823120)
        self.assertEqual({t.keep for t in suite},{0,1,2})

    def test_layout(self):
        t=m.Case('probe',event_motor='arm',sensor='shaft')
        a=t.line().split()
        self.assertEqual(len(a),189)
        self.assertEqual(a[103:106],['2','clean','1'])
        self.assertEqual(a[-6:-3],['2','shaft','1'])
        for kwargs in (dict(sensor='unknown'),dict(keep=3),dict(inspect=False)):
            with self.assertRaises(Mismatch):replace(t,**kwargs).line()

    def test_bounds(self):
        self.assertTrue(m.test_guard()['result'].startswith('655360 '))

    def records(self):
        def number(v):
            try:
                x=float(v)
                return int(x) if x.is_integer() else x
            except ValueError:return v
        with (m.EVIDENCE/'shaft-word.csv').open() as f:
            return [{k:number(v) for k,v in r.items()} for r in csv.DictReader(f)]

    def test_critical_detections(self):
        data=self.records()
        m.check(data)
        for job in m.w.arm.AXES:
            for kind in ('branch','shaft','count','decode','pitch_start'):
                q=[{**r,job+'_flags':0} if r['case']==job+'2_'+kind else r for r in data]
                with self.assertRaises(Mismatch):m.check(q)

    def test_blind_spots(self):
        rows={r['case']:r for r in self.records()}
        for axis in m.w.arm.AXES:
            for fault in ('shared','turn','at_start'):
                self.assertEqual(rows[axis+'2_'+fault][axis+'_stop'],-1)
