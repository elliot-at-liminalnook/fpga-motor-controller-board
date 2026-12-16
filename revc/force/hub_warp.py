"""Finite rotation and strain check for the post and four blades.

All applied loads are fixed in the support frame, with a single material
point of application on the rigid cap. This is an elastic comparison in
a lab frame. It excludes contact migration, plasticity and adhesive shear.
"""
from itertools import product
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu

from ..held import need
from .hub import DIRECTIONS
from .hub_read import SELECT,read
from .hub_solid import solid,assemble,rigid_map,interpolate
from .radial import EVEN


def rotations(q):
    """Cayley rotation of each hub and its exact virtual displacements."""
    I=np.eye(3)
    gen=np.cross(I[:,None,:],I[None,:,:]).transpose(0,2,1)
    a=np.linalg.inv(I-.5*np.einsum("ki,imn->kmn",q,gen))
    return 2.*a-I,a[:,None]@gen@a[:,None]


def strain(c,h):
    # Small material strain but possibly finite rotation.
    e=.5*(h+h.swapaxes(-2,-1)+h.swapaxes(-2,-1)@h)
    return 2.*c.mu*(e+c.nu/(1.-2.*c.nu)*np.trace(e,axis1=-2,axis2=-1)[...,None,None]*np.eye(3))


def piola(c,h):
    # Remove numerical confusion between Cauchy stress and reference area.
    return (np.eye(3)+h)@strain(c,h)


def integration(s):
    p,w=np.polynomial.legendre.leggauss(3)
    points=list(product(range(3),repeat=3))
    d=np.column_stack([interpolate(p[list(q)])[1]*2./s for q in points])
    weights=np.array([np.prod(w[list(q)]) for q in points])*np.prod(s)/8.
    return d,np.repeat(weights,3)[:,None]*d.T


