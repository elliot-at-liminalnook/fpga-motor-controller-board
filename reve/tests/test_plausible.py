import unittest

import numpy as np
from ..lab import plausible as p


class NewMotion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.call=p.connect(p.library()[0])

    def test_delayed_reference(self):
        cfg=[(0,2,12),(0,2,7),(5,2,12),(0,2,31)]
        n=45
        first=np.zeros(n,dtype=int)
        second=np.zeros(n,dtype=int)+65534
        second[6:]=65535
        second[9:]=0
        self.assertEqual(p.evaluate(self.call,cfg,first,second).tolist(),[21,16,21,40])
        first[19:]=65532
        self.assertEqual(p.evaluate(self.call,cfg,first,second).tolist(),[-1,16,21,-1])
        self.assertTrue((p.evaluate(self.call,cfg,first,second[:]*-1)==[-1,16,21,-1]).all())

    def test_prior_inputs_only(self):
        rng=np.random.default_rng(9707)
        primary=np.repeat(rng.integers(-2,4,50),rng.integers(30,90,50))
        counts=rng.integers(-3,4,len(primary)).cumsum()
        # Specification by start of each stable run, inclusive.
        for band,steps,wait in p.RULES[::3]:
            goal=-1
            anchor=0
            for i in range(len(primary)):
                if abs(primary[i]-primary[anchor])>band:anchor=i
                if i-anchor>=wait and abs(counts[i-wait]-counts[anchor])>=steps:
                    goal=i
                    break
            out=p.evaluate(self.call,[(band,steps,wait)],primary,counts)
            self.assertEqual(int(out[0]),goal)

    def test_stationary_ambiguity_and_input_errors(self):
        seq=np.ones(100,dtype=int)
        correct=p.evaluate(self.call,p.RULES,seq,seq)
        self.assertTrue((correct==-1).all())
        broken=[(0,0,0),(0,2,32),(190,3,1),(0,77,30)]
        self.assertEqual(p.evaluate(self.call,broken,seq,seq).tolist(),[0]*len(broken))

    def test_blind_to_auxiliary_telemetry(self):
        e=np.zeros(60,dtype=p.c.s.WORD)
        e['data'][:,0]=12
        e['data'][:,2]=np.arange(60)
        e['data'][:,4]=229
        self.assertTrue((p.main_angle('OA',e)==192).all())
