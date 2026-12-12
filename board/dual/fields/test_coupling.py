"""Analytical and reciprocity checks on signed magnetic transfer."""
import numpy as np
from test_magnetic import rectangle
from coupling import Current, mutual, project, pickups


def loop(h,z,sign=1.,side=False):
    a=Current(h,(int(10/h),int(14/h)),(-1.1,-1.2))
    corners=np.array([[0,0],[10,0],[10,6],[0,6]])
    if side:
        for x,y in corners:
            a.post((x,y),z,z+.7,sign,.12)
            a.post((x,y),z+.7,z,sign,.12)
    for l,r in zip(corners,np.roll(corners,-1,axis=0)):
        a.segment(l,r,sign,z,.12)
    return a


def test():
    exact=rectangle(10,6,np.hypot(1.5,.12))
    errors=[]
    for h in (.4,.2,.1):
        a=loop(h,0,side=True)
        b=project(loop(.05,1.5),h)
        # Sum the flux in every elementary loop tiling the source.
        # Interior edges cancel. Compare explicitly represented boundary.
        origin=np.array([.03,-.11])
        shape=(round(6/h),round(10/h))
        linkage=pickups(b,shape,origin,0,.12)
        source=Current(h,(shape[0]+1,shape[1]+1),origin)
        arr=source.plane(0,.12)
        arr[0,0,:-1]+=h/2
        arr[0,0,1:]+=h/2
        arr[0,-1,:]=-arr[0,0,:]
        arr[1,:-1,-1]+=h/2
        arr[1,1:,-1]+=h/2
        arr[1,:,0]=-arr[1,:,-1]
        assert abs(linkage.sum()-mutual(source,b))<1e-9
        m=mutual(a,b)
        errors.append(abs(m/exact-1))
        assert abs(m-mutual(b,a))<1e-9
        assert abs(m+mutual(a,project(loop(.05,1.5,-1),h)))<1e-9
        assert abs(mutual(a,a)-sum(a.inductance()))<1e-9
    print('Coaxial rectangles',exact,'nH, relative errors',errors)
    assert errors[-1]<.001 and errors[-1]<errors[0]
    # Parallel vertical sheets are represented by discrete posts.
    # Use an actual closed upright loop so their transfer is nonzero.
    a=Current(.1,(25,150),(-2.,-1.))
    a.post((0,0),0,6,1,.12)
    a.segment((0,0),(10,0),1,6,.12)
    a.post((10,0),6,0,1,.12)
    a.segment((10,0),(0,0),1,0,.12)
    b=Current(.1,(25,150),(-2.,.5))
    b.xy=a.xy
    b.z=[[x,y+1.5,*rest] for x,y,*rest in a.z]
    assert abs(mutual(a,b)/exact-1)<.001
    print('PASS horizontal and vertical loops, sign, reciprocity, self energy')


if __name__=='__main__':
    test()