class Moving:
    """Use a fixed elastic stiffness to iterate the exact equilibrium."""
    def __init__(self,c=SELECT,n=1,layers=1,scale=EVEN):
        self.c=c
        xyz,el,p,s,fixed=solid(c,n,layers)
        K,mult,*_=assemble(c,xyz,el,p,s,scale)
        ids=(np.max(abs(xyz[:,:2]),axis=1)<=1.+1.e-10)&np.isclose(xyz[:,2],c.depth*.5)
        self.T=rigid_map(xyz,fixed,ids)
        self.solver=splu((self.T.T@K@self.T).tocsc(),permc_spec="MMD_AT_PLUS_A",
                     diag_pivot_thresh=0.,options={"SymmetricMode":True})
        self.gather=coo_matrix((np.ones(el.size),(el.ravel(),np.arange(el.size))),
                            shape=(len(xyz),el.size)).tocsr()
        self.nodes=ids
        self.arms=xyz[ids].copy()
        self.arms[:,2]=0.
        self.xyz,self.el,self.centres,self.size=xyz,el,p,s
        self.mult=mult
        self.grad,self.grad_t=integration(s)
        self.length,self.width=c.length,c.active
        self.history=[]

    def expansion(self,u):
        # u has one column per load case, and ends in the six rigid
        # coordinates of the post. Replace the linearized motion there.
        Y=(self.T@u).reshape(len(self.xyz),3,-1)
        r,j=rotations(u[-3:].T)
        move=np.einsum("pij,nj->nip",r-np.eye(3),self.arms)
        Y[self.nodes]=move+u[-6:-3]
        return Y,j

    def apply(self,Y):
        # Integrate nominal traction over reference volume at all 27
        # points. Block the cases to limit peak memory at the fine mesh.
        count=Y.shape[-1]
        out=np.empty_like(Y)
        width=max(1,3000//len(self.el))
        for i in range(0,count,width):
            z=slice(i,i+width)
            a=Y[self.el,: ,z].transpose(0,3,2,1)
            grads=a@self.grad
            h=grads.reshape(*a.shape[:2],3,27,3).swapaxes(2,3)
            P=piola(self.c,h)
            q=P.swapaxes(2,3).reshape(grads.shape)@self.grad_t
            forces=(q*self.mult[:,None,None,None]).transpose(0,3,2,1)
            out[:,:,z]=(self.gather@forces.reshape(self.el.size,-1)).reshape(len(Y),3,-1)
        return out

    def imbalance(self,u,points,force):
        Y,j=self.expansion(u)
        tr=self.apply(Y)
        # The reaction of the rigid mount does virtual work as a whole.
        residual=self.T.T@tr.reshape(len(self.xyz)*3,-1)
        residual[-6:-3]-=force.T
        moment=np.einsum("nip,nj->pij",tr[self.nodes],self.arms)
        moment-=force[:,:,None]*points[:,None,:]
        residual[-3:]=np.einsum("pij,pkij->kp",moment,j)
        return residual,Y

    def run(self,points,force,linear=False,tolerance=1.e-8):
        points=np.array(points,dtype=float)
        force=np.array(force,dtype=float)
        need(points.shape==force.shape and points.ndim==2 and points.shape[1]==3,"cap load")
        load=np.zeros((self.T.shape[1],len(force)))
        load[-6:-3]=force.T
        load[-3:]=np.cross(points,force).T
        u=self.solver.solve(load)
        if linear:
            return (self.T@u).reshape(len(self.xyz),3,-1),u[-6:]
        self.history=[]
        for _ in range(72):
            diff,Y=self.imbalance(u,points,force)
            err=abs(diff).max()
            self.history.append(err)
            if err<tolerance:
                return Y,u[-6:]
            need(err<1.e5,"nonlinear divergence at post")
            u-=self.solver.solve(diff)
        raise RuntimeError(f"no equilibrium at {self.history[-1]}")

    def samples(self,shift=0.):
        # Integrate grid lengthening across length and width, splitting
        # at every crossed element. Material fibres rotate with the beam.
        c=self.c
        offsets=np.broadcast_to(shift,(4,2))
        def rule(a,b):
            t=np.arange(-c.root,c.root+.1*self.size[0],self.size[0])
            x=np.r_[a,t[(t>a+1.e-8)&(t<b-1.e-8)],b]
            p,w=np.polynomial.legendre.leggauss(3)
            for i,j in zip(x,x[1:]):
                for u,beta in zip(p,w):
                    yield .5*(i+j+u*(j-i)),.5*beta*(j-i)/(b-a)
        for index,u in enumerate(DIRECTIONS):
            v=np.array([-u[1],u[0]])
            e=np.r_[u,0.]
            for side,h in enumerate((1.,-1.)):
                point=c.root-c.at-offsets[index,side]
                for x,a in rule(point-.5*c.length,point+.5*c.length):
                    for y,b in rule(-.5*c.active,.5*c.active):
                        r=np.r_[x*u+y*v,h*c.height*.5]
                        ref=(r-self.centres)*2./self.size
                        which=np.argmin(np.max(abs(ref),axis=1))
                        need(max(abs(ref[which]))<=1.+1.e-8,"grid in blade")
                        along=interpolate(ref[which])[1]@(2.*e/self.size)
                        yield index,side,a*b,self.el[which],along,e

    def grids(self,Y,linear=False,shift=0.):
        out=np.zeros((4,2,Y.shape[-1]))
        for k,j,a,ids,row,v in self.samples(shift):
            x=np.einsum("i,ijk->kj",row,Y[ids])
            change=x@v
            if not linear:
                # Avoid loss of precision for almost pure rotations.
                p=2.*change+np.sum(x*x,axis=1)
                change=p/(np.sqrt(1.+p)+1.)
            out[k,j]+=a*change
        return out

    def bridges(self,Y,linear=False,volts=3.,shift=0.,gain=1.):
        g=self.c.gf*gain*self.grids(Y,linear,shift)
        return read(np.eye(Y.shape[-1]),g,volts)
