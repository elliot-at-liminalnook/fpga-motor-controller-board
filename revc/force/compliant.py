"""Replace ideal horizontal relief with an elastic four-leaf linkage.

Use the same N, mm units as the instrument planes. Each blade has the
axial extension of a cubic transverse displacement through second order
in slope, plus bending energy. The tabs move as exact rigid bodies.
"""
from dataclasses import dataclass
import numpy as np

from ..held import need
from .opposition import Solution
from .corotate import Result


@dataclass(frozen=True)
class Strip:
    length: float=6.
    width: float=3.
    thickness: float=.25
    E: float=185000.
    pitch: float=10.
    gap: float=1.
    scatter: float=0.
    tilt: float=0.
    opposed: bool=True

    @property
    def k(self):
        return 4.*self.E*self.width*(self.thickness/self.length)**3


def blades(s,seed,j):
    """Each pair reaches up and down from the moving platen."""
    rng=np.random.default_rng(seed+734*j)
    for col in (-1.,1.):
        for sign in (-1.,1.):
            phi=(sign if s.opposed else 1.)*np.pi*.5+s.tilt*rng.uniform(-1.,1.)
            thick=s.thickness*(1.+s.scatter*rng.uniform(-1.,1.))
            yield Blade(s.length,s.width,thick,s.E,col*.5*s.pitch,sign*.5*s.gap,phi)


@dataclass(frozen=True)
class Blade:
    l: float
    b: float
    t: float
    E: float
    x: float
    y: float
    phi: float

    def state(self,G,H):
        """G and H are poses of the platen and the transducer output."""
        # Translation of the plate centre in the cell frame.
        a=G[:,2]-H[:,2]
        c,s=np.cos(H[:,2]),np.sin(H[:,2])
        dc,ds=np.cos(a),np.sin(a)
        x=G[:,0]-H[:,0]
        y=G[:,1]-H[:,1]
        px=c*x+s*y
        py=-s*x+c*y
        rx=dc*self.x-ds*self.y
        ry=ds*self.x+dc*self.y
        ex=px+rx-self.x
        ey=py+ry-self.y
        # Axial and transverse extension at moving end of the leaf.
        A,B=np.cos(self.phi),np.sin(self.phi)
        u=A*ex+B*ey
        v=-B*ex+A*ey
        L=self.l
        stretch=u+.6*v*v/L-.1*v*a+L*a*a/15.
        k=self.E*self.b*self.t/L
        b=k*self.t**2/12.
        N=k*stretch
        V=b*(12.*v/L-6.*a)/L+N*(1.2*v/L-.1*a)
        M=b*(-6.*v/L+4.*a)+N*(-.1*v+2.*L*a/15.)
        energy=.5*(N*stretch+b*(12.*(v/L)**2-12.*v*a/L+4.*a*a))
        S=A*N-B*V
        T=B*N+A*V
        Fx=c*S-s*T
        Fy=s*S+c*T
        R=rx*T-ry*S+M
        force=np.column_stack((Fx,Fy,R,-Fx,-Fy,-R-px*T+py*S))
        # Curvature endpoints of the same cubic, plus axial stress.
        stress=self.E*(abs(stretch/L)+.5*self.t/L*np.maximum(
            abs(6.*v/L-2.*a),abs(-6.*v/L+4.*a)))
        return energy,force,stress,v/L,N

    def tangent(self):
        # Linear tangent at the origin, independently from virtual work.
        c,s=np.cos(self.phi),np.sin(self.phi)
        R=np.array([[c,s,-c*self.y+s*self.x],[-s,c,s*self.y+c*self.x],[0.,0.,1.]])
        a=self.E*self.b*self.t/self.l
        h=a*self.t**2/12.
        L=self.l
        K=np.array([[a,0.,0.],[0.,12*h/L**2,-6*h/L],[0.,-6*h/L,4*h]])
        J=np.hstack((R,-R))
        return J.T@K@J


