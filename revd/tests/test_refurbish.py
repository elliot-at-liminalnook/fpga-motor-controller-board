import unittest
from dataclasses import replace
import numpy as np
from revd import refurbish as r


class Maintenance(unittest.TestCase):
    def test_fixed(self):
        b=r.A.shop.Batch(431,8)
        w=r.A.World()
        stage=r.L.stages(b.seed,r.A.WIDE,robots=b.robots,width=b.width)
        a=stage['guided']
        before=(a.z,a.m,a.f)
        changed=replace(b,episode=2)
        for mode,record in [('all',stage['service']),('repeat',a)]:
            q=r.perturb(changed,r.A.WIDE,w,before,mode)
            for x,y in zip(q,(record.z,record.m,record.f)):
                for k in x:np.testing.assert_array_equal(x[k],y[k])
        q=r.perturb(changed,r.A.WIDE,w,before,'tip')
        np.testing.assert_array_equal(q[0]['fastener'],a.z['fastener'])
        self.assertFalse(np.array_equal(q[0]['angle'],a.z['angle']))

    def test_condition(self):
        first=np.ones(144,bool)
        first[48]=False
        current=np.ones(144,bool)
        current[-1]=False
        report=dict(good=current,ready=np.ones_like(current),usable=current)
        self.assertEqual(r.ready_by_bank(report,first,48),
                         dict(total=2,pass_all=1,false_all=1))
        self.assertEqual(r.ready_by_bank(report,first,24),
                         dict(total=2,pass_all=2,false_all=0))
