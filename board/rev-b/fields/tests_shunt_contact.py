"""Independent analytic checks on the shunt-contact model."""
import unittest
from dataclasses import replace
import numpy as np
import shapely as sh
from scipy import sparse

from shunt_contact import Case,Patches,loaded,coupon,split_patch
from mesh import Mesh,form


def strip(n,L=.6,W=3.05,r=.50,a=.0132):
    """1D ladder with half the contact area at each end of the grid."""
    p=sparse.diags([-1.,1.],[0,1],shape=(n,n+1))
    k=(p.T@p)*(n*W/(r*L))
    b=np.ones(n+1)*L*W/n
    b[[0,-1]]*=.5
    excitation=np.zeros((n+1,1))
    excitation[0,0]=1.
    v,q,total,_=loaded(k,b,a,excitation)
    if not 0.<q[0]<total[0] or abs(v[0,0]-total[0])>1.e-9:
        raise ValueError('Power balance')
    return np.max(np.abs(v[[0,-1],0]/coupon(L,W,r,a)-1))


class Joint(unittest.TestCase):
    def test_ladder(self):
        coarse=strip(40)
        fine=strip(80)
        self.assertLess(fine,coarse*.26)
        self.assertLess(strip(400),.00005)
        with self.assertRaises(ValueError):
            coupon(.6,0.,1.,.013)

    def test_integral_of_linear_voltage(self):
        p=np.array([[0.,0.],[1.,0.],[1.,1.],[0.,1.]])
        tri=np.array([[0,1,2],[0,2,3]])
        box=sh.box(.11,.31,.71,.81)
        q=Patches(p,tri,np.arange(4),box,4)
        w=q.weights(box)
        self.assertAlmostEqual(w.sum(),.30)
        self.assertAlmostEqual(w@(1.+2.*p[:,0]-p[:,1]),.30*(1.+2.*.41-.56))
        with self.assertRaises(ValueError):
            q.weights(sh.box(.1,.1,1.01,.4))

    def test_uniform_area(self):
        b=np.array([.35,.35])
        k=sparse.csr_matrix([[1.,-1.],[-1.,1.]])
        # 0.01 mΩ mm² over 0.7 mm² with uniform current density.
        v,w,total,_=loaded(k,b,.01,np.full((2,1),.5))
        np.testing.assert_allclose(v,.01/.70)
        np.testing.assert_allclose(w,total)
        with self.assertRaises(ValueError):
            loaded(k,b*0.,.01,np.full((2,1),.5))
        with self.assertRaises(ValueError):
            loaded(k,b,.01,np.ones((2,1)))

    def test_conforming_subdivision(self):
        # Two adjacent unit squares. The contact on the left is at known
        # potential. One new node lies on it, other new nodes are free.
        p=np.array([[0.,0.],[1.,0.],[2.,0.],[0.,1.],[1.,1.],[2.,1.]])
        tri=np.array([[0,1,4],[0,4,3],[1,2,5],[1,5,4]])
        m=Mesh(0,p,tri,np.array([27,-1,-1,27,-1,-1]),2.,0.,0.,1.)
        a,j,n=split_patch(m,np.array([0,1,2,0,3,4]),5,(.01,.01,.9,.9))
        self.assertEqual(len(a.tri),13)
        self.assertEqual(n,10)
        self.assertAlmostEqual(form(a.pts,a.tri)[0].sum(),2.)
        self.assertEqual(set(j),set(range(n)))
        self.assertTrue(np.array_equal(j==0,a.pts[:,0]==0.))
        # Every interior edge occurs twice. Every exposed edge must lie
        # on the perimeter. A single unsplit edge in a neighbor fails.
        edges=np.concatenate([np.sort(a.tri[:,[k,k-1]],axis=1) for k in range(3)])
        boundary,count=np.unique(edges,axis=0,return_counts=True)
        self.assertLessEqual(count.max(),2)
        mid=a.pts[boundary[count==1]].mean(axis=1)
        self.assertTrue(np.all((mid[:,0]==0.)|(mid[:,0]==2.)|(mid[:,1]==0.)|(mid[:,1]==1.)))
        with self.assertRaises(ValueError):
            split_patch(m,np.arange(6),6,(0.,0.,.2,.2))

    def test_mirror(self):
        ref=Case('normal')
        for side in (-1,1):
            a=ref.surface(0.,0.,side)
            small=replace(ref,remove='inner').surface(0.,0.,side)
            self.assertAlmostEqual(a.area,3.05*.60)
            self.assertAlmostEqual(2*small.area,a.area)
            self.assertAlmostEqual(side*(small.centroid.x-a.centroid.x),.15)
            self.assertAlmostEqual(replace(ref,shift=.1).surface(0.,0.,side).centroid.x-a.centroid.x,.1)
        with self.assertRaises(ValueError):
            replace(ref,width=4.).surface(0.,0.,1)


if __name__=='__main__':
    unittest.main()
