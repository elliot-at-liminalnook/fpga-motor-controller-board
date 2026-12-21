from dataclasses import replace
import unittest
import numpy as np

from ..lab import disagree as d,second_angle as a
from ..controller import checks as g


class Movement(unittest.TestCase):
    def test_signs(self):
        theta=np.arange(6)[:,None]*np.pi/3
        bits=np.cos(theta-np.arange(3)*np.pi*2/3)>0.
        np.testing.assert_array_equal(a.sectors(bits),np.arange(6))
        for state in (True,False):
            self.assertEqual(a.sectors(np.full((1,3),state))[0],-1)

    def test_switch(self):
        v=np.array([[-1,1,4], [1,-1,-2], [4,-4,-3], [-2,0,1], [-3,3,3]])
        z=a.hysteresis(v,np.array([3,3,3]),np.array([-3,-3,-3]))
        np.testing.assert_array_equal(z,np.array([[0,1,1],[0,1,1],[1,0,0],[1,0,0],[0,1,1]]))

    def test_wraparound(self):
        self.assertEqual(g.distance(65535,0),1)
        self.assertEqual(g.distance(0,65535),1)
        self.assertEqual(g.distance(32768,0),32768)
        self.assertEqual(g.distance(-81920,16384),32768)

    def test_causal(self):
        r=np.random.default_rng(25)
        def values():return r.integers(-900,900,(32,3))
        def single():return r.integers(0,65536,32)
        s=g.Signals(values(),values(),r.random(32)>.5,np.zeros(32,bool),
             np.zeros((32,3),bool),single(),single()%6,single(),single(),r.normal(size=32))
        s.raw[15:]=s.raw[14]
        s.flat[15:]=True
        result=g.checks(s)
        for count in range(1,len(s.raw)):
            previous=g.checks(g.Signals(**{k:v[:count] for k,v in vars(s).items()}))
            for key in result:
                np.testing.assert_array_equal(result[key][:count],previous[key])

    def test_deadline(self):
        for event in ('frozen','angle'):
            trial=d.Trial('fault',event,7,None,dict(primary=0,inputs=20,first_bad=11),None)
            self.assertTrue(d.shadow(trial,6)['false'])
            self.assertEqual(d.shadow(trial,11)['unsafe'],0)
            self.assertEqual(d.shadow(trial,12)['unsafe'],1)
            self.assertEqual(d.shadow(trial,-1)['unsafe'],1)
            self.assertEqual(d.shadow(trial,-1)['hidden'],1)
            self.assertEqual(d.shadow(replace(trial,log=dict(trial.log,primary=1,inputs=9)),-1)['cut'],9)


class Separate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not all((d.sc.OUT/('bin/'+name+'.so')).exists() for name in
                   ('sidecar','short7_advance','wire')):
            raise unittest.SkipTest('build the shadow and original controller')
        cls.api=d.sc.Instrument()

    def test_no_new_effect(self):
        t=self.api
        nominal=d.sc.d.connect(d.sc.OUT/'bin/short7_advance.so')(d.sc.PLAN)
        for j,k in enumerate(('M83','BW','D50','GBM')):
            i=4507
            b=d.c.Spec(motor=k,reader=d.c.s.USERS[j],n=110,white=0.)
            x=d.c.prepare(t.sensor,'development',i,b)
            h=d.t.power('S','development',i)
            row=t.run(x,h,'identical')
            self.assertEqual(row.length(),330)
            np.testing.assert_array_equal(row.inputs[:,:,:3],row.inputs[:,:,3:])
            other=t.run(x,h)
            self.assertGreater(np.count_nonzero(other.inputs[:,:,:3]!=other.inputs[:,:,3:]),100)
            z,w,v=d.sc.s.run(nominal,x,h,d.t.capture(x.lot,x.index),t.fast,t.slow,
                        guide=t.guide,samples=d.sc.PLAN.n)
            self.assertEqual(z,other.end)
            for outputs,expected in ((other.wave,w),(other.pulses,v)):
                for key in outputs:np.testing.assert_array_equal(outputs[key],expected[key])

    def test_event(self):
        seq=d.generate(self.api,'development',4507,'MJ',True,('stale','half','invalid'))
        for test in seq:
            self.assertEqual(test.log['calibration'],1)
            if test.event=='angle':
                values=test.signals.raw
                self.assertEqual(values[test.at-1],values[-1])
            if test.event=='rail':self.assertEqual(test.log['inputs'],test.at+1)
            if test.event=='shared_scale':
                self.assertLess(np.mean(abs(test.signals.second[test.at+1:]-test.signals.lead[test.at+1:])),40)
