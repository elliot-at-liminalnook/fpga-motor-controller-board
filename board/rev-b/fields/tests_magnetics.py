"""Independent checks of the closed-current energy integral."""
import math
import unittest
import numpy as np
from scipy.integrate import dblquad
from scipy.spatial.distance import cdist

from magnetics import parallel,Windings
from mapping import Grid


def line(length,r):
    return 2.*(length*math.asinh(length/r)+r-math.hypot(length,r))


def rectangle(x,y,r):
    return .2*(line(x,r)-line(x,math.hypot(y,r))+line(y,r)-line(y,math.hypot(x,r)))


def direct(planes):
    n=len(planes[0][-1])
    val=np.zeros((n,n))
    for x,z,r,p in planes:
        for y,h,q,u in planes:
            g=(cdist(x,y,'sqeuclidean')+(z-h)**2+(r*r+q*q)*.5)**-.5
            for j in range(2):
                val+=p[:,j]@g@u[:,j].T
    return .1*val


class Magnetic(unittest.TestCase):
    def test_signed_post_pair(self):
        for a,b,c,d,r in [(1.,3.,-1.,.5,.16),(6.,1.,3.,2.,.22),(1.,0.,.5,1.,.4)]:
            q,err=dblquad(lambda x,y:1/math.hypot(x-y,r),a,b,c,d)
            self.assertLess(err,2.e-7)
            self.assertAlmostEqual(q,parallel(a,b,c,d,r),places=10)

    def test_direct_against_fft(self):
        rng=np.random.default_rng(2851)
        for shape in ((8,6),(7,10),(6,7)):
            f=Windings(Grid(0,0,*shape,.5),3)
            parts=[]
            for z,r in [(0.,.16),(.23,.055),(.75,.21)]:
                v=f.plane(z,r)
                v[:]=rng.normal(size=v.shape)
                v[int(z!=0)]=0.
                y,x=np.indices(v.shape[-2:])
                parts.append((.5*np.column_stack((x.ravel(),y.ravel())),z,r,v.reshape(3,2,-1)))
            np.testing.assert_allclose(f.horizontal_nH(),direct(parts),rtol=5.e-12,atol=1.e-10)

    def test_reversal(self):
        f=Windings(Grid(0,0,12.,9.,.125),2)
        f.vertical([[1.,2.],[10.,2.]],0.,1.,[[1.,-1.],[-1.,1.]],.3)
        self.assertGreater(f.vertical_nH()[0,0],.4)
        f.segments([1.,2.],[10.,2.],[1.,-1.],1.,.3)
        with self.assertRaisesRegex(ArithmeticError,'open current'):
            f.matrices()
        f.segments([10.,2.],[1.,2.],[1.,-1.],0.,.3)
        m=sum(f.matrices())
        np.testing.assert_allclose(m,m[0,0]*np.array([[1,-1],[-1,1]]),atol=1.e-10)
        self.assertAlmostEqual(m[0,0]/rectangle(9.,1.,.3),1.,delta=.025)

    def test_flat_rectangle(self):
        xy=np.array([[1.7,1.8],[18.7,1.8],[18.7,14.8],[1.7,14.8]])
        r=.41
        ref=rectangle(17.,13.,r)
        error=[]
        for h in (.25,.125,.0625):
            f=Windings(Grid(0,0,21.,17.,h),1)
            f.segments(xy,np.roll(xy,-1,axis=0),np.ones(4),0.,r)
            m=sum(f.matrices())[0,0]
            error.append(abs(m/ref-1.))
        self.assertLess(error[-1],.002)
        self.assertLess(error[-1],error[0]*.2)


if __name__=='__main__':
    unittest.main()
