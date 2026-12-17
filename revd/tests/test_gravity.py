from unittest import TestCase
import numpy as np
from revd import gravity as g,pose as p


class Orientation(TestCase):
    def test_linear(self):
        # Unequal installation angles, no standardization from unknown devices.
        x=np.tile(g.POSES,(2,1,1))
        a=np.array([[5.,.10,.20],[-.45,3.,.34]])
        b=np.array([.065,15.])
        y=np.einsum('ijk,ik->ij',x,a)+b[:,None]
        w,ok=g.fit((x,y))
        self.assertTrue(ok.all())
        np.testing.assert_allclose(w[:,1:],a,atol=1.e-6)
        np.testing.assert_allclose(w[:,0],b,atol=1.e-6)

    def test_unknown_axis(self):
        b=g.A.shop.Batch(134,10)
        h=g.setup(b)
        t=g.commission(g.readings(b,h,poses=g.FLAT,spacing=.01))
        self.assertFalse(t['first'].any())
        t=g.commission(g.readings(b,h,miss=1.))
        self.assertFalse(t['first'].any())

    def test_force_scale(self):
        # Gravity alone reveals the product of sensitivity and mass.
        x=np.array([[.3,.4,.8660254]])
        a={'moment':np.array([[4.,0.,0.]]),'span':np.array([1.]),
           'offset':0.,'memory':0.,'temperature':0.,'lead':0.}
        b=a|dict(moment=2.*a['moment'],span=.5*a['span'])
        def read(obj,external):return g.raw(obj,x,0.,np.random.default_rng(6),external)[0]
        self.assertEqual(read(a,0.),read(b,0.))
        self.assertNotEqual(read(a,10.),read(b,10.))

    def test_no_ground_truth(self):
        q=p.C.unit(p.SEED,3)[0]
        model,u=p.trial_inputs(q,3,1,'follow')
        alternate,v=p.trial_inputs(q,3,1,'remote')
        self.assertEqual(model.law,alternate.law)
        np.testing.assert_array_equal(u[:,9],v[:,9])
        self.assertGreater(np.max(abs(u[:,6]-v[:,6])),1.)
        changed,w=p.trial_inputs(q,3,1,'heavy')
        fixed,t=p.trial_inputs(q,3,1,'vector')
        np.testing.assert_array_equal(w[:,9],t[:,9])
        self.assertNotEqual(fixed.rig['sensor_mass'],changed.rig['sensor_mass'])
        self.assertEqual(p.replay(q,3,1,'fixed')['success'],0)
        self.assertEqual(p.replay(q,3,1,'follow')['success'],1)
