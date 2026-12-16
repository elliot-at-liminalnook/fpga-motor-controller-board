"""Convert nonlinear static solutions into a changing spring and reading.

Fit finite elements only on the plant side. Obtain controller weights
from noisy mixed reference loads elsewhere. All calculations use the
closing axis of the finger. The contact surface may have another normal.
"""
import argparse
from dataclasses import dataclass,replace
from functools import lru_cache
import numpy as np

from ..baseline import tab,save
from ..held import need
from . import GF,EVIDENCE
from .beam import MID,compatible
from .bending import fitted,Series
from .corotate import Model
from .reference import rounded


@dataclass
class Points:
    f: np.ndarray
    x: np.ndarray
    q: np.ndarray
    d: np.ndarray
    surface: np.ndarray

    def output(self,m,dx,gain):
        return m.voltage(self.surface,dx,gain)[:,0]


def solve(m,series):
    f,x,q=series.known()
    r=m.apply(np.column_stack((q,f)),x,series.arm)
    tx,ty,a=r.ref.T
    depth=ty+x*np.sin(a)-2.*series.arm*np.sin(a*.5)**2
    return Points(f,x,q,depth*1.e-3,m.profiles(r))


def geometry(number):
    return replace(MID,signal=(.87,1.,1.13)[number])


def deflection(x,q):
    """Vertical movement = compliance times force plus a free stroke."""
    return (np.column_stack((np.ones(len(x)),x,x*x,q,x*q,x*x*q,q*q)),
            np.column_stack((q,q*x,q*q,x*q*q)))


def lateral(f,x,q):
    """Quadratic reading error due to torque and transverse loading."""
    m=f*x
    return np.column_stack((m,q,f*m,f*q,m*m,m*q,q*q))


def regression(A,b):
    z,_,rank,_=np.linalg.lstsq(A,b,rcond=1.e-12)
    need(rank==A.shape[1],"insufficient independent mechanical cases")
    return z


@lru_cache(maxsize=6)
def train(number,n=7):
    m=Model(compatible(geometry(number)),n)
    sweep=Series((.1,2.,5.,8.5,11.8),
            tuple((x,q) for x in (-3.,-1.,0.,1.,3.) for q in (-.65,0.,.65)))
    p=solve(m,sweep)
    A,B=deflection(p.x,p.q)
    d=regression(np.column_stack((A*p.f[:,None],B)),p.d)
    K=1./d[0]
    k=d[1:A.shape[1]]*K
    j=d[A.shape[1]:]
    return m,p,K,k,j


def validation_series():
    return Series((GF,1.,4.,7.,10.5),
        tuple((x,q) for x in (-2.8,-.25,0.,1.5,2.5) for q in (-.55,-.25,0.,.25,.55)))


@lru_cache(maxsize=3)
def verify(number):
    m=Model(compatible(geometry(number)),9)
    return m,solve(m,validation_series())


def variation(seed):
    r=np.random.default_rng(seed)
    return r.uniform(-.005,.005,4),r.uniform(-.12,.12,4)


def lateral_error(m,p,shift,gain):
    D=p.output(m,shift,gain)
    zero=(p.x==0.)&(p.q==0.)
    # Work in volts per volt normalized by the mean slope of the
    # centre response. Compare each eccentric sample to exactly the
    # same normal force applied down the centre.
    scale=(p.f[zero]@D[zero])/(p.f[zero]@p.f[zero])
    return (D-np.interp(p.f,p.f[zero],D[zero]))/scale


def response(number,seed):
    m,p,K,k,j=train(number)
    gain,dx=variation(seed)
    delta=lateral_error(m,p,dx,gain)
    c=regression(lateral(p.f,p.x,p.q),delta)
    return K,k,j,c


def estimate(number,seed,tilt=0.):
    """Estimate only the correction to already calibrated axial force."""
    b=geometry(number)
    f,x,side,v,result,coef=fitted(b,seed,tilt=tilt)
    a=coef["side"]
    # The normal channel already has its own full calibration.
    # Convert the product coefficient from the fixture's nominal
    # voltage units to force with the fitted first-order gain.
    return np.array([a[3],a[4]/a[0],a[5]])


def parameters(number,seed,tilt=0.):
    K,k,j,c=response(number,seed)
    fields=lambda key,values:{key+str(i):v for i,v in enumerate(values)}
    w=dict(beam_k=K)|fields("compliance",k)|fields("stroke",j)|fields("lateral",c)
    ctrl=fields("side_fit",estimate(number,seed,tilt))
    return w,ctrl


def comparison(number,seed):
    m,p=verify(number)
    K,k,j,c=response(number,seed)
    gain,dx=variation(seed)
    raw=lateral_error(m,p,dx,gain)
    A,B=deflection(p.x,p.q)
    displacement=(A@np.r_[1.,k])*p.f/K+B@j
    predicted=lateral(p.f,p.x,p.q)@c
    e=estimate(number,seed)
    ref=(p.x==0.)&(p.q==0.)
    def extra(v): return v-np.interp(p.f,p.f[ref],v[ref])
    lateral_um=max(abs(extra(displacement)-extra(p.d)))*1.e6
    def stats(error): return max(abs(error))/GF
    def residual(input):
        return input+p.q*(e[0]+e[1]*(p.f+input)+e[2]*p.q)
    return rounded(dict(size=number,seed=seed,beam_N_mm=K*1.e-3,
        n=len(raw),max_depth_um=max(p.d)*1.e6,stroke_um=max(abs(B@j))*1.e6,
        travel_error_um=max(abs(displacement-p.d))*1.e6,extra_error_um=lateral_um,
        original_gf=stats(raw),read_model_gf=stats(raw-predicted),
        corrected_gf=stats(residual(raw)),corrected_model_gf=stats(residual(predicted)),
        gain_shift=c[3],gain_fit=e[1]),8)


def main(record):
    rows=[]
    for j in range(3):
        group=[comparison(j,37039+61*i) for i in range(16)]
        rows+=group
        print(j,*(max(r[k] for r in group) for k in ("original_gf","read_model_gf",
              "corrected_gf","corrected_model_gf","travel_error_um","extra_error_um")),flush=True)
    save(EVIDENCE/"reduce_beam.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
