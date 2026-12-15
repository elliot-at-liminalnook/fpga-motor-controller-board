import unittest
import numpy as np
from scipy.linalg import expm
from dataclasses import replace
from revc import loop_roots as lin,loop_gain as lg,late_pulse as lp
from revc.held import Mismatch,HERE


def coupled(dt,r,l,tau):
    # Independent continuous-time transition including current filtering.
    return expm(dt*np.array([[-r/l,0.,1./l],[1./tau,-1./tau,0.],[0.,0.,0.]]))


class TestLinear(unittest.TestCase):
    def test_repeated_mode(self):
        for dt in (0.,1.e-7,2.e-6,50.e-6):
            for tau in (150.e-9,lin.BASE_L/lin.BASE_R):
                params=dt,lin.BASE_R,lin.BASE_L,tau
                np.testing.assert_allclose(lin.section(*params),coupled(*params),rtol=1.e-11,atol=2.e-12)

    def test_delayed_loop(self):
        for groups in (6,7):
            for late in (0,1,2):
                c=lin.Case(groups,.5,.8,1.02,late)
                a,b=c.base()
                x,y=c.base(coupled)
                np.testing.assert_allclose(a,x,atol=1.e-12)
                np.testing.assert_allclose(b,y,atol=1.e-12)
                # The integral holds the resistive drop at constant current.
                resistance=lin.FIXED+.8*lin.MOTOR
                state=np.array([1.,1.]+[resistance]*(3+late))
                np.testing.assert_allclose(a@state,state,atol=1.e-12)
                self.assertAlmostEqual(b@state,1.02)

    def test_timing_boundaries(self):
        self.assertEqual(lin.clocks(6)[0],[-1368,32,1432,2832,4232,5632])
        self.assertEqual(lin.clocks(7)[0],[-1080,120,1320,2520,3720,4920,6120])
        def stable(delay):
            return next(z['stable'] for z in lin.Case(ratio_L=.5,extra=delay).analyze() if z['factor']==.52)
        self.assertEqual([stable(d) for d in range(3)],[1,0,0])
        self.assertRaises(Mismatch,lin.Case(extra=3).base)
        self.assertRaises(Mismatch,lin.gains,-1)

    def test_holdouts(self):
        items=list(lg.trials())
        self.assertEqual(len(set(t.tag for t in items)),201)
        self.assertEqual(len({x.line() for x in items}),201)
        for attrs in [dict(inductance=0.),dict(gain=1.4),dict(angle=360.),dict(resistance=-1.)]:
            self.assertRaises(Mismatch,lg.Variation(**attrs).validate)
        self.assertRaises(Mismatch,replace(items[0],factor=.9).line)

    def test_late_scenarios(self):
        jobs=list(lp.trials())
        self.assertEqual(len({q.line() for q in jobs}),100)
        self.assertRaises(Mismatch,replace(jobs[0],late=0,disarm=True).line)
        self.assertRaises(Mismatch,replace(jobs[0],late=3).line)
        self.assertIn('staged[',lp.delayed(lg.vary((HERE/'m4/area.cpp').read_text())))
