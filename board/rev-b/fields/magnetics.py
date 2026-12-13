"""Open-boundary magnetic energy of closed current paths in air.

Positions in mm, distributed moments in A mm. Columns represent distinct
1 A circuits. The quadratic form is in nH. No skin effect or eddy currents
are implied by evaluating the Neumann integral on a given distribution.
"""
from collections import OrderedDict
from dataclasses import dataclass
import math
import numpy as np
from scipy.fft import next_fast_len,rfft2
from scipy.spatial.distance import cdist

from mapping import Grid


def parallel(a,b,c,d,r):
    """Double integral dz dz' / sqrt((z-z')²+r²), signed."""
    def twice(t):
        return t*np.arcsinh(t/r)-np.hypot(t,r)
    return twice(b-c)-twice(a-c)-twice(b-d)+twice(a-d)


def lattice(shape,h):
    """Distances for an aperiodic sum via a zero-padded circular convolution."""
    ny,nx=[next_fast_len(2*x-1,real=True) for x in shape]
    def d2(n):
        x=np.arange(n,dtype=float)
        return (h*np.minimum(x,n-x))**2
    return d2(ny)[:,None]+d2(nx)[None,:]


def spectrum(r2,z,a):
    # Soften coplanar self-terms using a conductor radius in mm.
    # An equal-area sheet tile has ~2.973/h for the average inverse
    # separation within the tile. Component current uses a fixed radius.
    kernel=(r2+z*z+a*a)**-.5
    weights=rfft2(kernel).real/r2.size
    weights[:,1:]*=2.
    if not r2.shape[1]%2:
        weights[:,-1]*=.5
    return weights


@dataclass
class Windings:
    grid:Grid
    count:int

    def __post_init__(self):
        self.planes=OrderedDict()
        self.posts=[]
        self.origin=np.array([self.grid.left,self.grid.top])+self.grid.pitch/2

    def plane(self,z,radius):
        tag=(float(z),float(radius))
        if tag not in self.planes:
            assert radius>0
            self.planes[tag]=np.zeros((self.count,2,*self.grid.shape))
        return self.planes[tag]

    def vertical(self,xy,start,stop,amps,radius):
        """One or many parallel conductors with scalar common height limits."""
        v=np.array(amps,dtype=float).reshape(-1,self.count)
        nodes=np.array(xy,dtype=float).reshape(-1,2)
        assert len(v)==len(nodes)
        rows=np.column_stack((nodes,np.broadcast_to(start,len(v)),np.broadcast_to(stop,len(v)),
                              np.broadcast_to(radius,len(v)),v))
        rows=rows[np.max(abs(v),axis=1)>1.e-13]
        if len(rows):
            assert min(rows[:,4])>0
            self.posts.append(rows)

    def segments(self,a,b,amps,z,radius):
        """Moment deposition with a four-point stencil along each axis.

        Linear interpolation broadens an isolated lead by a large fraction
        of its effective radius. Cubic Lagrange weights preserve first,
        second and third spatial moments. Keep a two-cell border.
        """
        a,b=np.array(a,dtype=float).reshape(-1,2),np.array(b,dtype=float).reshape(-1,2)
        currents=np.array(amps,dtype=float).reshape(-1,self.count)
        assert len(a)==len(b)==len(currents)
        ds=b-a
        n=np.maximum(1,np.ceil(np.linalg.norm(ds,axis=1)*2/self.grid.pitch).astype(int))
        which=np.repeat(np.arange(len(n)),n)
        if not len(which):
            return
        fractions=1.+(np.arange(len(which))+.5-n.cumsum()[which])/n[which]
        p=(a[which]+fractions[:,None]*ds[which]-self.origin)/self.grid.pitch
        ny,nx=self.grid.shape
        idx=np.floor(p).astype(int)
        assert np.all(idx>=1) and (idx<[nx-2,ny-2]).all(),(p.min(0),p.max(0),self.grid.shape)
        dx,dy=(p-idx).T
        entries=currents[:,:,None]*ds[:,None,:]/n[:,None,None]
        data=self.plane(z,radius).reshape(self.count*2,-1)
        base=idx[:,0]+nx*idx[:,1]
        def weights(u):
            return (-u*(u-1)*(u-2)/6.,(u+1)*(u-1)*(u-2)*.5,
                    -(u+1)*u*(u-2)*.5,(u+1)*u*(u-1)/6.)
        for i,wx in enumerate(weights(dx),-1):
            for j,wy in enumerate(weights(dy),-1):
                loc,weight=base+i+nx*j,wx*wy
                for k,v in enumerate(entries.reshape(len(n),-1).T):
                    if np.any(v):
                        np.add.at(data[k],loc,weight*v[which])

    def net(self):
        """Every vector sum ∮I dl vanishes for a closed circuit."""
        r=np.zeros((self.count,3))
        for p in self.planes.values():
            r[:,:2]+=p.sum(axis=(2,3))
        for rows in self.posts:
            r[:,2]+=(rows[:,3]-rows[:,2])@rows[:,5:]
        return r

    def vertical_nH(self):
        m=np.zeros((self.count,self.count))
        if self.posts:
            posts=np.vstack(self.posts)
            for i in range(0,len(posts),128):
                group=posts[i:i+128]
                r2=cdist(group[:,:2],posts[:,:2],'sqeuclidean')
                r2+=.5*(group[:,4:5]**2+posts[:,4]**2)
                k=parallel(group[:,2:3],group[:,3:4],posts[:,2],posts[:,3],np.sqrt(r2))
                m+=group[:,5:].T@(k@posts[:,5:])
        return .1*m

    def horizontal_nH(self):
        r2=lattice(self.grid.shape,self.grid.pitch)
        group=[]
        for (z,r),p in self.planes.items():
            active=np.flatnonzero(np.any(p,axis=(1,2,3)))
            if len(active):
                group.append((z,r,active,rfft2(p[active],s=r2.shape).reshape(len(active),-1)))
        m=np.zeros((self.count,self.count))
        for i,(z,r,idx,v) in enumerate(group):
            for j,(y,q,other,w) in enumerate(group[:i+1]):
                k=spectrum(r2,y-z,math.hypot(r,q)/math.sqrt(2.))
                # Distinct horizontal components have zero dot product.
                term=(v*np.tile(k.ravel(),2))@w.conj().T
                m[np.ix_(idx,other)]+=term.real
                if i!=j:
                    m[np.ix_(other,idx)]+=term.real.T
        return .1*m

    def matrices(self,tolerance=1.e-5):
        residual=np.max(abs(self.net()))
        if residual>tolerance:
            raise ArithmeticError(f'open current path, residual {residual:g} A mm')
        h,v=self.horizontal_nH(),self.vertical_nH()
        for part in (h,v,h+v):
            assert np.allclose(part,part.T,rtol=1.e-9,atol=1.e-10)
            assert np.linalg.eigvalsh(part).min()>-1.e-7,np.linalg.eigvalsh(part)
        return h,v
