"""Independent sampling instants, training isolation and coverage."""
import unittest
from dataclasses import replace
from revc import phase,sensing,quiet
from revc.held import Mismatch


class Trigger(unittest.TestCase):
    def test_clock(self):
        # A complete PWM period contains two extrema. Convert with an
        # independent time formula and account for the trailing SAR time.
        for k,base in ((3,8),(5,9)):
            for offset in (-3,0,base,20):
                run=phase.sample(k,offset)
                times=[round((j+.5)*8400/run.n)-run.shift for j in range(run.n)]
                self.assertEqual(len(times),2*k)
                self.assertEqual({(x-4*offset)%(4200//k) for x in times},{0})
                self.assertEqual(run.slack,8400-times[-1]-52)
                self.assertTrue(-8400<times[0]<0 and 0<times[-1]<8400)
                if offset==base:
                    self.assertEqual((times[0],times[-1]),(-1368,5632) if k==3 else (-1644,5916))
                    self.assertEqual(sum(x<0 for x in times),1 if k==3 else 2)

    def test_selection(self):
        trials=list(phase.training())
        test=list(phase.examine({3:8,5:9}))
        self.assertEqual(len({x.name for x in trials+test}),224+558)
        self.assertFalse({t.run.angle for t in trials}&{t.run.angle for t in test})
        self.assertTrue(all(t.line() for t in trials+test))
        rows=[dict(carrier_kHz=k,ticks=u,poor=m,max_mA=a,work_mA=b)
              for k in (60,100) for u,m,a,b in [(0,1,0,0),(3,0,1,3),(2,0,1,3),
                                                  (5,0,2,0),(1,0,1,4)]]
        self.assertEqual(phase.choose(rows),{3:2,5:2})
        with self.assertRaises(Mismatch):phase.choose(rows[:5])
        with self.assertRaises(Mismatch):list(phase.challenge([]))

    def test_secondary(self):
        for item in sensing.trials():
            self.assertTrue(item.line())
            if item.conductor==.003:
                self.assertEqual(item.run.motor,'P')
                self.assertAlmostEqual(item.other_limit,item.primary_limit)
            else:self.assertAlmostEqual(item.conductor,.0007)
        with self.assertRaises(Mismatch):sensing.configuration(phase.sample(3,8),'dual')
        with self.assertRaises(Mismatch):sensing.configuration(phase.sample(3,8),'narrow','initial')
        for m in ('P','arm','H'):
            for case in ('trimmed','drift60','initial'):
                step,first,_,second,_,_=quiet.Check(m,state=case).params()
                self.assertLess(first,step)
                self.assertLessEqual(second,0.)

    def test_separate_premature_trip(self):
        run=replace(phase.sample(3,8),test='half',origin=230)
        t=sensing.configuration(run,'hall')
        for frame,grade in [(-1,'escaped'),(229,'preexisting stop'),(230,'fault trip')]:
            self.assertEqual(sensing.score(t,dict(stop_frame=frame)),grade)
        no_cmd=replace(t,run=replace(run,request=0.))
        self.assertEqual(sensing.score(no_cmd,dict(stop_frame=-1)),'quiet on zero')
