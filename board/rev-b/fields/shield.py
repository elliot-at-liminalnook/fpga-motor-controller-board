"""Induced currents in the filled foil, with holes and contacted pads excluded.

Attach a piecewise linear stream function to each triangulated metal patch.
Its rotated gradient is an exactly solenoidal sheet current. Each boundary
has constant stream value. This allows circulation around voids while
keeping every via and external contact current unchanged. All quantities
use mm, mΩ, nH, MHz, A.
"""
from collections import defaultdict
from dataclasses import dataclass
import math
import time

import numpy as np
from scipy import sparse
from scipy.fft import rfft2,irfft2
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import splu
from scipy.linalg import eigh

from metal import Z
from magnetics import lattice


def stream_index(mesh):
    """Fix the gauge on each outer boundary. Enclosed holes are free constants."""
    row=mesh.tri.ravel()
    col=np.roll(mesh.tri,-1,axis=1).ravel()
    n=len(mesh.pts)
    a=sparse.csr_matrix((np.ones(len(row),np.int8),(row,col)),shape=(n,n))
    assert a.data.max()==1
    edges=a-a.T
    i,j=sparse.find(edges>0)[:2]
    assert (np.bincount(i,minlength=n)==np.bincount(j,minlength=n)).all()
    count,group=connected_components(edges,directed=False)
    x,y=(mesh.pts-mesh.pts.min(axis=0)).T
    area=np.bincount(group[i],weights=x[i]*y[j]-x[j]*y[i],minlength=count)/2.
    assert abs(area.sum()-mesh.area)<max(mesh.error*1.01+1.e-6,1.e-6)
    interior=area<=0.
    idx=np.where(interior,interior.cumsum()-1,-1)
    return idx[group]


def sheet_modes(sheet,proj,proc):
    """Return the reduced gradients, moment maps and sheet resistance matrix."""
    dof=stream_index(sheet.mesh)
    n=dof.max()+1
    if not n:
        return
    area,x,y=sheet.elements()
    nodes=dof[sheet.mesh.tri.ravel()]
    keep=nodes>=0
    elements=np.flatnonzero(keep)//3
    def op(z):
        return sparse.csr_matrix((z.ravel()[keep],(elements,nodes[keep])),shape=(len(area),n))
    dx,dy=op(-y),op(x)
    mass=sparse.diags(area)
    r=(proc.rho/proc.foil)*(dx.T@mass@dx+dy.T@mass@dy)
    assert np.all(r.diagonal()>0.)
    # Every added current field is closed even in the presence of holes.
    assert np.max(abs(area@dx))<1.e-7 and np.max(abs(area@dy))<1.e-7
    g=sparse.vstack([proj@dx,proj@dy],format='csr')
    g.eliminate_zeros()
    return r,g,area,dx,dy


class Foils:
    def __init__(self):
        self.data=defaultdict(list)
        self.cross=0.

    def record(self,sheet,proj,proc):
        item=sheet_modes(sheet,proj,proc)
        if item is None:
            return
        r,g,area,dx,dy=item
        self.data[sheet.mesh.layer].append((r,g))
        # For a unit DC current and every arbitrary closed current
        # the real power cross term is zero by integration by parts.
        def test(j):
            cross=proc.rho*((area*j[:,0])@dx+(area*j[:,1])@dy)
            self.cross=max(self.cross,np.max(abs(cross)))
            assert self.cross<1.e-8,self.cross
        return test

    def assemble(self,field):
        """Stack all retained stream functions by foil in layer order."""
        layers=sorted(self.data)
        r,g=[],[]
        for layer in layers:
            pieces=self.data[layer]
            r.extend(p[0] for p in pieces)
            g.append(sparse.hstack([p[1] for p in pieces],format='csr'))
        r=sparse.block_diag(r,format='csc')
        g=sparse.block_diag(g,format='csr')
        loc=[]
        for i in layers:
            z,= [key for key in field.planes if key[0]==Z[i]]
            loc.append(z)
        return Induction(field,loc,r,g)


