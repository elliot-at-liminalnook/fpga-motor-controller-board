import unittest
import math
from dataclasses import replace
from revc import guarded as g
from revc.held import Mismatch


def stream(angles):
    return [dict(angle=a,coarse=int(round(a/112.))%4096,good=3,
             seq=(0xfffffffe+k)%2**32,stamp=(0xffffa000+8400*k)%2**32) for k,a in enumerate(angles)]


class AngleTests(unittest.TestCase):
    def test_crossing_zero(self):
        r=stream([65530,3,13,22])
        for z in r:z['coarse']=0
        self.assertEqual([y[1] for y in g.independent(r,3)],[0,9,10,9])
        self.assertEqual([y[2] for y in g.independent(r,3)],[0,0,1,-1])
        self.assertTrue(all(not x[0] for x in g.independent(r,3)))
        r[-2]['stamp']-=1
        self.assertEqual([y[0] for y in g.independent(r,3)],[0,0,2,2])

    def test_slow_reference_divergence(self):
        frames=stream([1120,1120,1120,1120,1120])
        for k,z in enumerate(frames):z['coarse']=10+k
        self.assertEqual([r[0] for r in g.independent(frames,3)],[0,0,0,16,16])
        for z in frames:z['good']=1
        self.assertTrue(all(not x[0] for x in g.independent(frames,1)))

    def test_time_cost(self):
        y=dict(c_busy=1400,g_busy=150)
        r=g.ar.contract(6)
        self.assertEqual(g.deadline(r,y,0),812)
        self.assertEqual(g.deadline(r,y,16),812)
        self.assertGreater(g.deadline(r,y,24),0)
        self.assertLess(g.deadline(g.ar.contract(7),y,24),0)
        self.assertLess(g.deadline(r,y,32),0)

    def test_invalid_input(self):
        p=g.Trial('test')
        for x in [replace(p,fault='bad'),replace(p,mode=4),replace(p,fault='drift')]:
            self.assertRaises(Mismatch,x.code)
        self.assertEqual(115,len(set(x.job.run.name for x in g.trials())))
        x=stream([0,0])
        x[0]['angle']=65536
        self.assertTrue(all(y[0]==1 for y in g.independent(x,3)))
