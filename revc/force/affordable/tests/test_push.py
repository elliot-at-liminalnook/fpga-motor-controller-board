from ..push import jac,Map
from ..share import pooled
from .test_leverage import dummy,matrix
import numpy as np
import unittest


def point(q):
    M=matrix(q[0],2)
    p=np.array([.012,0.,.0765])
    for i,x in enumerate(([.024,0,.128],[.124,0,0],[.14,0,0])):
        M=M@matrix(q[i+1],1)
        p+=M@x
    return p


class Test(unittest.TestCase):
    def test_motion(self):
        q=np.random.default_rng(0).normal(size=(20,5))
        for J,u in zip(jac(q),q):
            for j in range(4):
                d=1e-6*np.eye(5)[j]
                np.testing.assert_allclose(J[j],(point(u+d)-point(u-d))/2e-6,atol=1e-9)

    def test_prediction(self):
        u=np.random.default_rng(1).normal(size=(60,4))
        fit=pooled(np.column_stack((u,u*595.)),"replay")
        np.testing.assert_allclose(fit.response,595.*np.eye(4))
        fit.prior=0.
        x=dummy(12)
        r=dummy(12)
        x.angle[:,3]=1.23
        f=[1.2,-.8,1.64]
        x.current[:,:4]=-595.*(jac(x.angle)@f)
        with self.assertRaises(ValueError):
            fit.predict(x,None)
        y=Map.load(fit.pack()).predict(x,None,r)
        np.testing.assert_allclose(y,np.tile(f,(12,1)),atol=1e-8)
        r.goal[2,0]+=.1
        with self.assertRaises(ValueError):
            fit.predict(x,None,r)
