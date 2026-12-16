"""Can opposed sensing beams cancel shear coupling without reading shear?

Two rails are beside one another, loaded through a common rigid platen.
In this plane they point in opposite directions and have coincident
centres. Each clamped tab is fixed. The other ends share one translation
and rotation. Off-plane twist, screws, wiring and plate flexibility are
outside the calculation. All lengths in mm.
"""
from dataclasses import dataclass,replace
import numpy as np
from scipy.sparse.linalg import splu

from ..held import need
from .beam import SMALL,compatible
from .corotate import Model,Result


class Reduced:
    """Eliminate the free nodes with translations, sin and 1−cos as ports."""
    def __init__(self,b,n,sign):
        need(sign in (-1,1),"beam direction")
        self.sign=sign
        self.model=m=Model(replace(b,lever=0.),n)
        idx=np.unique(m.T[:,:-3].nonzero()[0])
        self.idx=idx
        F=np.zeros((m.k.shape[0],4))
        F[m.dx,0]=1.
        F[m.dy,1]=1.
        F[m.dx,2]=-m.y
        F[m.dy,2]=m.x
        F[m.dx,3]=-m.x
        F[m.dy,3]=-m.y
        self.attach=F
        self.lu=splu(m.k[idx][:,idx].tocsc())
        self.shape=F.copy()
        self.shape[idx]=-self.lu.solve((m.k@F)[idx])
        self.k=self.shape.T@(m.k@self.shape)
        self.J0=self.derivative(np.array([0.]))[0]
        self.tangent=self.J0.T@self.k@self.J0

    def transform(self,g,misfit=0.):
        x,y,a=g.T
        return np.array([self.sign*x+misfit,y,self.sign*np.sin(a),2.*np.sin(.5*a)**2])

    def derivative(self,a):
        d=np.zeros((len(a),4,3))
        d[:,0,0]=self.sign
        d[:,1,1]=1.
        d[:,2,2]=self.sign*np.cos(a)
        d[:,3,2]=np.sin(a)
        return d

    def element(self,g,free,misfit,extra=None):
        J=self.derivative(g[:,2])
        if extra is not None:
            J=np.pad(J,((0,0),(0,0),(0,g.shape[1]-3)))
            J[:,0,extra]=1.
            misfit=misfit+g[:,extra]
        displacement=self.attach@self.transform(g[:,:3],misfit)
        displacement[self.idx]=free
        internal,W=self.model.response(displacement,True)
        value=(self.shape.T@internal).T
        generalized=np.einsum("nji,nj->ni",J,value)
        H=J.transpose(0,2,1)@self.k@J
        return dict(J=J,H=H,generalized=generalized,field=displacement,
                    free=internal[self.idx],energy=W)


@dataclass
class Solution:
    ref: np.ndarray
    history: np.ndarray
    strain_energy: np.ndarray
    forces: np.ndarray
    details: list
    relief: np.ndarray


def equilibrate(parts,forces,offset=0.,height=7.,misfit=0.,limit=52,relief=None):
    forces=np.atleast_2d(np.asarray(forces,float))
    n=len(forces)
    needs=np.broadcast_to(misfit,(len(parts),n))
    q,f=forces.T
    torque=f*offset-q*height
    axial=q*offset+f*height
    loads=np.column_stack((q,f,torque))
    m=len(parts) if relief is not None else 0
    loads=np.pad(loads,((0,0),(0,m)))
    springs=np.zeros((3+m,3+m))
    extra=[3+j if m else None for j in range(len(parts))]
    if m:
        k=np.broadcast_to(relief,(m,))
        need(np.all(k>0.),"relief stiffness")
        springs[3:,3:]=np.diag(k)
    primary=springs.copy()
    rhs=loads.copy()
    for p,preset,key in zip(parts,needs,extra,strict=True):
        J=np.pad(p.J0,((0,0),(0,m)))
        if m: J[0,key]=1.
        primary+=J.T@p.k@J
        rhs-=preset[:,None]*(J.T@p.k[:,0])
    u=np.linalg.solve(primary,rhs.T).T
    free=[p.shape[p.idx]@p.transform(u[:,:3],v+u[:,key] if m else v)
          for p,v,key in zip(parts,needs,extra,strict=True)]
    history=[]
    for j in range(limit):
        data=[p.element(u,z,v,key) for p,z,v,key in zip(parts,free,needs,extra,strict=True)]
        loads[:,2]=torque*np.cos(u[:,2])-axial*np.sin(u[:,2])
        reactions=np.stack([x["generalized"] for x in data])
        r=reactions.sum(axis=0)-loads+u@springs
        k=np.sum([x["H"] for x in data],axis=0)+springs
        change=np.linalg.solve(k,r[...,None])[...,0]
        movement=np.max(abs(change))
        residual=np.max(abs(r))
        for p,z,w in zip(parts,free,data,strict=True):
            tang=np.einsum("nij,nj->in",w["J"],change)
            dz=p.lu.solve(w["free"])+p.shape[p.idx]@tang
            residual=max(residual,np.max(abs(w["free"])))
            movement=max(movement,np.max(abs(dz)))
            z-=dz
        history.append((movement,residual))
        if movement<1.e-12 and residual<1.e-6: break
        u-=change
        need(max(abs(u).flat)<2.,"platen exceeds iteration range")
    else: raise ValueError(f"unconverged platen {history[-1]}")
    energies=np.stack([x["energy"] for x in data])
    outputs=[]
    for p,a in zip(parts,data,strict=True):
        res=Result(forces,u,a["field"],np.array(history),a["energy"])
        outputs.append(p.model.profiles(res))
    stored=.5*np.sum((u@springs)*u,axis=1)
    return Solution(u[:,:3],np.array(history),energies.sum(axis=0)+stored,
                    reactions[:,:,:3],outputs,u[:,3:])


def mirrors(b=SMALL,n=6,second=None,reverse=True):
    left=compatible(b)
    right=compatible(b if second is None else second)
    return [Reduced(left,n,1),Reduced(right,n,-1 if reverse else 1)]


def outputs(parts,sol,shift=None,gain=None):
    output=[]
    for j,(p,profile) in enumerate(zip(parts,sol.details,strict=True)):
        dx=shift[j] if shift is not None else (0.,0.,0.,0.)
        da=gain[j] if gain is not None else 0.
        output.append(p.model.voltage(profile,dx,da))
    return np.stack(output)


def sweep(parts,f,bias=0.):
    q=np.tile([-.6,0.,.6],3)
    e=np.repeat([-3.,0.,3.],3)
    return equilibrate(parts,np.column_stack((q*f,np.full(len(q),f))),offset=e,misfit=bias)
