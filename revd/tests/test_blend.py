"""Do measured inputs alone determine the catch?"""
import unittest
import numpy as np
from revd import blend as G,events as E

class Blend(unittest.TestCase):
    def test_ratio(self):
        a=np.tile([3.,2.5,4.5,250.,6.75,1.],(40,1))
        a[:5,-1]=0.
        y=G.forecast(G.Plan(1.1),a)
        self.assertAlmostEqual(4.5*3./2.5*1.1,y[-1])
        self.assertLessEqual(np.max(np.abs(np.diff(y))),.250001)
        self.assertTrue((y[:5]==4.5).all())
        a[9:,1]=.2
        np.testing.assert_array_equal(y,G.forecast(G.Plan(1.1),a))
        a[8,1]=.1
        self.assertAlmostEqual(G.forecast(G.Plan(1.1),a)[-1],6.75)
        self.assertRaises(ValueError,G.forecast,G.Plan(1.7),a)

    def test_predictive(self):
        a=np.tile([3.,1.5,4.5,410.,6.75,1.],(50,1))
        a[:6,-1]=0.
        a[10:20,2]=np.linspace(4.5,7.55,10)
        y=G.forecast(G.Plan(),a)
        v=G.forecast(G.Plan(0.,7.,.45,1.5),a)
        self.assertTrue(np.all(v<=y+.0000001))
        self.assertLess(min(v[14:21]),6.)
        self.assertLessEqual(max(abs(np.diff(v))),.410001)
        self.assertTrue((v>=4.5).all())

    def test_parity(self):
        seed=E.R.SEED
        ps=E.R.V.inputs(0,E.R.R.STAGED,seed)
        settings=E.R.policy(0,'correct',0.)
        before=(G.F.native,G.F.B.native)
        run=lambda:G.F.grip(ps,0,seed,settings,drop=.02)
        a=run()
        self.assertTrue(a.alarm.max())
        with G.route():
            b=run()
        self.assertEqual(before,(G.F.native,G.F.B.native))
        np.testing.assert_array_equal(a,b)
        with G.route(G.Plan(1.04),G.E.Acquisition(mode=1)):
            c=run()
        self.assertGreater(np.max(abs(c.left-b.left)),1.e-5)
        self.assertLessEqual(c.command.max(),6.9000001)
        self.assertEqual(before,(G.F.native,G.F.B.native))
