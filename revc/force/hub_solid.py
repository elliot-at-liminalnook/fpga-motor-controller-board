"""Independent three-dimensional elasticity test of a radial load cell.

Use quadratic 20-node solid hexahedra. All cells are orthogonal bricks
of equal volume. Integrate each element with 3×3×3 Gauss points. Apply
forces as tractions to rectangular patches. No cantilever formula in
the solver. Keep unfilleted corners out of any strength conclusion.
"""
from dataclasses import dataclass
from itertools import product
import numpy as np
from scipy.sparse import coo_matrix

from ..held import need
from . import GF
from .hub import Cell,DIRECTIONS
from .hub_mirror import factor,symmetry


SITES=np.array([p for p in product((-1,0,1),repeat=3) if p.count(0)<=1])
GAUSS=np.array(list(product((-1.,1.),repeat=3)))/np.sqrt(3.)


def interpolate(x):
    """Shape value and gradient in an element spanning −1 to 1."""
    s=SITES
    x=np.asarray(x,dtype=float)
    pos=1.+s*x
    corner=np.all(s!=0,axis=1)
    h=np.where(s==0,1.-x*x,pos)
    weight=np.where(corner,(s@x-2.)/8.,.25)
    n=np.prod(h,axis=1)
    d=np.where(s==0,-2.*x,s)*weight[:,None]*h[:,[2,0,1]]*h[:,[1,2,0]]
    d+=(corner*n)[:,None]*s/8.
    return n*weight,d


def operator(x,size):
    _,g=interpolate(x)
    grad=g*2./size
    B=np.zeros((6,60))
    for k in range(3):
        j=(k+1)%3
        B[k,k::3]=grad[:,k]
        B[k+3,k::3]=grad[:,j]
        B[k+3,j::3]=grad[:,k]
    return B


def integrate(c,size):
    C=c.mu*np.diag([2.,2.,2.,1.,1.,1.])
    C[:3,:3]+=2.*c.mu*c.nu/(1.-2.*c.nu)
    p,w=np.polynomial.legendre.leggauss(3)
    K=np.zeros((60,60))
    m=np.zeros(20)
    for i in product(range(3),repeat=3):
        x=p[list(i)]
        a=np.prod(w[list(i)])*np.prod(size)*.125
        B=operator(x,size)
        K+=a*(B.T@C@B)
        m+=a*interpolate(x)[0]
    return K,m,C


def surface():
    # Shape functions for a uniform unit pressure integrated over a
    # positive-z face, normalized to unit total force.
    return sum(interpolate([a/np.sqrt(3.),b/np.sqrt(3.),1.])[0] for a,b in
               product((-1.,1.),repeat=2))*.25


def solid(c,n=1,layers=1):
    """Build one conforming mesh with common nodes on all touching faces."""
    need(1<=n<=8 and 1<=layers<=8,"hub mesh resolution")
    s,l,h=c.half*n,c.root*n,c.width*n//2
    ix,iy,iz=np.indices((2*l,2*l,c.ratio*layers))
    ix-=l
    iy-=l
    x,y,z=abs(ix+.5),abs(iy+.5),abs(iz+.5-c.ratio*layers*.5)
    core=(x<s)&(y<s)
    accept=core|(((x<h)|(y<h))&(z<layers*.5))
    corners=np.column_stack([k[accept] for k in (ix,iy,iz)])
    size=np.array([1./n,1./n,c.height/layers])
    centres=(corners+.5)*size
    centres[:,2]-=c.depth*.5
    raw=(corners[:,None,:]*2+1+SITES[None,:,:]).reshape(-1,3)
    unique,reverse=np.unique(raw,axis=0,return_inverse=True)
    xyz=unique*(size*.5)
    xyz[:,2]-=c.depth*.5
    fixed=np.max(abs(unique[:,:2]),axis=1)==2*l
    return xyz,reverse.reshape(-1,20),centres,size,fixed


def patch(centres,size,c,x=0.,y=0.,r=1.):
    """Force patch 2r × 2r on the front of the central square."""
    mask=(abs(centres[:,0]-x)<r-1.e-10)&(abs(centres[:,1]-y)<r-1.e-10)
    mask&=np.isclose(centres[:,2],.5*(c.depth-size[2]),atol=1.e-11,rtol=0.)
    need(abs(mask.sum()*size[0]*size[1]-4.*r*r)<1.e-9,"full aligned pad footprint")
    return mask


