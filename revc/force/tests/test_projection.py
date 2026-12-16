"""A separate equilibrium calculation uses horizontal and vertical loads."""
from itertools import combinations
import unittest
import numpy as np

from .. import GF
from ..projection import Geometry,best,local,finger,parallel,projection_uncertainty


def vertices(shape,weight,goal=4.,horizontal=0.,moment=0.):
    # Unknowns are rightward X, upward Y on each contact and maximum
    # error E. Intersect each pair of remaining planes with equilibrium.
    x,y=shape.left
    w,h=shape.right
    equals=np.array([[1.,0.,1.,0.,0.],[0.,1.,0.,1.,0.],[-y,x,-h,w,0.]])
    u,v,p,q,e=np.eye(5)
    limits=[]
    for a,b,angle,coeff in ((u,v,shape.a,shape.mu_a),(-p,q,shape.b,shape.mu_b)):
        theta=np.deg2rad(angle)
        n=np.cos(theta)*a+np.sin(theta)*b
        t=np.cos(theta)*b-np.sin(theta)*a
        limits.extend([(n-e,goal),(-n-e,-goal),(a,shape.drive_limit),(-a,0.),
                       (-n,0.),(t-coeff*n,0.),(-t-coeff*n,0.)])
    M,d=map(np.array,zip(*limits))
    errors=[]
    for i,j in combinations(range(len(limits)),2):
        A=np.vstack([equals,M[[i,j]]])
        if abs(np.linalg.det(A))<1.e-11: continue
        sol=np.linalg.solve(A,[horizontal,weight,moment,d[i],d[j]])
        if max(M@sol-d)<1.e-9: errors.append(sol[4])
    return min(errors) if errors else None


class Projection(unittest.TestCase):
    def test_two_bases_agree(self):
        rng=np.random.default_rng(44035)
        for _ in range(24):
            shape=Geometry(*rng.uniform(-30.,30.,2),left=(-.02,rng.uniform(-.01,.01)),
               right=(.015,rng.uniform(-.01,.01)),mu_a=rng.uniform(.2,.88),mu_b=.5)
            task=dict(weight=rng.uniform(1.,8.),horizontal=rng.uniform(-1.,1.),
                      moment=rng.uniform(-.02,.02))
            expected=vertices(shape,**task)
            got=best(shape,**task)
            if expected is None: self.assertIsNone(got)
            else: self.assertAlmostEqual(max(abs(got[::2]-4.)),expected,places=9)

    def test_gravity_cannot_be_shared_equally_on_a_tilt(self):
        g=parallel(230.,1.)
        self.assertAlmostEqual(g["optimum_gf"],2.00702674,places=6)
        self.assertAlmostEqual(g["lower_gf"],g["optimum_gf"],places=8)
        # Contact locations and shear sharing can change, but projection
        # of total force on the common normal is fixed.
        for left,right in ((0.,0.),(-.003,.008),(.002,-.005)):
            q=Geometry(1.,-1.,(-.012,left),(.017,right),.95,.95)
            z=best(q,230.*GF)
            self.assertAlmostEqual((z[0]-z[2])/GF,2.*g["lower_gf"],places=6)
            assisted=best(q,230.*GF,horizontal=-230.*GF*np.tan(np.deg2rad(1.)))
            np.testing.assert_allclose(assisted[::2],[4.,4.],atol=1.e-9,rtol=0.)

    def test_limits_and_symmetry(self):
        g=parallel(230.,15.)
        self.assertGreater(g["optimum_gf"],2.*g["lower_gf"])
        self.assertIsNone(best(Geometry(mu_a=.1,mu_b=.1),230.*GF))
        self.assertAlmostEqual(parallel(100.,0.)["optimum_gf"],0.,places=8)
        g=best(Geometry(4.,4.),200.*GF)
        np.testing.assert_allclose(g[::2],[4.,4.],atol=1.e-9,rtol=0.)
        z=best(Geometry(-4.,-4.),200.*GF)
        self.assertGreater(finger(*z[:2],-4.)[0],finger(*g[:2],4.)[0])

    def test_tilt_is_hidden_even_with_exact_force_vectors(self):
        v=230.*GF/2.
        a,b=local(4.,v,1.)
        c,d=local(4.,v,-1.)
        self.assertLess(max(abs(b/a),abs(d/c)),.55)
        for n,t,k in ((a,b,1.),(c,d,-1.)):
            np.testing.assert_allclose(finger(n,t,k),[4.,v],atol=1.e-12,rtol=0.)
            self.assertAlmostEqual((local(4.+GF,v,k)[0]-n)/GF,np.cos(np.deg2rad(k)))
        self.assertGreater((a-c)/GF,4.)
        self.assertAlmostEqual(projection_uncertainty(4.,v,1.),4.-c)