def assemble(parts,spec,seed=0):
    pieces=[]
    stiffness=np.zeros((3+3*len(parts),)*2)
    kg=0.
    for j,p in enumerate(parts):
        index=np.r_[0:3,3+3*j:6+3*j]
        for blade in blades(spec,seed,j):
            stiffness[np.ix_(index,index)]+=blade.tangent()
            pieces.append((index,blade))
            kg+=blade.b*blade.t*blade.l*7.9e-6
    return pieces,stiffness,kg


def solve_links(parts,forces,offset=0.,height=7.,misfit=0.,spec=Strip(),seed=0,limit=48):
    f=np.atleast_2d(np.asarray(forces,float))
    n=len(f)
    pieces,spring,kg=assemble(parts,spec,seed)
    K=spring.copy()
    mismatch=np.broadcast_to(misfit,(len(parts),n))
    shear,press=f.T
    moment=press*offset-shear*height
    depth=press*height+shear*offset
    rhs=np.zeros((n,len(K)))
    rhs[:,:3]=np.column_stack((f,moment))
    for j,p in enumerate(parts):
        i=slice(3+3*j,6+3*j)
        K[i,i]+=p.tangent
        rhs[:,i]-=mismatch[j,:,None]*(p.J0.T@p.k[:,0])
    state=np.linalg.solve(K,rhs.T).T
    def foot(j): return state[:,3+3*j:6+3*j]
    free=[p.shape[p.idx]@p.transform(foot(j),mismatch[j]) for j,p in enumerate(parts)]
    history=[]
    for it in range(limit):
        tangent=np.tile(spring,(n,1,1))
        data=[]
        residual=np.zeros_like(state)
        residual[:,:2]=-f
        residual[:,2]=depth*np.sin(state[:,2])-moment*np.cos(state[:,2])
        elastic=np.zeros(n)
        stress=np.zeros(n)
        slope=np.zeros(n)
        utilization=np.zeros(n)
        for index,b in pieces:
            energy,w,peak,tip,N=b.state(state[:,:3],state[:,index[3:]])
            residual[:,index]+=w
            elastic+=energy
            stress=np.maximum(stress,peak)
            slope=np.maximum(slope,abs(tip))
            pin=np.pi**2*b.E*b.b*b.t**3/(12.*b.l**2)
            utilization=np.maximum(utilization,-N/pin)
        for j,p in enumerate(parts):
            i=slice(3+3*j,6+3*j)
            r=p.element(foot(j),free[j],mismatch[j])
            data.append(r)
            residual[:,i]+=r["generalized"]
            tangent[:,i,i]+=r["H"]
        correction=np.linalg.solve(tangent,residual[...,None])[...,0]
        movement=np.max(abs(correction))
        error=np.max(abs(residual))
        for j,p in enumerate(parts):
            a=data[j]
            d=correction[:,3+3*j:6+3*j]
            dr=np.einsum("nij,nj->in",a["J"],d)
            step=p.lu.solve(a["free"])+p.shape[p.idx]@dr
            free[j]-=step
            movement=max(movement,np.max(abs(step)))
            error=max(error,np.max(abs(a["free"])))
        history.append((movement,error))
        if movement<2.e-12 and error<1.e-6: break
        state-=correction
        need(max(abs(state).flat)<1.,"travel too far for relief assumptions")
    else: raise ValueError(f"unconverged guides {history[-1]}")
    energy=elastic.copy()
    reactions=[]
    profiles=[]
    for p,r in zip(parts,data,strict=True):
        energy+=r["energy"]
        reactions.append(r["generalized"])
        profiles.append(p.model.profiles(Result(f,state,r["field"],history,r["energy"])))
    delta=np.stack([foot(j)-state[:,:3] for j in range(len(parts))],axis=-1)
    result=Solution(state[:,:3],np.array(history),energy,np.array(reactions),profiles,delta)
    return result,dict(kg=kg,stress=stress,slope=slope,axial=utilization)