# The first columns of the pressure tests are kept independent of the
# additional tangential loads. Each case is centered on the exposed hub.
NORMAL={"center":(0.,0.),"east":(2.,0.),"edge":(3.,0.),"north":(0.,3.),
        "diagonal":(2.,2.),"west":(-3.,0.)}


@dataclass
class HubSolution:
    c: Cell
    xyz: np.ndarray
    elem: np.ndarray
    centres: np.ndarray
    size: np.ndarray
    result: np.ndarray       # vertex × axis × load case
    field: np.ndarray
    residual: float
    equilibrium: float
    C: np.ndarray
    labels: tuple
    loads: np.ndarray
    works: np.ndarray
    moduli: np.ndarray

    def read(self,point):
        # Shape interpolation, including a consistent choice on faces.
        q=2.*(np.asarray(point)-self.centres)/self.size
        selection=np.max(abs(q),axis=1)
        k=np.argmin(selection)
        need(selection[k]<1.+2.e-9,"point outside solid")
        h=interpolate(q[k])[0]
        return np.einsum("i,ijk->jk",h,self.result[self.elem[k]])

    def gauge(self,shift=0.):
        # Average extension across the *whole* grid. Split the active
        # width at element boundaries. Integrate each strip quadratically.
        c=self.c
        offsets=np.broadcast_to(shift,(4,2,2))
        out=np.empty((4,2,2,len(self.labels)))
        e=c.active*.5
        ticks=np.arange(-10.,10.001,self.size[0])
        cuts=np.r_[-e,ticks[(ticks>-e+1.e-9)&(ticks<e-1.e-9)],e]
        for i,u in enumerate(DIRECTIONS):
            v=np.array([-u[1],u[0]])
            for j,g in enumerate((c.at,c.arm-c.at)):
                for k,side in enumerate((1.,-1.)):
                    centre=c.root-g-offsets[i,j,k]
                    value=np.zeros(len(self.labels))
                    for a,b in zip(cuts,cuts[1:]):
                        for f in (-1./np.sqrt(3.),1./np.sqrt(3.)):
                            xy=centre*u+.5*(a+b+f*(b-a))*v
                            q=[u@self.read([*(xy+sign*c.length*.5*u),side*.5*c.height])[:2]
                               for sign in (1.,-1.)]
                            value+=(q[0]-q[1])*(b-a)*.5
                    out[i,j,k]=value/(c.active*c.length)
        return out

    def nominal(self):
        # Peak von Mises in a specified band of each blade, evaluated
        # at Gauss points. Exclude regions within 0.5 mm of sharp joints.
        r=np.max(abs(self.centres[:,:2]),axis=1)
        keep=r>self.c.half
        out=np.zeros(len(self.labels))
        for x in GAUSS:
            r=np.max(abs(self.centres[:,:2]+.5*x[:2]*self.size[:2]),axis=1)
            band=keep&(r>=self.c.half+.5)&(r<=self.c.root-.5)
            if not np.any(band): continue
            stress=((self.C@operator(x,self.size))@self.field[band])*self.moduli[band,None,None]
            s=stress[:,:3,:]
            vm2=1.5*np.sum((s-s.mean(axis=1,keepdims=True))**2,axis=1)+3.*np.sum(stress[:,3:,:]**2,axis=1)
            out=np.maximum(out,np.sqrt(np.max(vm2,axis=0)))
        return out


def rigid_map(xyz,fixed,post):
    # For a bonded pad displacement = translation + rotation × radius
    # on the square post. The assembly rotates about its surface centre.
    inner=np.flatnonzero(~(post|fixed))
    fixed_dof=(3*inner[:,None]+np.arange(3)).ravel()
    points=np.flatnonzero(post)
    xy=xyz[points,:2]
    count=len(fixed_dof)
    rows=(3*points[:,None]+np.arange(3)).ravel()
    A=np.zeros((len(points),3,6))
    A[:,:,:3]=np.eye(3)
    A[:,0,5]=-xy[:,1]
    A[:,1,5]=xy[:,0]
    A[:,2,3]=xy[:,1]
    A[:,2,4]=-xy[:,0]
    i,j=np.nonzero(A.reshape(-1,6))
    r=np.r_[fixed_dof,rows[i]]
    cols=np.r_[np.arange(count),count+j]
    values=np.r_[np.ones(count),A.reshape(-1,6)[i,j]]
    return coo_matrix((values,(r,cols)),shape=(len(xyz)*3,count+6)).tocsr()


