"""Hand checks, negative controls and gradient tests for the learned readouts."""
import unittest
import hashlib

import numpy as np

from .. import learn as net, public, slip


class ReadoutTests(unittest.TestCase):
    def test_derivative(self):
        # Central differences exercise every parameter of a two hidden layer
        # map. Test the derivative independently of the training objective.
        rng=np.random.default_rng(2917)
        x=rng.normal(size=(4,3))
        weights=np.array([[.7],[.2],[.9],[1.9]])
        layers=[(rng.normal(size=(i,j)),rng.normal(size=j)) for i,j in ((3,2),(2,3),(3,2))]
        def forward(z):
            for w,b in layers[:-1]:
                z=np.tanh(z@w+b)
            return z@layers[-1][0]+layers[-1][1]
        for binary,delta in ((True,0.),(False,0.),(False,.3)):
            y=rng.integers(0,2,size=(len(x),2))
            def loss():
                z=forward(x)
                diff=abs(z-y)
                e=np.logaddexp(0,z)-z*y if binary else (
                    np.where(diff>delta,delta*(diff-delta/2),diff**2/2) if delta else diff**2/2)
                return np.sum(e*weights)/len(x)
            grads=net.gradients(layers,x,y,binary,weights,delta)
            for L,(w,b) in enumerate(layers):
                for j,p in enumerate((w,b)):
                    for i in np.ndindex(p.shape):
                        a=p[i]
                        p[i]=a+1e-5
                        hi=loss()
                        p[i]=a-1e-5
                        lo=loss()
                        p[i]=a
                        self.assertAlmostEqual((hi-lo)/2e-5,grads[L][j][i],places=7)

    def test_fit(self):
        x=np.linspace(-1,1,512)
        r=net.ridge(x,2+3*x,.25)
        # Standard deviation scales both axes. In 1D ridge shrinks slope by
        # 1/(1+penalty) = 0.8 here.
        self.assertAlmostEqual(float(r([1.])[0,0]),4.4,places=12)
        clf=net.train(x,x>0,binary=True,batch=32)
        self.assertTrue(np.all(clf([-.3,.3])[:,0].round()==[0,1]))
        dump=clf.pack()
        restored=net.Head.load(dump)
        np.testing.assert_array_equal(clf(x),restored(x))
        dump["width"]=[0.]
        with self.assertRaises(ValueError):
            net.Head.load(dump)
        with self.assertRaises(ValueError):
            restored([np.nan])

    def test_public_corruption(self):
        raw=b"hello\n"
        spec=public.Recording("nad","data/abc.csv",6,"ce013625030ba8dba906f756967f9e9ca394464a",
                              hashlib.sha256(raw).hexdigest())
        self.assertEqual(spec.verify(raw),spec.sha256)
        with self.assertRaises(ValueError):
            spec.verify(b"Hello\n")
        with self.assertRaises(ValueError):
            public.Recording("nad","data/../secret.csv",6,spec.oid,spec.sha256)

    def test_causal(self):
        t=np.arange(225)*.005
        x=np.random.default_rng(124).normal(size=(len(t),5,3))
        for v in slip.CONFIGS:
            all_data=slip.inputs(t,x,v)
            left=slip.inputs(t[:155],x[:155],v)
            np.testing.assert_allclose(all_data[:155],left,rtol=0,atol=1.e-12)
        # A field shared by all five readers cancels before the common model.
        change=np.cos(t[:,None,None]*240.)*45.
        np.testing.assert_allclose(slip.inputs(t,x,"common"),slip.inputs(t,x+change,"common"),
                                   rtol=0,atol=1.e-11)

    def test_manual_edges(self):
        t=np.arange(1000)*.005
        y=(t<.08)|((t>=1)&(t<1.5))|((t>=3)&(t<4.))
        c=slip.Capture("fixture",t,None,y)
        p=np.zeros(len(t))
        p[210:230]=1
        p[245:250]=1
        p[590:760]=1
        v,rows=slip.measure(c,p,.5)
        self.assertEqual(v["unobserved"],1)
        self.assertEqual(v["events"],2)
        self.assertEqual(v["hits"],1)
        self.assertEqual(v["false_starts"],1)
        self.assertEqual(rows[1]["already_active"],1)
        self.assertAlmostEqual(rows[0]["delay_ms"],50.)
        self.assertEqual(v["by_50"],1)
        self.assertEqual(v["by_100"],1)

    def test_group_leakage(self):
        all_test=[]
        for fold in range(4):
            train,valid,test=map(set,slip.sets(fold))
            self.assertEqual(len(train|valid|test),16)
            self.assertNotIn(slip.STATIC,train|valid|test)
            all_test.extend(test)
        self.assertEqual(len(set(all_test)),len(all_test))
