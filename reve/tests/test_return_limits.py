from dataclasses import replace
import csv
import unittest

import numpy as np

from ..lab import return_limits as model,return_path as legacy,loop_check as bench
from ..lab import regulation as g,terminal as t,couple as c,wire
from ..lab.records import EVIDENCE


class TwoBreaks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.candidates=bench.locked()

    def test_state_response_both_injections(self):
        for name in ('before','pi','short','main','rapid','mixed'):
            profile=self.candidates[name]
            for cell in (legacy.Cell('MAD'),legacy.Cell('M83',.71,1.36,1.01),
                         legacy.Cell('MJ',1.31,.78,.99,.345),legacy.Cell('N34',axis='u')):
                if cell.axis=='u':profile=replace(profile,weights=(0.,))
                f=np.array([37.,469.,1305.,2500.,8740.])
                loop,other,mean,end,read,*_=model.freq(cell,profile,f)
                A,B,C,D=model.realization(cell,profile)
                h=np.stack([C@np.linalg.solve(np.eye(len(A))*np.exp(2j*np.pi*model.T*tick)-A,B)+D
                           for tick in f])
                np.testing.assert_allclose(h[:,[0,1,3],0],np.stack([mean,end,read],axis=1),
                                           atol=5.e-12,rtol=1.e-11)
                np.testing.assert_allclose(-h[:,2,1],loop/(1.+loop),atol=7.e-12)
                np.testing.assert_allclose(-h[:,2,2],other/(1.+other),atol=7.e-12)
                np.testing.assert_allclose(h[:,0,1],h[:,0,2]/(1.-np.exp(-2j*np.pi*model.T*f)*
                      np.polynomial.polynomial.polyval(np.exp(-2j*np.pi*model.T*f),legacy.weight())*
                      np.polynomial.polynomial.polyval(np.exp(-2j*np.pi*model.T*f),profile.weights)),
                      rtol=1.e-8,atol=3.e-10)

    def test_classic_actuator_break_exposes_old_margin(self):
        motor=legacy.Cell('M83')
        old=bench.evaluate('before',motor,self.candidates['before'])
        self.assertGreater(old['issue_margin'],60.)
        self.assertLess(old['stage_margin'],21.)
        self.assertEqual(len(old['stage_cross'].split()),2)
        self.assertEqual(old['good'],0)
        new=bench.evaluate('main',motor,self.candidates['main'])
        self.assertGreater(new['stage_margin'],50.)
        self.assertEqual(new['good'],1)

    def test_time_response_real_pole(self):
        m=legacy.Cell('MJ')
        for axis in ['q','u']:
            x=replace(m,axis=axis)
            first=self.candidates['pi']
            _,_,ratio,P,I=first.coefficients(x)
            self.assertAlmostEqual(P/(P+I),np.exp(-ratio),places=13)
            trace,p=model.moves(x,first)
            self.assertLess(max(abs(p)),1.)
            self.assertAlmostEqual(trace[-1,0],1.,places=12)

    def test_unspecified_crossing(self):
        f=np.asarray([10.,20.,30.])
        a,b=bench.crossing(f,np.ones(3)*1.1j)
        self.assertEqual((len(a),len(b)),(0,0))
        x=bench.metrics(f,np.ones(3)*1.1j,np.ones(3),np.ones(3),np.ones(3),1.)
        self.assertLess(x['band'],0.)
        self.assertLess(x['margin'],0.)

    def test_no_changed_refinement_decisions(self):
        with (EVIDENCE/'returns-refine.csv').open() as f:
            groups=list(csv.DictReader(f))
        self.assertGreater(len(groups),150)
        for row in groups:self.assertEqual(row['good'],row['refined'])


class Execution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not all((c.OUT/f'bin/{name}.so').exists() for name in ('terminal','wire','tuned')):
            raise unittest.SkipTest('run transitions and regulation_search')
        cls.fn=wire.connect()
        cls.lib=g.connect()
        cls.original=t.connect()
        cls.settings=bench.locked()

    def device(self,key='M83',n=180):
        return c.prepare(self.fn,'development',3302,c.Spec(motor=key,n=n,case='rest'))

    def test_zero_permit_and_gap(self):
        x=self.device()
        cmd=c.request(x.b)
        cmd[82,3]=0.
        for name in ('pi','mixed','rapid'):
            y,v,e=g.run(self.lib,x,t.power('G'),g.Settings(self.settings[name],1),cmd=cmd)
            self.assertEqual(y['fault'],1.)
            self.assertEqual(y['at'],82.)
            self.assertFalse(v['accepted'][82:].any())
            self.assertTrue(v['accepted'][:82].all())
            self.assertFalse(e['probe_q'].any())

    def test_injected_after_proposal(self):
        x=self.device()
        h=t.power('S')
        test=g.Settings(self.settings['rapid'],1)
        stim=np.zeros((x.b.n,2))
        stim[81,0]=.5
        data=[g.run(self.lib,x,h,test,signal=stim,location=n) for n in (1,2)]
        first,second=data
        self.assertFalse(first[0]['fault'] or second[0]['fault'])
        self.assertGreater(first[2]['probe_q'][81],.45)
        self.assertAlmostEqual(first[2]['probe_q'][81],second[2]['probe_q'][81],places=10)
        np.testing.assert_array_equal(first[1]['torque'][:82],second[1]['torque'][:82])
        # Measuring the first two carriers is enough to distinguish the cuts.
        self.assertGreater(abs(first[2]['est_x'][82]-second[2]['est_x'][82])+
                          abs(first[2]['est_y'][82]-second[2]['est_y'][82]),.05)
        self.assertGreater(max(abs(first[1]['q'][82:]-second[1]['q'][82:])),.05)

    def test_original_input(self):
        x=self.device('D50')
        h=t.power('I')
        z,v,_=t.run(self.original,x,h,t.Method(4,shape=1))
        y,w,_=g.run(self.lib,x,h,g.Settings(self.settings['before']))
        self.assertEqual(z['fault'],y['fault'])
        # Distinct roundoff order is legitimate. Exclude gross gain changes.
        np.testing.assert_allclose(v['q'],w['q'],rtol=0.,atol=.055)
        np.testing.assert_array_equal(v['width_b'][:2],w['width_b'][:2])
