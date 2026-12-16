"""Independent plane-stress elasticity check on the illustrative bridge.

Use bilinear four-node elements and full 2×2 Gauss integration.
Rigid tabs impose a common end displacement and rotation. Read strain
from actual displacements averaged under the prospective active grids.
Units match beam.py. No third-party mesh or solver is bundled here.
"""
from dataclasses import dataclass
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu

from ..held import need
from .beam import Transfer


@dataclass
class Mesh:
    xy: np.ndarray
    elements: np.ndarray
    ends: np.ndarray
    outside: np.ndarray


def grid(b,n,flat=None):
    """Refine near round ends and the transition to a flat slot."""
    need(isinstance(n,int) and n>=2,"beam mesh resolution")
    if flat is None:
        h=b.pitch/2.
        s=np.sqrt(b.r**2-b.halfslot**2)
        a=np.linspace(0.,h-s,5*n+1)
        v=np.linspace(-np.arcsin(s/b.r),np.pi/2.,9*n+1)
        x=np.r_[a,h+b.r*np.sin(v[1:])]
    else:
        need(0.<flat<b.depth/2.,"constant opening")
        x=np.linspace(0.,b.half,14*n+1)
    x=np.r_[-x[:0:-1],x]
    aperture=b.aperture(x) if flat is None else np.full(len(x),flat)
    up=np.linspace(aperture,np.full(len(x),.5*b.depth),n+1,axis=1)
    y=np.stack((up,-up[:,::-1]))
    xx=np.broadcast_to(x[None,:,None],y.shape)
    xy=np.column_stack((xx.ravel(),y.ravel()))
    q=np.arange(y.size).reshape(y.shape)
    elem=np.stack([q[:,:-1,:-1],q[:,1:,:-1],q[:,1:,1:],q[:,:-1,1:]],axis=-1)
    return Mesh(xy,elem.reshape(-1,4),q[:,[0,-1]],np.stack((q[0,:,-1],q[1,:,0])))


def tangents(b,mesh):
    """Integrate the plane stress constitutive law on each quadrilateral."""
    nodes=mesh.xy[mesh.elements]
    corner=np.array([[-1.,-1.],[1.,-1.],[1.,1.],[-1.,1.]])
    scale=b.E/(1.-b.nu*b.nu)
    C=scale*np.array([[1.,b.nu,0.],[b.nu,1.,0.],[0.,0.,(1.-b.nu)/2.]])
    k=np.zeros((len(nodes),8,8))
    for r,s in corner/np.sqrt(3.):
        d=corner*(1.+corner[:,::-1]*np.array([s,r]))*.25
        J=d.T@nodes
        det=np.linalg.det(J)
        need(np.all(det>0.),"inverted beam element")
        deriv=np.linalg.inv(J)@d.T
        B=np.zeros((len(nodes),3,8))
        B[:,0,::2]=B[:,2,1::2]=deriv[:,0]
        B[:,1,1::2]=B[:,2,::2]=deriv[:,1]
        k+=(B.transpose(0,2,1)@C@B)*(det*b.width)[:,None,None]
    return k


def matrix(b,mesh):
    elem=mesh.elements
    dof=(2*elem[:,:,None]+np.arange(2)).reshape(-1,8)
    i=np.repeat(dof,8,axis=1)
    j=np.tile(dof,(1,8))
    K=tangents(b,mesh)
    size=2*len(mesh.xy)
    return coo_matrix((K.ravel(),(i.ravel(),j.ravel())),shape=(size,size)).tocsr()


def constrain(b,mesh):
    free=np.ones(2*len(mesh.xy),bool)
    for k in (0,1): free[mesh.ends*2+k]=False
    # The support tab cannot move. The opposite tab moves rigidly
    # with the applied translations and rotation at the pad.
    movable=np.flatnonzero(free)
    n=len(movable)
    right=mesh.ends[:,1,:].ravel()
    dx=right*2
    dy=dx+1
    x,y=mesh.xy[right].T
    rows=np.r_[movable,dx,dy,dx,dy]
    cols=np.r_[np.arange(n),np.full(len(right),n),np.full(len(right),n+1),
               np.full(2*len(right),n+2)]
    values=np.r_[np.ones(n+2*len(right)),-y,x-b.lever]
    return coo_matrix((values,(rows,cols)),shape=(len(free),n+3)).tocsr()


def grids(b,mesh,field,shift):
    g=[]
    for j,dx in enumerate(shift):
        idx=mesh.outside[j%2]
        x=mesh.xy[idx,0]
        u=(.5*b.pitch if j>=2 else -.5*b.pitch)+dx
        a,d=u-.5*b.window,u+.5*b.window
        need(x[0]<=a<d<=x[-1],"incomplete gauge averaging")
        def interp(at):
            high=np.clip(np.searchsorted(x,at),1,len(x)-1)
            f=(at-x[high-1])/(x[high]-x[high-1])
            return (1.-f)*field[2*idx[high-1]]+f*field[2*idx[high]]
        g.append((interp(d)-interp(a))/b.window)
    return np.array(g)


@dataclass
class BeamSolution:
    b: object
    mesh: Mesh
    field: np.ndarray
    compliance: np.ndarray
    portions: np.ndarray
    residual: float

    def state(self,shift=(0.,0.,0.,0.)):
        return Transfer(self.compliance,self.portions,grids(self.b,self.mesh,self.field,shift))


def solve(b,n=8,flat=None):
    mesh=grid(b,n,flat)
    K=matrix(b,mesh)
    T=constrain(b,mesh)
    system=(T.T@K@T).tocsc()
    rhs=np.zeros((T.shape[1],3))
    rhs[-3:]=np.eye(3)
    result=splu(system).solve(rhs)
    field=T@result
    loads=K@field
    # Independent end reactions and equilibrium for all three columns.
    portions=[]
    for idx in mesh.ends[:,1]:
        x,y=mesh.xy[idx].T
        H,V=loads[2*idx],loads[2*idx+1]
        portions.append(np.array([H.sum(0),V.sum(0),(x-b.lever)@V-y@H]))
    parts=np.array(portions)
    residual=np.max(abs(parts.sum(0)-np.eye(3)))
    need(residual<2.e-5,"beam reactions")
    return BeamSolution(b,mesh,field,result[-3:],parts,residual)
