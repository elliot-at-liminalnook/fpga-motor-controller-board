import itertools
import math
import unittest
import numpy as np
from revc import quiet as q


class Warning(unittest.TestCase):
    def test_repeated(self):
        for p,r in [(1.,0.),(.2,.2),(.5,.1),(.1,.01),(.0001,1.e-8)]:
            for steps in range(6):
                total=0.
                for path in itertools.product(range(3),repeat=steps):
                    value=math.prod((1-p,p-r,r)[i] for i in path)
                    if 2 in path or any(a==b==1 for a,b in zip(path,path[1:])):
                        total+=value
                self.assertAlmostEqual(total,q.trip(p,r,steps),places=13)
        self.assertEqual(q.trip(1.,0.,2),1.)
        self.assertEqual(q.trip(1.,0.,1),0.)

    def test_variance(self):
        # Independent rounded, high resolution normal measurements.
        d=q.distribution(0.,.04,.005,7)
        self.assertAlmostEqual(q.std(d)**2,(.04**2+.005**2/12)/7,places=9)
        e=q.distribution(.03,.02,.005,7)
        self.assertAlmostEqual(float(np.dot(*e)),.03,places=8)

    def test_binary_limit(self):
        # Sum all accepted pairs directly, including exact equality.
        for t in (False,True):
            a=q.distribution(.3,.04,.03,3)
            b=q.distribution(-.14,.1,.03,3)
            expected=0.
            for x,p in zip(*a):
                for y,m in zip(*b):
                    bound=np.float32(8*(1311 if t else 328)/32768.)+abs(y)/np.float32(8 if t else 16)
                    if abs(x-y)>bound:expected+=p*m
            self.assertAlmostEqual(q.mismatch(a,b,8.,t),expected,places=12)
        a=(np.array([328./32768],dtype=np.float32),np.ones(1))
        b=(np.zeros(1,dtype=np.float32),np.ones(1))
        self.assertEqual(q.mismatch(a,b,1.,False),0.)
        self.assertEqual(q.mismatch(a,b,.999,False),1.)

    def test_quiet_range(self):
        self.assertEqual(len(set(q.cases())),58)
        for t in q.cases():
            if t.backup=='dual' and t.state=='trimmed' and t.multiplier<=1.:
                self.assertEqual(t.compute()['mean_s_one'],'outside screen')
        case=q.Check()
        self.assertTrue(.19<case.compute()['mean_s_one']<.21)
        self.assertTrue(34.<case.compute()['second_frame_mA']<36.)
        self.assertTrue(.5<case.compute()['q_100Hz_mA']<.6)
