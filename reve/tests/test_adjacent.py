import unittest
from types import SimpleNamespace as S
import numpy as np
from ..controller import adjacent as m,checks as c


class History(unittest.TestCase):
    def test_overlap(self):
        raw=np.arange(16*25*3,dtype=np.int32).reshape(-1,25,3)
        v=m.take(raw)
        self.assertFalse(v[0].any())
        for j in range(1,len(v)):
            np.testing.assert_array_equal(v[j,6:],raw[j-1,:19])
            if j>1:np.testing.assert_array_equal(v[j,:6],raw[j-2,-6:])
        self.assertEqual(v[-1,-1,-1],raw[-2,18,-1])

    def test_sensor_offset(self):
        x=np.arange(300)*733+19037
        s=S(angle=x%65536,optical=(x+10500)%65536,raw=x,motion=np.full(300,733.*3./c.SCALE))
        for n in (12,48,144):
            a,b=m.motion_test(s,n)
            self.assertFalse(a.any())
            self.assertFalse(b.any())

    def test_mutate(self):
        gen=np.random.default_rng(7)
        samples=gen.integers(-2047,2047,(300,25,3),dtype=np.int32)
        def words():return gen.integers(0,65536,300,dtype=int)
        sig=S(angle=words(),optical=words(),raw=words(),motion=gen.uniform(-.1,.1,300))
        before=m.indicators(sig,samples)
        for k in (1,2,110,250):
            other=samples.copy()
            other[k-1,19:]=9999
            other[k:]=9999
            for key,val in m.indicators(sig,other).items():
                np.testing.assert_array_equal(val[:k+1],before[key][:k+1])

    def test_reference_thresholds(self):
        from ..controller.scale import known
        np.testing.assert_array_equal(
            known(np.array([-1,0,3054,3055,3151,3152,65535])),
            [True,True,True,False,False,True,True])

    def test_rolling_disagreement(self):
        from ..controller.scale import block,drift
        gen=np.random.default_rng(101)
        sensor=gen.integers(-24564,24553,(1000,2),dtype=np.int32)
        other=sensor+gen.integers(-700,701,sensor.shape,dtype=np.int32)
        issue=drift(sensor,other)
        with self.assertRaises(ValueError):drift(sensor[:,:1],other)
        for j in range(len(issue)):
            x=sensor[max(0,j-11):j+1]
            y=other[max(0,j-11):j+1]
            self.assertEqual(issue[j],j>=12 and any(
                50*abs(sum(int(z) for z in col))>36000+sum(int(abs(z)) for z in mag)
                for col,mag in zip((x-y).T,y.T,strict=True)))
        a=np.full((30,2),60)
        self.assertFalse(drift(a,0*a).any())
        a[14,1]+=1
        np.testing.assert_array_equal(np.flatnonzero(drift(a,0*a)),np.arange(14,26))
        np.testing.assert_array_equal(block(-a),-block(a))
