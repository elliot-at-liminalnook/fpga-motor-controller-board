import unittest
from dataclasses import replace
from revc import subpulse as s,timer_room as clock
from revc.held import HERE,Mismatch


class TestSubpulse(unittest.TestCase):
    def test_selective_build(self):
        source={p:(HERE/'m4'/p).read_text() for p in ('step.c','execute.hpp','live.cpp','read_fixture.cpp')}
        trial=s.patch(source)
        self.assertNotIn('division',source['step.c'])
        self.assertEqual(trial['step.c'].count('s->half*s->division'),3)
        self.assertEqual(trial['live.cpp'].count('c.jitter('),2)
        self.assertRaises(Mismatch,s.patch,trial)

    def test_subcycle_inputs(self):
        items=list(s.experiments())
        self.assertEqual(len({x.tag for x in items}),184)
        self.assertTrue(all(x.line().startswith(x.trial.run.line().rstrip()+' ') for x in items))
        for bad in (dict(division=0),dict(division=3),dict(division=64),dict(steps=0),
                     dict(skew=5.01),dict(scatter=-1.),dict(scatter=float('nan'))):
            self.assertRaises(Mismatch,replace(items[0],**bad).line)

    def test_averaging_boundaries(self):
        data=[dict(q=.05,request=50000.) for i in range(3200)]
        self.assertEqual(s.timing(data)['total_missed'],0)
        data[1199]['q']=10.
        data[2800]['q']=10.
        self.assertEqual(s.timing(data)['total_missed'],0)
        data[1200]['q']+=.41
        data[2799]['q']-=.41
        t=s.timing(data)
        self.assertEqual([t[k] for k in ('first_us','last_us','inner_missed','total_missed')],[0,79000,0,2])
        data[1400]['q']+=.5
        self.assertEqual(s.timing(data)['inner_missed'],20)

    def test_real_counter_range(self):
        c=clock.candidate(32)
        self.assertEqual(c['half_count'],44800)
        self.assertEqual(c['crest_margin'],3392)
        self.assertAlmostEqual(clock.candidate(16)['resolution_ns'],1.e9/168.e6/16.)
        self.assertEqual(clock.candidate(32,20000)['range_ok'],0)
        self.assertEqual(clock.candidate(1,60001)['integer'],0)
        self.assertRaises(Mismatch,clock.candidate,17)

    def test_mismatch_matters(self):
        y=dict(label='m',tag='case',division=1,peak_A=.2,max_current=1500)
        self.assertTrue(s.compare(y,{'m':dict(peak_A=.2,max_current=1300)}))
        self.assertRaises(Mismatch,s.compare,y,{'m':dict(peak_A=.25)})
