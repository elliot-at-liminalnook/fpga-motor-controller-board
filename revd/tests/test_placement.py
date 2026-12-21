"""Independent work, reversal, static friction and causal withdrawal tests."""
import unittest
from dataclasses import replace
import numpy as np
from revd import placement as p


class Table(unittest.TestCase):
    def test_ground(self):
        a=np.array([[1.,1.,0.,0.,.4,.5], [1.,1.,0.,2.,0.,.5],
                  [1.,1.,0.,.4,0.,.5], [1.,1.,0.,.25,-.75,.5],
                  [.5,1.,2.,0.,1.,.2],[.5,1.,2.,0.,-1.,.2]])
        result=np.zeros((len(a),3))
        p.native().d_ground(len(a),a,result)
        # Fourth case brakes at -1.25 m/s², then accelerates the other
        # way at -0.25 for 0.8 seconds. Closed-form position -0.055 m.
        np.testing.assert_allclose(result[:4,:2],[[0.,0.],[1.75,1.5],[.16,0.],[-.055,-.2]],atol=1.e-13)
        expected=.4*(1.-np.exp(-1.))
        np.testing.assert_allclose(result[4,:2],[.2-.5*expected,expected])
        np.testing.assert_allclose(result[4,:2],-result[5,:2])
        self.assertTrue(np.all(result[:,2]>=0.))
        for init,r in zip(a[:4],result[:4]):
            self.assertAlmostEqual(r[2],init[-1]*(.025+.080 if init[4]<0 else abs(r[0])))

    def test_response(self):
        seed=p.H.seed(0)
        ps=[p.H.L.hardware(seed,j,p.H.recipe('default'))[0] for j in (22,23)]
        def go():return p.P.grip(ps,11,seed,delay=0.,rate=240.)
        before=go()
        self.assertFalse(p.P.place(before)['clear'])
        with p.route(p.Plan()):
            np.testing.assert_array_equal(go(),before)
        with p.route(p.ARMS['gentle']):
            y=go()
        event=np.argmax(before.opening)
        np.testing.assert_array_equal(y[:event],before[:event])
        self.assertGreater(y.command[event],4.)
        self.assertLess(y.command[event+3400],.051)
        self.assertEqual(y.command[event+4050],0.)
        with p.route(replace(p.Plan(),friction=.3)):
            u=go()
        self.assertFalse(np.array_equal(u.center,before.center))
        self.assertLess(max(abs(u.balance)),1.e-7)
