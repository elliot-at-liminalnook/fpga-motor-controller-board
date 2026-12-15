import unittest
import numpy as np

from revc.held import Mismatch
from ..skin import DIST, SHAPE, prefix
from ..traction import SLIDERS, order_accuracy, ridge, coefficients, elements, causal, extrapolate


class TractionTest(unittest.TestCase):
    def test_sum_and_shape_of_parallel_contacts(self):
        truth=np.array([.09,0.,.2,.05,.22,.44])
        y=elements(SHAPE)@truth
        result=coefficients(np.array([y,y]))
        np.testing.assert_allclose(result,truth,atol=1.e-9)
        self.assertAlmostEqual(sum(result),1.)
        self.assertTrue(np.all(result>=0.))
        self.assertTrue(np.all(np.diff(y)>=0.))
        self.assertTrue(np.max(np.diff(y,n=2))<1.e-10)
        np.testing.assert_array_equal(elements(-1.),np.zeros(len(SLIDERS)))
        np.testing.assert_array_equal(elements(8.),np.ones(len(SLIDERS)))

    def test_causality_and_reversed_plate(self):
        motion=np.maximum(0.,np.arange(3400)-1760)*.0055
        fx=np.minimum(3.,motion*2.)
        fy=np.zeros_like(fx)
        fz=np.full_like(fx,4.)
        a=prefix(motion,-fx,-fx,fy,fz)
        b=prefix(-motion,fx,fx,fy,fz)
        for x,y in zip(a,b):
            np.testing.assert_array_equal(x,y)
        self.assertAlmostEqual(a[1][-1],.75)
        # A large disturbance starting one sample after a decision
        # cannot change the decision. Neither can truncating the file.
        k=40
        stop=a[0][k-1]+1
        fy[stop:]=12.
        c=prefix(motion,-fx,-fx,fy,fz)
        e=prefix(motion[:stop],-fx[:stop],-fx[:stop],fy[:stop],fz[:stop],DIST[:k])
        for x,y,t in zip(a,c,e):
            np.testing.assert_array_equal(x[:k],y[:k])
            np.testing.assert_array_equal(x[:k],t)
        self.assertGreater(c[3][-1],a[3][-1])
        with self.assertRaises(Mismatch):
            prefix(fx,fx,fx,fy,fz)

    def test_models_never_read_labels_or_future_values(self):
        k=13
        w=np.ones_like(SLIDERS)/len(SLIDERS)
        row=dict(net=DIST*.2,along=DIST*.21,other=DIST*.01,ratio=DIST*.22)
        a=causal([row],k)
        b=extrapolate([row],k,w)
        for v in row.values():
            v[k:]=np.nan
        row["mu"]=np.nan
        np.testing.assert_array_equal(a,causal([row],k))
        np.testing.assert_array_equal(b,extrapolate([row],k,w))

    def test_rank_does_not_imply_capacity(self):
        high=np.array([False,True,False,True])
        self.assertAlmostEqual(order_accuracy([.1,.11,.1,1.4],high),1.)
        self.assertAlmostEqual(order_accuracy(np.ones(4),high),.5)
        self.assertAlmostEqual(order_accuracy([2.,1.,3.,0.],high),0.)
        y=ridge(np.ones((4,2)),np.arange(4)*.2,np.ones((3,2)))
        np.testing.assert_allclose(y,np.full(3,.3))
