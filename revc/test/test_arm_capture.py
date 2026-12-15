"""Reject false credit for samples, slow capture and absent deadline enforcement."""
from dataclasses import replace
import csv
import unittest
from revc import arm_capture as u
from revc.held import Mismatch


class Receive(unittest.TestCase):
    def test_coverage(self):
        q=list(u.trials())
        self.assertEqual((len(q),len({t.label for t in q})),(67,67))
        self.assertEqual(sum(t.frames*4 for t in q),842800)
        self.assertTrue(all(t.feed==2 for t in q))
        self.assertEqual({(t.event_motor,t.event) for t in q if t.event!='ok'},
                         {(a,b) for a in u.arm.AXES for b in u.earlier.DAMAGE})

    def test_stream_wires(self):
        a=u.Case('fresh',event='stamp',event_motor='arm',stall=381,monitor=True)
        row=a.line().split()
        self.assertEqual(len(row),169)
        self.assertEqual(row[66:69],['2','1','0'])
        self.assertEqual(row[91],'ok')
        self.assertEqual(row[136:139],['2','1','381'])
        self.assertEqual(row[161],'stamp')
        self.assertNotEqual(row[84],row[154])
        self.assertEqual(row[26:66],a.motor('H').line().split())
        self.assertEqual(row[96:136],a.motor('arm').line().split())
        self.assertEqual(len(replace(a,path='capture').line().split()),127)

    def test_bad_inputs(self):
        for change in (dict(stall=1),dict(stall=4801,monitor=True),dict(hold=3),dict(feed=1),
                       dict(path='direct',event='counter'),dict(event='unknown'),dict(seed=0),
                       dict(counts=241),dict(stamps=149),dict(noise=1.),dict(adc=-1.)):
            with self.assertRaises(Mismatch):u.Case('bad',**change).line()

    def records(self):
        def cast(x):
            try:return float(x)
            except ValueError:return x
        with (u.EVIDENCE/'arm-capture-results.csv').open() as f:
            return [{k:cast(x) for k,x in r.items()} for r in csv.DictReader(f)]

    def test_faults_required(self):
        rows=self.records()
        u.check(rows)
        for name,k,x in (('direct','arm_stop',-1),('direct','arm_raw_span',840000),
                         ('capture','arm_slow',0),('change_base','tip_peak_mm',5.),
                         ('H_stamp','H_first_bad',-1),('arm_direction','arm_stop',-1),
                         ('H_busy4800','H_trip',-1)):
            broken=[{**r,k:x} if r['case']==name else r for r in rows]
            with self.assertRaises(Mismatch):u.check(broken)

    def test_initialization_register(self):
        for r in self.records():
            for job in u.arm.AXES:
                self.assertEqual(r[job+'_total'],r['frames'])
                if r['path']=='full':
                    self.assertEqual(r[job+'_samples'],r['frames']*(18 if job=='H' else 21))
                else:
                    self.assertEqual(r[job+'_samples'],0.)
                if r[job+'_late']>=0:self.assertLess(r[job+'_spare'],0.)

    def test_slow_case_is_not_loss(self):
        d={r['case']:r for r in self.records()}
        self.assertEqual(d['direct']['arm_raw_span'],874961)
        self.assertGreater(d['full']['arm_wait'],0.)
        self.assertGreater(d['full']['arm_slow'],0.)
        self.assertEqual(d['full']['arm_failures'],0.)
        self.assertGreater(d['arm_stamp']['arm_failures'],0.)
        self.assertGreater(d['arm_stamp']['arm_first_bad'],d['arm_stamp']['change_frame'])
