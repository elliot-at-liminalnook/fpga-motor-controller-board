import unittest
import math
from dataclasses import replace
from revc.joint import Trial,KEYS,split,suffix_settle,response,score,jobs,QUANTUM
from revc.held import Mismatch


class SeparateOutput(unittest.TestCase):
    def test_trajectory(self):
        for trial in jobs():
            self.assertTrue(trial.line())
            self.assertAlmostEqual(trial.target(0.),0.)
            self.assertAlmostEqual(trial.target(.012+trial.T*.5),.5*trial.excursion)
            self.assertAlmostEqual(trial.target(.025+trial.T),trial.excursion)
            self.assertAlmostEqual(trial.target(.037+trial.T*2),0.)
            w=math.sqrt(trial.K*(1./.1+1./.9)/trial.p['inertia'])
            self.assertAlmostEqual(w/(2*math.pi),trial.resonance)
        for args in (dict(fault='unlisted'),dict(periods=0),dict(event=46500),dict(lag=-1)):
            with self.assertRaises(Mismatch):Trial(**args).line()

    def test_record(self):
        case=Trial(periods=120,event=20,stride=60)
        def row(frame):
            return ' '.join([case.key,str(frame)]+['0']*(len(KEYS)-1))+'\n'
        good=row(60)+row(120)
        self.assertEqual(len(next(split([case],good))[1]),2)
        for text in [row(60),row(120)+row(60),good+row(60),good.replace(' 0 ',' nan ',1)]:
            with self.assertRaises(Mismatch):list(split([case],text))
        _,data=next(split([case],good))
        data[-1]['a_drive']=.02
        with self.assertRaises(Mismatch):score(case,data,'a')

    def test_settling(self):
        data=[dict(frame=i,q=QUANTUM*2 if i<=1000 else 0.) for i in range(1,1201)]
        delay=suffix_settle(data,lambda r:r['q'],QUANTUM,.02)
        self.assertAlmostEqual(delay,30.05)
        self.assertEqual(suffix_settle(data[:-2],lambda r:r['q'],QUANTUM,.02),'')
        self.assertEqual(suffix_settle(data,lambda r:r['q'],QUANTUM*3,.01),0.)

    def test_disturbance(self):
        active=Trial(label='loaded',task='hold',event=4,bump=.2)
        quiet=replace(active,label='base',bump=0.)
        data=[dict(frame=i,live=3,a_command=0.,a_accepted=0.,a_sensor=0.,
                   a_output=0.,a_u=0,a_v=0,a_z=0) for i in range(1,15)]
        changed=[r.copy() for r in data]
        changed[5]['a_command']=2.
        changed[7]['a_v']=3
        groups={'loaded':(active,changed),'base':(quiet,data)}
        row=response([('loaded','base')],groups)[0]
        self.assertEqual(row['issued_by_us'],100.)
        self.assertEqual(row['duty_by_us'],200.)
        self.assertEqual(row['accepted_by_us'],'')
        changed[0]['a_output']=.1
        with self.assertRaises(Mismatch):response([('loaded','base')],groups)
