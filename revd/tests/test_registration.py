import unittest
import numpy as np
from revd import registration as r


class PassiveTurn(unittest.TestCase):
    def test_symmetry(self):
        a=r.observations('usual',32,541236)
        ordinary=r.wires(a,'correct')
        l=r.discriminate(*ordinary)[0]
        m=r.discriminate(*r.wires(a,'both'))[0]
        np.testing.assert_array_equal(l,m)
        np.testing.assert_array_equal(l,-r.discriminate(*r.wires(a,'reversed'))[0])
        self.assertGreater(l.sum(),24)
        self.assertFalse(r.indexed(519,32,'both').any())
        self.assertTrue(r.indexed(519,32,'both',mirror=True).any())
        self.assertFalse(r.indexed(519,32,'correct',silent=True).any())

    def test_identity(self):
        # Perfectly aligned channels with arbitrary unmodeled static offsets.
        g=np.random.default_rng(8359)
        a=g.normal(0.,.7,(30,200,4))
        b=g.normal(0.,.7,(30,200,4))
        y=(1.-r.INDEX)*a+r.INDEX*b+g.normal(0.,1.,(30,1,4))
        estimated,v=r.locations(y,a,b)
        self.assertTrue(v.all())
        np.testing.assert_allclose(estimated,np.broadcast_to(r.INDEX,estimated.shape),atol=1.e-12)
        self.assertFalse(r.locations(y,a,a)[1].any())
        self.assertFalse(r.discriminate(y,a,a)[0].any())

    def test_spatial(self):
        x=np.linspace(0.,.43,20)[None]
        a=np.array([[0.,0.,1.]])
        p=r.R.PLACES[[2,3,6,7,8,9]][None]
        v=r.inertial(x,.9,.29,p,a,np.array([[.5,0.,0.]]))
        pred=(v[:,:,:1]*(1-r.INDEX[:,None])+v[:,:,1:2]*r.INDEX[:,None])
        np.testing.assert_allclose(pred,v[:,:,2:],atol=1.e-12)
