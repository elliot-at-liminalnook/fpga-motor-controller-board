"""Do lateral loads change scale when the transducer actually bends?

Total Lagrangian plane stress. Material stiffness is constant in terms
of Green strain. Read elongation of the initially horizontal surface.
The right block rotates as a rigid body, including the load location.
No sliding, preload, plate adhesion or plasticity in this calculation.
"""
from dataclasses import dataclass
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu

from ..held import need
from .section import grid,matrix,constrain


def gradients(b,mesh):
    """Operators for gradients at all integration points."""
    el=mesh.elements
    nodes=mesh.xy[el]
    a=np.array([[-1.,-1.],[1.,-1.],[1.,1.],[-1.,1.]])
    x,y,weight=[],[],[]
    for r,s in a/np.sqrt(3):
        # Isoparametric local derivatives, independent of displacement.
        d=np.stack((a[:,0]*(1.+s*a[:,1]),a[:,1]*(1.+r*a[:,0])))/4.
        J=d@nodes
        dn=np.linalg.inv(J)@d
        x.append(dn[:,0])
        y.append(dn[:,1])
        weight.append(b.width*np.linalg.det(J))
    n=4*len(el)
    def operator(row):
        return coo_matrix((np.concatenate(row).ravel(),
            (np.repeat(np.arange(n),4),np.tile(el.ravel(),4))),
            shape=(n,len(mesh.xy))).tocsr()
    return operator(x),operator(y),np.concatenate(weight)[:,None]


@dataclass
class Result:
    loads: np.ndarray
    ref: np.ndarray
    displacement: np.ndarray
    history: np.ndarray
    strain_energy: np.ndarray


