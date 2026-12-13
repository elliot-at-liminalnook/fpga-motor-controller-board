"""Six resistive sheets connected by plated barrels, in mV, mΩ, mm and A.

Solve the linear voltage field by the Galerkin method on each triangle.
All solder lands belonging to one specified port share a potential. Each
hole wall is equipotential around the circumference of one layer only.
"""
from dataclasses import dataclass
import math
import time

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.sparse.csgraph import connected_components

from metal import FOIL,Z,LAYERS
from mesh import Mesh,form


@dataclass(frozen=True)
class Process:
    celsius:float=100.
    foil:float=.035
    wall:float=.025

    @property
    def rho(self):
        return .0172*(1+.0039*(self.celsius-20))

    def annulus(self,d):
        # Use the smaller circumference implied by treating the nominal
        # drill as the barrel OD. No credit for solder in a power lead.
        return math.pi*self.wall*(d-self.wall)


@dataclass
class Sheet:
    mesh:Mesh
    node:np.ndarray

    def elems(self):
        return self.node[self.mesh.tri]

    def elements(self):
        return form(self.mesh.pts,self.mesh.tri)

    def links(self):
        a,x,y=self.elements()
        t=self.elems()
        for k in range(3):
            l=(k+1)%3
            take=t[:,k]!=t[:,l]
            # The three off-diagonal terms fix the diagonal because a
            # constant voltage on an element dissipates exactly zero.
            w=-a*(x[:,k]*x[:,l]+y[:,k]*y[:,l])
            yield t[take,k],t[take,l],w[take]


class Network:
    def __init__(self,m,ports,h=.2,*,tol=None,verbose=False):
        self.m=m
        self.ports=ports
        self.h=h
        self.verbose=verbose
        self.index={p:i for i,p in enumerate(ports)}
        n=len(m.barrels)
        assert len(ports)>=2 and all(ports.values())
        self.pin={p:r for r,pins in ports.items() for p in pins}
        assert len(self.pin)==sum(map(len,ports.values()))
        holes={a[3]:i for i,a in enumerate(m.barrels) if a[3]}
        self.smt=[p for p in self.pin if p not in holes and not p.startswith('@')]
        self.posts={}
        assert set(self.smt)<=set(m.pads),(m.net,set(self.smt)-set(m.pads))
        self.pads=[m.pads[p] for p in self.smt]
        self.contacts=np.array([self.index[self.pin[p]] for p in self.smt],np.int32)
        # @number/layer is useful for checking the barrel through the full
        # board, or for comparing front and rear solder contact conditions.
        array=np.full((n,len(Z)),-1,np.int32)
        for p,key in self.pin.items():
            if p in self.smt:
                continue
            if p in holes:
                i,l=holes[p],0
            else:
                i,l=map(int,p[1:].split('/'))
            assert array[i,l]<0
            array[i,l]=self.index[key]
            self.posts[p]=(i,l)
        count=len(ports)
        array[array<0]=count+np.arange((array<0).sum())
        self.bar=array
        count+=n*len(Z)-len(self.posts)
        self.sheets=[]
        self.error=0.
        self.area=0.
        self.ignored=0.
        for i,name in enumerate(LAYERS):
            tick=time.monotonic()
            grid=Mesh.build(m,i,self.pads,h,tol)
            self.error+=grid.error
            self.area+=grid.area
            self.ignored+=grid.skipped
            if not len(grid.pts):
                continue
            ids=grid.tag.copy()
            free=ids<0
            labels=np.r_[self.bar[:,i],self.contacts]
            ids[~free]=labels[ids[~free]]
            ids[free]=count+np.arange(free.sum())
            count+=free.sum()
            self.sheets.append(Sheet(grid,ids))
            if verbose:
                print(name,len(grid.pts),len(grid.tri),'vertices, faces. Seconds',round(time.monotonic()-tick,3),flush=True)
        self.size=count
        self.xy=np.array([b[:2] for b in m.barrels],float).reshape(-1,2)
        self.diam=np.array([b[2] for b in m.barrels])
        assert self.error<max(.012*self.area,.0001),(m.net,h,self.area,self.error)

    def compile(self,process=Process()):
        return Conductance(self,process)


