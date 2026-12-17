import unittest
import numpy as np
from revd import results as r


class Evidence(unittest.TestCase):
    def test_sparse_denominator(self):
        rows=[dict(page=8,pair=i,robot=i//12,jobs={'7':{'success':int(i==23)}})
              for i in range(24)]
        np.testing.assert_array_equal(r.supplement(rows[-1:],rows),[[0,0],[1,1]])
        with self.assertRaisesRegex(ValueError,'incomplete system'):
            r.supplement(rows[-1:],rows[-1:])

    def test_asymmetric(self):
        x=np.zeros((24,2),int)
        x[:12]=1
        y=np.ones_like(x)
        a=r.counts(x,y)
        np.testing.assert_array_equal(a,[[24,24,24],[0,24,0]])
        v=np.repeat(a[:,None,[0,2]],10,axis=1)
        z=r.assess(v,draws=200)
        self.assertEqual(z['mean'],1.)
        self.assertGreater(z['empty'],0)
        self.assertFalse(z['passes_statistical_rule'])
        np.testing.assert_array_equal(r.counts(y,x).sum(0),[48,24,24])

    def test_extension(self):
        x=np.ones((80,10,2),int)*12
        x[:,6]=0
        a=r.assess(x,draws=400)
        self.assertIsNone(a['mean'])
        self.assertFalse(a['support'])
        b=np.ones((48,2),int)
        z=r.assess(x,b,draws=400)
        self.assertEqual(z['mean'],1.)
        self.assertTrue(z['passes_statistical_rule'])
        self.assertEqual(x[1,6].sum(),0)
        b[:24,1]=0
        z=r.assess(x,b,draws=400)
        self.assertAlmostEqual(z['mean'],.95)
        self.assertFalse(z['passes_statistical_rule'])
        self.assertFalse(r.assess(x,b[:23],draws=400)['support'])

    def test_shops(self):
        a=np.array([[24,0],[24,24]])
        # Two robots resampled as two intact blocks, never as fingers.
        z=r.boot(a,100,np.random.default_rng(8))
        self.assertEqual(set(z[:,1]),{0,24,48})
        self.assertEqual(set(z[:,0]),{48})
        with self.assertRaises(ValueError):r.counts(np.ones((13,1)),np.ones((13,1)))
        with self.assertRaises(ValueError):r.supplement([],[
            dict(page=8,pair=i,robot=0,jobs={'7':{'success':1}}) for i in range(12)])
