import unittest
from dataclasses import replace
import numpy as np
from revd import transfer as t

class Grants(unittest.TestCase):
    def test_counterexamples(self):
        base=t.Lease()
        def allow(permission=base,**kw):
            q=dict(session=7,pair=1,age=1,previous=4.5,request=4.85,
                     level=2.,reading=1.6,normal=4.5,max_N=6.65,step=.36)
            return t.first_grant(permission,**(q|kw))
        self.assertTrue(allow())
        for k in ('tested','armed','authority','link'):
            self.assertFalse(allow(replace(base,**{k:False})))
        self.assertFalse(allow(replace(base,prior_fault=True)))
        for k,v in dict(age=3,pair=2,session=6,request=4.9,reading=1.95,
                        previous=4.,normal=float('nan')).items():
            self.assertFalse(allow(**{k:v}),k)

    def test_prefix(self):
        k=t.K
        d=k.ARMS['soft']
        ps=[p for p,x in k.load('default',t.SEED,0,'short')]
        args,drop=k.scenario(t.SEED,0,d,t.COMMON)
        with k.G.route(d.policy,k.acquisition(t.COMMON)):
            y=k.F.grip(ps,0,t.SEED,drop=drop,**args)
        r=t.replay(y,d,t.SEED,0,fake=True)
        self.assertEqual(r['injected'],1)
        self.assertEqual(r['shared'],1)
        self.assertEqual(r['two'],0)
        # Future changes cannot authorize a correction on an earlier frame.
        y.shearR[43000:]=10.
        y.reading[43001:]=.1
        self.assertEqual(r,t.replay(y,d,t.SEED,0,fake=True))
        with self.assertRaises(ValueError):k.G.forecast(d.policy,np.ones((2,5)))