class Model:
    def __init__(self,b,n):
        self.b=b
        mesh=self.mesh=grid(b,n)
        self.G,self.H,self.dv=gradients(b,mesh)
        self.k=matrix(b,mesh)
        self.T=constrain(b,mesh)
        self.lu=splu((self.T.T@self.k@self.T).tocsc())
        i=mesh.ends[:,1].ravel()
        self.dx=2*i
        self.dy=2*i+1
        self.x=mesh.xy[i,0]-b.lever
        self.y=mesh.xy[i,1]

        # Rigid rotation changes the right-end tangent at every load.
        # Dropping its radial term creates an artificial boundary force
        # which becomes stiffer on finer meshes. Precompute the response
        # of the extra boundary column for a rank-two update.
        radial=np.zeros(self.T.shape[0])
        radial[self.dx]=-self.x
        radial[self.dy]=-self.y
        b=self.T.T@(self.k@radial)
        self.h=self.lu.solve(b)
        q=np.zeros_like(b)
        q[-1]=1.
        self.v=self.lu.solve(q)
        self.free=radial-self.T@self.h
        self.boundary=self.free@(self.k@self.free)
        need(self.boundary>0.,"nonpositive boundary stiffness")

    def correct(self,residual,c,s):
        """Invert the linear stiffness with the exact current end derivative.

        At angle phi the derivative column is c*rotation+s*radial,
        c=cos(phi), s=sin(phi). The other columns remain unchanged.
        Eliminate the extra radial direction by scalar condensation.
        """
        need(np.min(c)>.95,"large end rotation")
        f=residual.copy()
        f[-1]/=c
        y=self.lu.solve(f)
        t=s/c
        a=1.+t*self.h[-1]
        b=t*(self.h@f)
        z=t*t*self.boundary
        e=(a*y[-1]-self.v[-1]*b)/(a*a+self.v[-1]*z)
        x=y-self.h[:,None]*(t*e)-self.v[:,None]*((b+z*e)/a)
        x[-1]/=c
        return x

    def response(self,u,energy=False):
        """Internal force from displacement u, columns are independent cases."""
        ux,vx=np.split(self.G@np.hstack([u[::2],u[1::2]]),2,axis=1)
        uy,vy=np.split(self.H@np.hstack([u[::2],u[1::2]]),2,axis=1)
        ex=ux+.5*(ux*ux+vx*vx)
        ey=vy+.5*(uy*uy+vy*vy)
        shear=vx+uy+vx*vy+ux*uy
        mu=.5*self.b.E/(1.+self.b.nu)
        hydro=2.*mu*self.b.nu/(1.-self.b.nu)*(ex+ey)
        A=2.*mu*ex+hydro
        D=2.*mu*ey+hydro
        B=mu*shear
        # First Piola stress times undeformed volume.
        fx=(1.+ux)*A+uy*B
        fy=(1.+vy)*B+vx*A
        gx=(1.+ux)*B+uy*D
        gy=(1.+vy)*D+vx*B
        out=np.empty_like(u)
        out[::2]=self.G.T@(fx*self.dv)+self.H.T@(gx*self.dv)
        out[1::2]=self.G.T@(fy*self.dv)+self.H.T@(gy*self.dv)
        if energy:
            return out,.5*np.sum((A*ex+D*ey+B*shear)*self.dv,axis=0)
        return out

    def apply(self,force,position=0.,arm=7.,limit=48):
        """Fixed-direction traction at a point attached to the right block."""
        f=np.atleast_2d(np.asarray(force,float))
        pos,r=np.broadcast_arrays(position,arm,np.zeros(len(f)))[:2]
        need(f.shape==(len(pos),2),"horizontal shear and vertical force")
        q,F=f.T
        moment=pos*F-r*q
        y=np.zeros((self.T.shape[1],len(f)))
        y[-3:]=q,F,moment
        u=self.lu.solve(y)
        history=[]
        for loop in range(limit):
            delta=self.T@u
            angle=u[-1]
            c,s=np.cos(angle),np.sin(angle)
            cm=-2.*np.sin(angle*.5)**2
            dx=self.x[:,None]*cm-self.y[:,None]*s
            dy=self.y[:,None]*cm+self.x[:,None]*s
            delta[self.dx]=u[-3]+dx
            delta[self.dy]=u[-2]+dy
            internal=self.response(delta)
            residual=self.T.T@internal
            # Additional virtual work at the current lever arm.
            residual[-1]+=np.sum(dx*internal[self.dy]-dy*internal[self.dx],axis=0)
            y[-1]=(pos*c-r*s)*F-(pos*s+r*c)*q
            residual-=y
            correction=self.correct(residual,c,s)
            step=np.max(abs(correction))
            error=np.max(abs(residual))
            history.append((step,error))
            if step<1.e-12 and error<1.e-6: break
            u-=correction
            need(np.max(abs(u))<2.,"deformation exceeds small-strain iteration")
        else:
            raise ValueError("unconverged nonlinear rail %r"%(history[-1],))
        _,energy=self.response(delta,True)
        return Result(f,u[-3:].T,delta,np.array(history),energy)

    def profiles(self,result):
        """Cumulative elongation along the top and bottom of the body."""
        values=[]
        for idx in self.mesh.outside:
            dx=np.diff(self.mesh.xy[idx,0])[:,None]
            du=np.diff(result.displacement[2*idx],axis=0)
            dv=np.diff(result.displacement[2*idx+1],axis=0)
            inc=np.hypot(dx+du,dv)-dx
            values.append(np.vstack((np.zeros((1,inc.shape[1])),np.cumsum(inc,axis=0))))
        return np.array(values)

    def grids(self,profiles,shift=(0.,0.,0.,0.)):
        x=self.mesh.xy[self.mesh.outside[0],0]
        starts=np.array([-1.,-1.,1.,1.])*.5*self.b.pitch+shift
        def read(p):
            need(np.all((p>=x[0])&(p<=x[-1])),"load grid")
            j=np.clip(np.searchsorted(x,p)-1,0,len(x)-2)
            z=((p-x[j])/(x[j+1]-x[j]))[...,None]
            side=np.array([0,1,0,1])
            return profiles[side,j]*(1.-z)+profiles[side,j+1]*z
        gap=.5*self.b.window
        return (read(starts+gap)-read(starts-gap))/self.b.window

    def voltage(self,profiles,shift=(0.,0.,0.,0.),errors=0.):
        e=self.grids(profiles,shift)
        ratio=1.+self.b.factor*e*(1.+np.asarray(errors)[...,None])
        a=ratio[...,1::2,:]/(ratio[...,::2,:]+ratio[...,1::2,:])-.5
        return np.stack((a[...,0,:]-a[...,1,:],a[...,0,:]+a[...,1,:]),axis=-1)
