"""Screen compliant guidance and staged springs, SI units throughout."""
from __future__ import annotations
from dataclasses import dataclass,replace
import math
import numpy as np
from .study import pack,check_or_save,EVIDENCE,require
import argparse

E301=193.e9


@dataclass(frozen=True)
class Leaf:
    length: float
    width: float
    thickness: float
    count: int=2
    young: float=E301

    @property
    def flexural(self):
        return self.count*self.young*self.width*self.thickness**3/12

    @property
    def rate(self):
        return 12*self.flexural/self.length**3

    @property
    def compression(self):
        # Ends fixed in rotation, translation free along drive axis.
        return math.pi**2*self.flexural/self.length**2

    def stress(self,x):
        return 3*self.young*self.thickness*abs(x)/self.length**2

    def loss(self,x):
        return .6*np.square(x)/self.length

    def tangent(self,compression):
        return self.rate-1.2*compression/self.length


def elastic(leaf,x,compression=0.,n=64):
    """Planar inextensible beam, cross-section orientation at stations.
    Compression in N is the total axial force over parallel strips.
    At fixed transverse motion solve for slopes and reaction. Equal
    deflections, no end rotation. No 3D clamp or material failure model.
    """
    require(leaf.length>0 and leaf.flexural>0 and abs(x)<leaf.length*.4 and n>=4,'leaf input')
    h=leaf.length/n
    r=np.arange(1,n)/n
    # Initial cubic displacement trial. The solution does not prescribe it.
    theta=6*x/leaf.length*r*(1.-r)
    force=0.
    m=np.diag(np.full(n-1,2.))-np.eye(n-1,k=1)-np.eye(n-1,k=-1)
    bend=m*(leaf.flexural/h**2)
    for _ in range(30):
        sn,cs=np.sin(theta),np.cos(theta)
        e=bend@theta-compression*sn-force*cs
        error=sn.sum()-x/h
        jac=bend+np.diag(force*sn-compression*cs)
        if abs(error)<1.e-10 and np.max(abs(e))<1.e-9:
            break
        mat=np.zeros((n,n))
        mat[:-1,:-1]=jac
        mat[-1,:-1]=mat[:-1,-1]=-cs
        v=np.linalg.solve(mat,np.r_[-e,error])
        theta+=v[:-1]
        force+=v[-1]
    else:
        raise ValueError("elastica iteration failed")
    curvature=np.diff(np.r_[0.,theta,0.])/h
    # Linear extrapolation from cell centers to clamped ends for peak.
    ends=curvature[[0,-1]]*1.5-curvature[[1,-2]]*.5
    rigid=np.linalg.eigvalsh(jac)[0]
    return dict(reaction_N=float(force),shortening_mm=float(1000*h*np.sum(1.-cs)),
        stress_MPa=float(.5e-6*leaf.young*leaf.thickness*max(abs(np.r_[curvature,ends]))),
        min_N=float(rigid),strain_energy_mJ=float(.5e3*h*leaf.flexural*sum(curvature**2)))


GUIDE=Leaf(.040,.010,.00010)
SOFT=Leaf(.0245,.006,.00020)
HARD=Leaf(.02125,.006,.00030)
# Two mirrored pairs in series. Without synchronization a common downward
# force loads the halves in opposite directions.
FOLD=Leaf(.032,.010,.00010)
TRANSVERSE=Leaf(.040,.012,.00012)
STRIPS={'guide':(GUIDE,.008,.010e-3),'soft':(SOFT,.00155,.012e-3),
        'hard':(HARD,.00080,.015e-3),'fold':(FOLD,.004,.010e-3),
        'wide':(TRANSVERSE,.008,.010e-3)}


def folds(leaf,x,p):
    k1,k2=leaf.tangent(p),leaf.tangent(-p)
    # Constrain x=a+b. This also tests for a non-restoring free mode.
    a=x*k2/(k1+k2)
    b=x-a
    return dict(split_mm=[1000*a,1000*b],sag_mm=1000*(leaf.loss(a)-leaf.loss(b)),
                rate=k1*k2/(k1+k2),stress_MPa=leaf.stress(max(abs(a),abs(b)))*1e-6)


def screen():
    result={}
    for name,(l,x,dt) in STRIPS.items():
        row={}
        for side in (-1,0,1):
            m=replace(l,thickness=l.thickness+side*dt)
            y=dict(k_N_m=m.rate,limit_N=m.compression,stress_MPa=m.stress(x)*1.e-6,
                   lost_mm=m.loss(x)*1000,load={})
            for p in (0.,1.765197, -1.765197, 2.65):
                y['load'][str(p)]=elastic(m,x,p,96)
            row[str(side)]=y
        result[name]=row
    result['mirrored']={str(p):folds(FOLD,.008,p) for p in (0.,.49,1.765197,2.65)}
    return result


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--record',action='store_true')
    r=screen()
    check_or_save(EVIDENCE/'leaves.json',pack(r),a.parse_args().record)
    for k in STRIPS:
        item=r[k]
        b=item['0']
        print(k,np.round([item[str(x)]['k_N_m'] for x in [-1,0,1]],2),round(b['limit_N'],2),
              b['load']['1.765197'])
    print(r['mirrored'])
