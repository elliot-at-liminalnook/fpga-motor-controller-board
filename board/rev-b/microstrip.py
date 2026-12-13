"""Two-dimensional electrostatic cross section for outer-layer signal routes.

Coordinates are in micrometres. No conductor losses, surface roughness or
frequency dependence. Reference below is a continuous equipotential plane.
"""
from dataclasses import dataclass
import math

import numpy as np
from scipy.constants import epsilon_0,c
from scipy import sparse
from scipy.sparse.linalg import spsolve

from design import OUT,table


def capacitance(x,y,er,bc):
    """Integrate field energy on a rectangular grid for a 1 V electrode."""
    dx=np.diff(x)[None,:]
    dy=np.diff(y)[:,None]
    assert er.shape==(len(y)-1,len(x)-1)
    assert bc.shape==(len(y),len(x))
    # Each cell gives half its permittivity-weighted flux to each of
    # the two parallel edges. Ratio of lengths makes grid units cancel.
    a=er*dy/(2*dx)
    b=er*dx/(2*dy)
    h=np.pad(a,((0,1),(0,0)))+np.pad(a,((1,0),(0,0)))
    v=np.pad(b,((0,0),(0,1)))+np.pad(b,((0,0),(1,0)))
    ids=np.arange(bc.size).reshape(bc.shape)
    f=np.r_[ids[:,:-1].ravel(),ids[:-1,:].ravel()]
    t=np.r_[ids[:,1:].ravel(),ids[1:,:].ravel()]
    w=np.r_[h.ravel(),v.ravel()]
    assert np.all(w>0)
    K=sparse.coo_matrix((np.concatenate((w,w,-w,-w)),(np.r_[f,t,f,t],np.r_[f,t,t,f])),
                        shape=(bc.size,bc.size)).tocsr()
    u=bc.ravel().copy()
    free=~np.isfinite(u)
    u[free]=0
    u[free]=spsolve(K[free,:][:,free],-(K@u)[free])
    assert np.isfinite(u).all() and u.min()>=-1e-9 and u.max()<=1+1e-9
    energy2=w@(u[f]-u[t])**2
    charge=(K@u)[bc.ravel()==1].sum()
    assert math.isclose(energy2,charge,rel_tol=1e-8)
    return epsilon_0*energy2


def plate():
    """Parallel plates with insulating sides. Test homogeneous and series cases."""
    x=np.linspace(0,1000,101)
    y=np.linspace(0,100,21)
    bc=np.full((len(y),len(x)),np.nan)
    bc[0]=0
    bc[-1]=1
    for a,b in [(1.,1.),(4.3,4.3),(4.3,1.)]:
        er=np.full((len(y)-1,len(x)-1),a)
        er[10:,:]=b
        C=capacitance(x,y,er,bc)
        hand=epsilon_0*1000/(50/a+50/b)
        assert abs(C/hand-1)<1e-9
    return C,hand


def grid(values,step):
    a=sorted(set(values))
    p=np.r_[a]
    extra=[]
    for lo,hi in zip(a,a[1:]):
        # Refine near each material boundary. The centre of a long
        # interval can use larger cells without moving the boundary.
        h=step
        while hi-lo>h*2:
            hi-=h
            lo+=h
            extra.extend([lo,hi])
            h*=1.14
        if hi-lo>1.25*h:
            extra.append((lo+hi)*.5)
    return np.sort(np.r_[p,extra])


@dataclass(frozen=True)
class Strip:
    width:float
    gap:float=0
    height:float=100
    copper:float=35
    er:float=4.3
    mask:float=10
    mask_er:float=3.6

    def evaluate(self,step=3.,radius=2600):
        # For a driven pair, the plane halfway between the edges is
        # at 0 V by antisymmetry. The other line sits at -1 V.
        w,h,m=self.width,self.height,self.mask
        r=h+self.copper
        left=-self.gap/2 if self.gap else -radius
        x=grid([left,-m,0,w,w+m,w+radius],step)
        y=grid([0,h,h+m,r,r+m,r+radius],step)
        X,Y=np.meshgrid(x,y)
        bc=np.full(X.shape,np.nan)
        bc[0,:]=bc[-1,:]=bc[:,0]=bc[:,-1]=0
        bc[(X>=0)&(X<=w)&(Y>=h)&(Y<=r)]=1
        U,W=np.meshgrid((x[1:]+x[:-1])*.5,(y[1:]+y[:-1])*.5)
        coat=(W<h+m)|((U>-m)&(U<w+m)&(W<r+m))
        er=np.where(W<h,self.er,np.where(coat,self.mask_er,1.))
        c0=capacitance(x,y,np.ones_like(er),bc)
        cl=capacitance(x,y,er,bc)
        z=1/(c*math.sqrt(cl*c0))
        delay=math.sqrt(cl/c0)/c
        return [len(x)*len(y),cl*1e12,c0*1e12,z*(2 if self.gap else 1),delay*1e9]


def run(study=False):
    print('plates F/m numerical and hand',plate(),flush=True)
    rows=[]
    def trial(s,step=3.,radius=2600,label='sizing'):
        vals=s.evaluate(step,radius)
        print(f'{label} w{s.width} g{s.gap} h{s.height} grid {step:g} nodes {vals[0]} '
              f'{vals[-2]:.3f} ohm {vals[-1]:.3f} ps/mm',flush=True)
        rows.append([label,s.width,s.gap,s.height,s.copper,s.er,s.mask,s.mask_er,step,radius,*vals])
        return vals[-2]
    if study:
        for w in [150,155,160,165,170,180]:
            for g in [0,225,275,325]:
                trial(Strip(w,g))
        return
    for s in [Strip(160),Strip(150,450)]:
        vals=[trial(s,q,label='mesh') for q in [5.,2.5,1.25]]
        assert abs(vals[-1]/vals[-2]-1)<.005
        far=trial(s,2.5,5200,'boundary')
        assert abs(far/vals[1]-1)<.003
        for sign in [-1,1]:
            trial(Strip(s.width+10*sign,s.gap-10*sign if s.gap else 0,
                        100-10*sign,35+5*sign,4.3+.2*sign),2.5,label='sensitivity')
    table(OUT/'physical/impedance.csv',
          'Test Width_um Gap_um Dielectric_um Copper_um Er Mask_um Mask_Er Grid_um Boundary_um '
          'Nodes Loaded_pF_m Air_pF_m Z_ohm Delay_ps_mm',rows)


if __name__=='__main__':
    import sys
    run('--study' in sys.argv)
