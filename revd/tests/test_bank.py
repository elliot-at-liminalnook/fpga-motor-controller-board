from unittest import TestCase
import numpy as np
from revd import bank as b


class Energy(TestCase):
    def test_charge(self):
        # A negative load into an initially full capacitor. No active sink.
        s=b.Rail()
        vals=b.impulse(s,np.full(20,-4.))
        self.assertAlmostEqual(vals[-1,0]**2,36.+.008/s.cap)
        self.assertEqual(max(abs(vals[:,1])),0.)
        z=b.impulse(b.Rail(drain=10.),np.full(20,-4.))
        self.assertLess(z[-1,0],vals[-1,0])

    def test_static(self):
        # V=6-0.045*I and I=12/V.
        x=b.impulse(b.Rail(),np.full(400,12.))
        self.assertAlmostEqual(x[-1,0],3.+np.sqrt(9.-.045*12))
        self.assertAlmostEqual(x[-1,1]*x[-1,0],12.)

    def test_independent(self):
        ps=[b.C.unit(b.SEED,i)[0] for i in range(2)]
        u=[p.device.inputs(5,0)[:7200] for p in ps]
        y,v,rc=b.run(ps,u,b.Rail(stiff=1))
        self.assertEqual(rc,0)
        for p,h,r in zip(ps,u,y):
            expected=b.M.B.run(p,h)
            for k in r.dtype.names:np.testing.assert_array_equal(r[k],expected[k])
        self.assertLess(max(abs(v.residual_J)),1.e-9)
