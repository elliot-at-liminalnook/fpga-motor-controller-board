"""Metrology is not a safety sign-off. Keep the invisible cases."""
from dataclasses import replace
import unittest

import numpy as np

from ..controller import marks,identify,repeat
from ..lab import gate_check as trial,gate_search as search,optical as o,wire


class Constraint(unittest.TestCase):
    def test_blind(self):
        self.assertLess(marks.quality(np.pi/3,6),1.e-12)
        self.assertLess(marks.quality(np.pi/2,4),1.e-12)
        best,data=search.spacing(6)
        self.assertEqual(best,50.3)
        z=max(data,key=lambda r:r['worst'])
        self.assertGreater(z['worst'],.82)
        grid=np.linspace((best-1.5)*o.A,(best+1.5)*o.A,201)
        self.assertAlmostEqual(min(marks.quality(grid,6)),z['worst'],10)

    def test_independent_spacing(self):
        # Solve an exact inverse at arbitrary mark positions.
        p=marks.Procedure(48,4,.00025,0.,1.,20.,True)
        g=np.random.default_rng(83)
        a=np.arange(46)*o.TURN/48+g.normal(0.,.001,46)
        def estimate(z):
            x=z.copy()
            for _ in range(9):
                x=z-.009*np.sin(3*x)-.007*np.cos(4*x)
            return x
        w=[marks.Paired(estimate(s*a),estimate(s*a+1.),np.empty(0),
                        np.arange(46),np.arange(46),s) for s in (1,-1,1,-1)]
        s=marks.solve(w,p)
        self.assertFalse(s.warning())
        np.testing.assert_allclose(s.correct(estimate(a)),a,atol=1.e-12,rtol=0)
        self.assertLess(repeat.excursion(s,w),1.e-12)
        changed=w[:-1]+[replace(w[-1],b=estimate(-a+1.01))]
        self.assertAlmostEqual(repeat.excursion(s,changed),.01,11)
        with self.assertRaises(identify.Refusal):
            marks.solve(w,replace(p,checked=False))

    def test_ambiguity_gains(self):
        # The same warped shaft maps a fixed first-pickup interval to a
        # variable second-pickup interval except at the blind separation.
        x=np.linspace(0,o.TURN,4096,endpoint=False)
        for n in (1,3,6,8):
            warp=lambda a:a+.08*np.sin(n*a)/n
            change=lambda g:warp(x+g)-warp(x)-g
            self.assertLess(max(abs(change(o.TURN/n))),1.e-13)
            delta=50.3*o.A
            exact=.16/n*abs(np.sin(n*delta/2.))
            self.assertAlmostEqual(np.std(change(delta))*np.sqrt(2.),exact,12)


class Simulated(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (wire.OUT/'bin/wire.so').exists():raise unittest.SkipTest('Build wire first')
        cls.fn=wire.connect()

    def test_unique_and_two_senses(self):
        sensor,wheel,records,ground,cfg=trial.sample(self.fn,'development',34,'core',96,60.,4,'plain')
        m=marks.estimate(records,cfg)
        self.assertFalse(m.warning())
        self.assertGreater(wheel.viable()[0],.00025)
        for a,b in zip(records,ground):
            u=marks.locate(cfg,a)
            np.testing.assert_array_equal(b.first[u.first],b.second[u.second])
        with self.assertRaises(identify.Refusal):marks.estimate(records[:-1]+[records[0]],cfg)
        with self.assertRaises(identify.Refusal):repeat.check_interval(records[:2]*2,cfg)
        with self.assertRaises(identify.Refusal):marks.locate(cfg,replace(records[2],valid=False))

    def test_original_faults(self):
        for f in ('slip','miss','packet','swap','periodic','iron'):
            row=trial.challenge(self.fn,2350,'core',trial.POSES[0],f)
            if f=='iron':
                self.assertEqual(row['moved_bad'],1)
            else:
                self.assertEqual(row['moved_issued'],0,f)
