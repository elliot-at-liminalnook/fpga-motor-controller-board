"""Independent positions, rolling dynamics and sensor-only channels."""
import unittest
import numpy as np
from revd import rail as r


class Motion(unittest.TestCase):
    def test_spatial(self):
        g=np.random.default_rng(75)
        a=r.G.normalized(g.normal(size=3))
        f=r.acceleration(g.normal(size=(4,3)),a,g.normal(size=4),g.normal(size=4),r.PLACES)
        for j in range(4):
            est=sum(w*f[:,i] for i,w in r.weights('paired',j))
            np.testing.assert_allclose(f[:,6+j],est,atol=1.e-12)

    def test_direction(self):
        dt=2.e-5
        t=np.arange(0.,.6,dt)
        a=r.G.normalized(np.array([.17,.93,-.56]))
        h,w,b=r.rotate(t,np.zeros(3),a,.29)
        x=np.clip((t-.115)/.29,0.,1.)
        pos=.84*(6.*x**5-15.*x**4+10.*x**3)
        q=r.Rotation.from_rotvec(pos[:,None]*a)
        raw=np.diff(q.apply(r.PLACES[3]),n=2,axis=0)/(dt*dt)
        ground=q[1:-1].inv().apply(raw)/r.G0
        pred=r.acceleration(h,a,w,b,r.PLACES)[1:-1,3]
        np.testing.assert_allclose(ground[::84],pred[::84],atol=1.e-5)

    def test_alignment(self):
        g=np.random.default_rng(992)
        q=r.Rotation.random(2,random_state=g).as_matrix()
        bias=g.uniform(-.10,.10,(2,3))
        a=np.einsum('ij,kjt->ikt',r.G.POSES,q)+bias
        coeff=g.normal(size=(3,4))
        params,ok=r.learn(a,r.G.POSES@coeff+.513)
        self.assertTrue(ok.all())
        v=np.array([.13,.7,-.3])
        values=v@q+bias
        for i in range(2):
            np.testing.assert_allclose(np.r_[1.,values[i]]@params[i],.513+v@coeff)

    def test_no_motion_leakage(self):
        p,s=r.P.C.unit(r.SEED,1)
        x,a,_,_=r.inputs(p,1,1,'paired')
        y,b,_,_=r.inputs(p,1,1,'flex')
        np.testing.assert_array_equal(a[:,9],b[:,9])
        self.assertGreater(max(abs(a[:,6]-b[:,6])),2.)
        y,c,_,_=r.inputs(p,1,1,'wrist')
        np.testing.assert_array_equal(a[:,6],c[:,6])
        self.assertFalse(np.array_equal(c[:,9],b[:,9]))