def assemble(c,xyz,el,p,s,scale):
    K,vol,C=integrate(c,s)
    dof=(el[:,:,None]*3+np.arange(3)).reshape(-1,60).astype(np.int32)
    total=len(xyz)*3
    nz=np.nonzero(abs(K)>1.e-12)
    vals=np.tile(K[nz],len(dof))
    need(len(scale)==4 and np.min(scale)>.7 and np.max(scale)<1.3,"arm stiffness")
    # Local stiffness perturbation at fixed geometry, deliberately
    # separate from scale-factor and grid registration errors.
    mult=np.ones(len(el))
    if any(z!=1. for z in scale):
        for z,u in zip(scale,DIRECTIONS):
            mult[p[:,:2]@u>c.half]=z
        vals*=np.repeat(mult,len(nz[0]))
    ii=dof[:,nz[0]].ravel()
    jj=dof[:,nz[1]].ravel()
    system=coo_matrix((vals,(ii,jj)),shape=(total,total)).tocsr()
    return system,mult,dof,vol,C


def solve(c=Cell(),n=1,layers=1,post=False,scale=(1.,1.,1.,1.),rise=3.,mirror=False):
    xyz,el,p,s,fixed=solid(c,n,layers)
    system,mult,dof,vol,C=assemble(c,xyz,el,p,s,scale)
    total=len(xyz)*3
    pressure=surface()
    rhs=[]
    labels=[]
    nodes=(np.max(abs(xyz[:,:2]),axis=1)<=1.+1.e-10)&np.isclose(xyz[:,2],c.depth*.5)
    corners=np.flatnonzero(nodes&np.all(np.isclose(abs(xyz[:,:2]),1.),axis=1))
    need(len(corners)==4,"centred mount")
    for name,(x,y) in NORMAL.items():
        use=patch(p,s,c,x,y)
        for axis in ((2,0,1) if name=="center" else (2,)):
            sign=-1. if axis==2 else 1.
            row=np.bincount((el[use]*3+axis).ravel(),minlength=total,
                        weights=np.tile(sign*pressure/use.sum(),int(use.sum())))
            if post:
                # Replace pressure by the same force and moment on an
                # ideal, rigidly attached 2 × 2 mm post. A signed vertical
                # reaction is also generated by elevated tangential force.
                row[:]=0.
                arm=np.array([x,y]) if axis==2 else np.eye(2)[axis]*rise
                row[3*corners+2]=-.25*(float(axis==2)+xyz[corners,:2]@arm)
                if axis!=2: row[3*corners+axis]=.25
            need(abs(row.sum()-sign)<1.e-12,"patch amplitude")
            rhs.append(row)
            labels.append(name if axis==2 else "shear_"+("x" if axis==0 else "y"))
    if post:
        # Unit positive moment about the sensing axis due to shear
        # applied away from the centre of a rigidly mounted face.
        row=np.zeros(total)
        row[3*corners]=-xyz[corners,1]/8.
        row[3*corners+1]=xyz[corners,0]/8.
        rhs.append(row)
        labels.append("yaw")
    weight=np.bincount((3*el+2).ravel(),minlength=total,
                       weights=np.tile(-c.rho*vol*GF,len(el)))
    need(abs(np.sum(weight)/GF+c.hub_g+c.arms_g)<1.e-10,"weight of hub and arms")
    rhs.append(weight)
    labels.append("gravity")
    load=np.stack(rhs,axis=1)
    free=np.repeat(~fixed,3)
    Y=np.zeros_like(load)
    T=rigid_map(xyz,fixed,nodes) if post else None
    sub=(T.T@system@T).tocsc() if post else system[free,:][:,free].tocsc()
    right=T.T@load if post else load[free]
    if mirror:
        need(len(set(scale))==1,"asymmetric material cannot use reflection")
        which=~(fixed|nodes) if post else ~fixed
        solution=symmetry(sub,right,xyz[which],post)
    else:
        solution=factor(sub,right)
    if post: Y=T@solution
    else: Y[free]=solution
    reaction=system@Y
    residual=np.max(abs(T.T@(reaction-load) if post else (reaction-load)[free]))
    def wrench(f):
        v=f.reshape(-1,3,f.shape[1])
        m=np.cross(xyz[:,:,None],v,axisa=1,axisb=1,axisc=1)
        return np.vstack((v.sum(axis=0),m.sum(axis=0)))
    eq=np.max(abs(wrench(reaction)))
    need(residual<1.e-7 and eq<1.e-6,"static balance for hub")
    u=Y.reshape(-1,3,len(labels))
    return HubSolution(c,xyz,el,p,s,u,Y[dof],residual,eq,C,tuple(labels),load,load.T@Y,mult)