class Conductance:
    def __init__(self,n,proc):
        tick=time.monotonic()
        self.n=n
        self.proc=proc
        self.rho=proc.rho
        self.foil=proc.foil
        self.area=proc.annulus(n.diam)
        assert self.rho>0 and self.foil>0 and np.all(self.area>0)
        self.axial=self.area[:,None]/(self.rho*np.diff(Z)[None,:])
        self.k=self.assemble()
        # Only portions that can exchange current with a terminal matter.
        cnt,lab=connected_components(self.k,directed=False)
        assert (lab[:len(n.ports)]==lab[0]).all(),('disconnected power contact',n.m.net,n.index,lab[:len(n.ports)])
        keep=lab==lab[0]
        self.unused=(~keep).sum()
        # Set port 0 to 0 mV. Omitting the row fixes the absolute potential.
        keep[0]=False
        self.free=np.flatnonzero(keep)
        mat=self.k[self.free,:][:,self.free].tocsc()
        self.factor=splu(mat,permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0.,
                         options={'SymmetricMode':True})
        if n.verbose:
            print('Solve nodes',len(self.free),'unused',self.unused,'nonzero terms',self.k.nnz,
                  'factor terms',self.factor.nnz,'seconds',round(time.monotonic()-tick,3),flush=True)

    def assemble(self):
        n=self.n
        links=[link for sheet in n.sheets for link in sheet.links()]
        links.append((n.bar[:,:-1].ravel(),n.bar[:,1:].ravel(),self.axial.ravel()*self.rho/self.foil))
        a,b,w=(np.concatenate(v) for v in zip(*links))
        cm=sparse.csr_matrix((w*(self.foil/self.rho),(a,b)),shape=(n.size,n.size))
        cm+=cm.T
        cm=sparse.diags(np.asarray(cm.sum(axis=1)).ravel())-cm
        cm.eliminate_zeros()
        return cm.tocsr()

    def solve(self,amps):
        n=self.n
        rhs=np.zeros(n.size)
        assert set(amps)<=set(n.ports),(set(amps),set(n.ports))
        for p,i in amps.items():
            rhs[n.index[p]]=i
        assert abs(rhs.sum())<1.e-8 and np.isfinite(rhs).all(),amps
        v=np.zeros(n.size)
        v[self.free]=self.factor.solve(rhs[self.free])
        residual=np.max(np.abs(self.k@v-rhs))
        if residual>1.e-7:
            # One iterative refinement for very skinny triangles.
            v[self.free]+=self.factor.solve((rhs-self.k@v)[self.free])
            residual=np.max(np.abs(self.k@v-rhs))
        assert residual<max(2.e-6,abs(rhs).max()*2.e-7),(n.m.net,residual)
        return Solution(self,v,rhs,residual)


class Solution:
    def __init__(self,mat,v,current,residual):
        self.mat=mat
        self.v=v
        self.rhs=current
        self.n=mat.n
        self.residual=residual
        self.total=current[current>0].sum()
        self.port={k:v[i] for k,i in self.n.index.items()}
        self.watts=current.dot(v)*.001
        self.barrel=-np.diff(v[self.n.bar],axis=1)*mat.axial
        self.barrel_w=self.barrel**2/mat.axial*.001

    @property
    def drop(self):
        return self.watts*1000/self.total

    @property
    def resistance(self):
        return self.drop/self.total

    def fields(self,sheet):
        """Element area and in-plane current density for this foil."""
        a,x,y=sheet.elements()
        v=self.v[sheet.elems()]
        v-=v[:,0:1].copy()
        return a,-np.stack(((x*v).sum(1),(y*v).sum(1)),axis=1)/self.mat.rho

    def reactions(self,sheet,j):
        """Net amperes entering the sheet at each vertex before grouping."""
        a,gx,gy=sheet.elements()
        charge=-(self.mat.foil*a[:,None])*(j[:,:1]*gx+j[:,1:]*gy)
        return np.bincount(sheet.mesh.tri.ravel(),weights=charge.ravel(),
                           minlength=len(sheet.mesh.tag))

    def summary(self):
        """Integrate losses independently. Recover each pin's net reaction."""
        n=self.n
        watts=np.zeros(6)
        pin={p:0. for p in n.pin}
        maxj=0.
        for p,(r,l) in n.posts.items():
            if l<5:
                pin[p]+=self.barrel[r,l]
            if l:
                pin[p]-=self.barrel[r,l-1]
        for sheet in n.sheets:
            m=sheet.mesh
            i=m.layer
            a,j=self.fields(sheet)
            j2=np.einsum('ij,ij->i',j,j)
            watts[i]=np.dot(j2,a)*self.mat.foil*self.mat.rho*.001
            maxj=max(maxj,float(np.sqrt(j2.max())))
            # Recover the unconstrained current of each contact by
            # summing the reactions of its triangle vertices.
            react=self.reactions(sheet,j)
            ix=m.tag>=0
            flow=np.bincount(m.tag[ix],weights=react[ix],minlength=len(n.bar)+len(n.smt))
            if i==0:
                for p,q in zip(n.smt,flow[len(n.bar):]):
                    pin[p]+=q
            for p,(r,l) in n.posts.items():
                if i==l:
                    pin[p]+=flow[r]
        for name,parts in n.ports.items():
            assert math.isclose(sum(pin[p] for p in parts),self.rhs[n.index[name]],
                                abs_tol=2.e-5,rel_tol=2.e-7),(name,self.rhs[n.index[name]],pin)
        integrated=watts.sum()+self.barrel_w.sum()
        assert math.isclose(integrated,self.watts,rel_tol=2.e-7,abs_tol=1.e-9),(integrated,self.watts)
        return dict(sheet_W=watts,pin_A=pin,face_peak_Amm2=maxj,
                    energy_error_W=float(abs(integrated-self.watts)))