class Induction:
    """Open-boundary Neumann coupling of the stream functions on every foil."""
    def __init__(self,field,levels,r,g):
        self.field=field
        self.levels=levels
        self.r=r
        self.g=g
        self.gt=g.T.tocsr()
        self.r2=lattice(field.grid.shape,field.grid.pitch)
        self.shape=(len(levels),2,*field.grid.shape)
        self.size=r.shape[0]
        self.factor=splu(r,permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0.,
                         options={'SymmetricMode':True})
        self.cache={}
        for a in levels:
            for b in levels:
                self.kernel(a,b)

    def kernel(self,a,b):
        z,r=a
        y,t=b
        key=(z-y)**2+(r*r+t*t)*.5
        if key not in self.cache:
            self.cache[key]=rfft2(.1/np.sqrt(self.r2+key)).real
        return self.cache[key]

    def coupling(self,field):
        assert field.grid==self.field.grid
        kernel=[[self.kernel(z,key) for z in self.levels] for key in field.planes]
        result=np.empty((self.size,field.count))
        for k in range(field.count):
            arrays=[v[k] for v in field.planes.values()]
            result[:,k]=self.link(arrays,kernel)
        return result

    def link(self,arrays,kernels):
        a,b=self.r2.shape
        ny,nx=self.field.grid.shape
        buf=np.zeros((len(self.levels),2,a,b//2+1),complex)
        for v,group in zip(arrays,kernels):
            if np.any(v):
                j=rfft2(v,s=(a,b))
                for row,c in zip(buf,group):
                    row+=j*c
        phi=irfft2(buf,s=(a,b))
        return self.gt@phi[:,:,:ny,:nx].ravel()

    def apply(self,u):
        kernel=[[self.kernel(z,key) for z in self.levels] for key in self.levels]
        result=np.empty_like(u)
        # Transform projected loops one at a time to keep memory bounded.
        for k,v in enumerate(u.T):
            drive=(self.g@v).reshape(self.shape)
            result[:,k]=self.link(drive,kernel)
        return result

    def solve(self,d):
        return self.factor.solve(d)


def gram(x,a=None):
    y=x if a is None else a
    g=x.T@y
    return .5*(g+g.T)


def basis(system,forcing,q,rq):
    """R-orthonormalize a block twice to protect the last residuals."""
    work=forcing
    if q.size:
        for _ in range(2):
            work=work-rq@(q.T@work)
    x=system.solve(work)
    e,v=eigh(gram(work,x))
    take=e>max(e.max()*1.e-11,1.e-24)
    scale=v[:,take]/np.sqrt(e[take])
    return x@scale,work@scale


@dataclass
class Modes:
    time:np.ndarray     # nH/mΩ, equivalent to microseconds
    mutual:np.ndarray
    drop:np.ndarray
    norm:np.ndarray

    def current(self,f):
        jw=2j*np.pi*f
        return -jw*self.mutual/(1.+jw*self.time[:,None])

    def delta(self,f):
        """Return the reciprocal change in terminal Z and relative residuals."""
        jw=2j*np.pi*f
        x=self.current(f)
        add=jw*self.mutual.T@x
        # Passive shorted loops always add real power and reduce net L.
        np.testing.assert_allclose(add.real,(x.conj().T@x).real,rtol=1.e-7,atol=1.e-9)
        np.testing.assert_allclose(-add.imag/jw.imag,(x.conj().T@(self.time[:,None]*x)).real,
                                   rtol=1.e-7,atol=1.e-9)
        # Unrepresented magnetic flux measured in the inverse-R norm.
        err=(x.conj()*(self.drop@x)).sum(axis=0).real
        return add,np.sqrt(np.maximum(err,0.)/np.maximum(self.norm,1.e-24))


def reduce(system,m,steps,report=None,return_basis=False):
    """Symmetric block Krylov reduction of (R + jw L) x = -jw M.

    The resulting real modes work at all frequencies. The residual
    operator is calculated outside the reduced space, before compression.
    """
    t=time.monotonic()
    n=system.size
    q=rq=lq=np.empty((n,0))
    v=m
    power=np.diag(gram(m,system.solve(m)))
    for step in range(1,max(steps)+1):
        u,r=basis(system,v,q,rq)
        if not u.size:
            raise ArithmeticError('basis exhausted')
        v=system.apply(u)
        q=np.column_stack((q,u))
        rq=np.column_stack((rq,r))
        lq=np.column_stack((lq,v))
        if step not in steps:
            continue
        assert np.max(abs(q.T@rq-np.eye(q.shape[1])))<1.e-5
        h=gram(q,lq)
        a,b=eigh(h)
        assert min(a)>-1.e-7,min(a)
        coupling=b.T@(q.T@m)
        # All blocks except the last have been fully included. A direct
        # residual check on the original operator bounds roundoff.
        tail=v-rq@h[:,-u.shape[1]:]
        rem=b[-u.shape[1]:]
        residual=rem.T@gram(tail,system.solve(tail))@rem
        modes=Modes(a,coupling,residual,power)
        if report:
            report(step,modes,time.monotonic()-t)
    if return_basis:
        return modes,q@b
    return modes
