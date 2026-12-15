"""Do not conflate independent input evidence with a second copy of a mistake."""
import csv
import unittest
from dataclasses import replace

from revc import arm_witness as u
from revc.held import Mismatch


class Witness(unittest.TestCase):
    def test_stimulation(self):
        cases=list(u.trials())
        self.assertEqual(len(cases),92)
        self.assertEqual(len({t.label for t in cases}),92)
        self.assertEqual(sum(t.frames*4 for t in cases),1023360)
        self.assertEqual({t.fault for t in cases if t.shoulder=='backward'},{400,480,630,960,1320,1930})
        self.assertGreater(len({t.stiffness for t in cases if t.play==.15}),2)

    def test_timing_layout(self):
        a=u.Trial('signals',event_motor='arm',disturbance='missing',play=.15,shared=True)
        t=a.line().split()
        p=replace(a,improved=False).line().split()
        self.assertEqual([i for i,(first,second) in enumerate(zip(t,p,strict=True))
                          if first!=second and float(first)!=float(second)],
                         [46,108,109])
        self.assertEqual(float(t[123]),35.)
        self.assertAlmostEqual(float(t[46])-float(p[46]),2./.168)
        self.assertEqual(t[108:110],['6','2064'])
        self.assertEqual(t[96:103],['1','2548','1','0.0','0.0','0.0','ok'])
        self.assertEqual(t[-4],'missing')

    def test_reject(self):
        start=u.Trial('bad')
        for change in (dict(stiffness=-5.),dict(stiffness=1.),dict(play=1.1),
                       dict(tolerance=0),dict(tolerance=32768),dict(disturbance='none'),
                       dict(path='direct'),dict(feed=1)):
            with self.assertRaises(Mismatch):replace(start,**change).line()

    def test_native_check(self):
        self.assertTrue(u.analytic()['result'].startswith('2621440 '))

    def records(self):
        def number(s):
            try:return float(s)
            except ValueError:return s
        with (u.EVIDENCE/'arm-witness-results.csv').open() as f:
            return [{k:number(x) for k,x in r.items()} for r in csv.DictReader(f)]

    def test_watcher_must_act(self):
        rows=self.records()
        u.check(rows)
        for name,key,fake in (('H_writer','H_flags',0),('arm_lag','arm_stop',965),
                              ('arm_quarter','arm_flags',0),('H_missing','H_stop',960),
                              ('old','tip_peak_mm',1.5),('future','H_stop',700)):
            broken=[{**r,key:fake} if r['case']==name else r for r in rows]
            with self.assertRaises(Mismatch):u.check(broken)

    def test_shared_faults_are_not_covered(self):
        d={r['case']:r for r in self.records()}
        for job in ('H','arm'):
            for reason in ('writer_shared','lag_shared','common','branch','double_flip'):
                r=d[job+'_'+reason]
                self.assertEqual(r[job+'_stop'],-1,r['case'])
            self.assertEqual(d[job+'_missing'][job+'_flags'],1024)
        self.assertTrue(int(d['reverse1_400']['H_flags'])&512)

    def test_monitor_shifts_neither_series_nor_units(self):
        for row in self.records():
            for job in ('H','arm'):
                self.assertEqual(row[job+'_samples'],row['frames']*(18 if row['timing'] or job=='H' else 21))
                if row[job+'_flags'] and int(row[job+'_flags'])&512:
                    self.assertGreater(row[job+'_max_residual'],row['threshold'])
                    self.assertEqual(row[job+'_first_residual'],row[job+'_stop'])
