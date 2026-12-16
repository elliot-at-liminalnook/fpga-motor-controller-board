"""Polynomial reproduction, total forces, four reflection classes and post."""
import unittest
import numpy as np

from ...held import Mismatch
from ..hub import Cell,beam,average
from ..hub_solid import solve,interpolate,SITES,operator,integrate
from ..hub_read import roots,SELECT,pattern,fit
from ..radial import SKEW
from ..hub_warp import Moving,rotations,piola
from .. import GF


class Solid(unittest.TestCase):
    def test_kinematics(self):
        np.testing.assert_allclose(np.array([interpolate(r)[0] for r in SITES]),np.eye(20))
        h=np.array([.5,.75,.25])
        for q in np.random.default_rng(43).uniform(-1.,1.,(14,3)):
            n,d=interpolate(q)
            np.testing.assert_allclose(n@SITES,q,atol=2.e-14)
            np.testing.assert_allclose(d.T@SITES,np.eye(3),atol=2.e-14)
            np.testing.assert_allclose(n@(SITES**2),q**2,atol=2.e-14)
            np.testing.assert_allclose(d.T@(SITES**2),np.diag(2.*q),atol=2.e-14)
            strain=operator(q,h)
            field=SITES*.5*h
            np.testing.assert_allclose(strain@field.ravel(),[1.,1.,1.,0.,0.,0.],atol=1.e-13)
            np.testing.assert_allclose(strain@np.cross(field,[1.,2.,3.]).ravel(),0.,atol=1.e-13)
        K,m,C=integrate(SELECT,h)
        modes=np.linalg.eigvalsh(K)
        self.assertEqual(sum(modes<1.e-7),6)
        self.assertGreater(min(modes),-1.e-8)
        self.assertAlmostEqual(sum(m),np.prod(h))

    def test_reflection(self):
        for mount in (True,False):
            x=solve(SELECT,1,1,mount)
            y=solve(SELECT,1,1,mount,mirror=True)
            np.testing.assert_allclose(x.result,y.result,rtol=1.e-9,atol=1.e-11)
            g=average(y.gauge())["roots"]
            jump=g[y.labels.index("edge")]/g[0]-1.
            if mount: self.assertLess(abs(jump),1.e-9)
            else: self.assertGreater(abs(jump),.002)
            self.assertTrue(.315<g[-1]/g[0]/GF<.34)
            self.assertLess(abs(1./y.works[0,0]/beam(SELECT)["stiffness"]-1.),.04)
        with self.assertRaisesRegex(Mismatch,"asymmetric"):
            solve(SELECT,1,1,True,SKEW,mirror=True)

    def test_registration(self):
        q=solve(SELECT,1,1,True,SKEW)
        # All endpoints must remain on their original element.
        d=np.random.default_rng(53).uniform(-.08,.08,(4,2))
        a=q.gauge(d[:,None,:])[:,0,:,:]
        np.testing.assert_allclose(roots(q)(d),a,rtol=1.e-9,atol=1.e-15)

    def test_independent_rigid_moment(self):
        s=solve(SELECT,1,1,True)
        g=Moving(n=1,layers=1)
        x,y,a,b,f=np.array([[2.,-1.3,.22,-.43,4.],[-.3,1.,-.1,.5,6.]]).T
        p=np.column_stack((x,y,np.full_like(x,3.)))
        z=np.column_stack((a,b,-np.ones_like(x)))*f[:,None]
        direct,_=g.run(p,z,True)
        q=pattern(s,x,y,a,b,f,"post")
        np.testing.assert_allclose(s.result@q.T,direct,rtol=2.e-9,atol=1.e-12)
        np.testing.assert_allclose(s.gauge()[:,0]@q.T,g.grids(direct,True),
                                   rtol=1.e-9,atol=1.e-12)

    def test_rotation_and_stress(self):
        q=np.array([[.12,.32,-.06],[0.,-.251,.41]])
        R,J=rotations(q)
        np.testing.assert_allclose(R@R.swapaxes(1,2),np.tile(np.eye(3),(2,1,1)),atol=1.e-14)
        for k in range(3):
            e=np.eye(3)[k]*.00001
            num=(rotations(q+e)[0]-rotations(q-e)[0])/.00002
            np.testing.assert_allclose(J[:,k],num,atol=1.e-9)
        np.testing.assert_allclose(piola(SELECT,R-np.eye(3)),0.,atol=1.e-9)
