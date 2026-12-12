"""Check the eddy-current projection against analytical and dense sums."""
import numpy as np

from eddy import Loops, mutual
from magnetic import Current


def test():
    h=.2
    radius=.07
    r=.55
    f=5.
    jw=2j*np.pi*f
    # At a corner, the two half-edges give |moment|^2=h^2/2.
    # Neighbors are orthogonal, opposite corners antiparallel.
    def square(distance):
        d=np.hypot(distance,radius)
        return .2*h*h*(1/d-1/np.sqrt(d*d+2*h*h))
    source=Current(h,(6,7),[0,0])
    grid=source.plane(.3,radius)
    grid[0,1:3,2:4]=np.array([[1,1],[-1,-1]])*h/2
    grid[1,1:3,2:4]=np.array([[-1,1],[-1,1]])*h/2
    m=mutual(source,0,radius)
    assert np.isclose(m[1,2],square(.3),rtol=1e-12,atol=1e-14)
    active=np.zeros(m.shape,bool)
    active[1,2]=True
    dz,_,_,x=Loops(active,h,radius,r).solve(m,f)
    target=-(jw*square(.3))**2/(4*r+jw*square(0))
    assert np.isclose(dz,target,atol=1e-14,rtol=1e-12)
    print('PASS single closed square, analytical mutual and reflected impedance')
    active[2,2:5]=True
    active[1,4]=True
    active[-1,0]=True
    loops=Loops(active,h,radius,r)
    y,x=np.where(active)
    d2=(x[:,None]-x)**2+(y[:,None]-y)**2
    resistance=r*((d2==0)*4-(d2==1)*1)
    # Independent direct sum of the current moments of every loop.
    grid=np.zeros((len(x),2,6,7))
    for g,i,j in zip(grid,y,x):
        g[0,i:i+2,j:j+2]=np.array([[1,1],[-1,-1]])*h/2
        g[1,i:i+2,j:j+2]=np.array([[-1,1],[-1,1]])*h/2
    xy=np.indices((6,7)).reshape(2,-1)*h
    sq=np.sum((xy[:,:,None]-xy[:,None,:])**2,axis=0)
    u=grid.reshape(len(x),2,-1)
    L=np.einsum('aci,ij,bcj->ab',u,.1/np.sqrt(sq+radius**2),u)
    dz,_,_,x=loops.solve(m,f)
    exact=np.linalg.solve(resistance+jw*L,-jw*m[active])
    assert np.allclose(x,exact,rtol=1e-7,atol=1e-11)
    assert dz.real>0 and dz.imag<0
    print('PASS FFT vs direct sum and dense solve including shared edges and voids')


if __name__=='__main__':
    test()
