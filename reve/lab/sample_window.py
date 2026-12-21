"""Sampled small perturbations at the two actual edges of a centered pulse."""
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from . import carrier as b
from .records import check

TS=b.TS
TICK=TS/25.
MINIMUM=(1,2,4,5,8,9,12,13,16,17,20,21,25)
SETTINGS=('fast_full','fast_mid','fast_soft')


def start(n):
    check(isinstance(n,int) and 0<n<=25,'bad count')
    return (26-n)//2


def spare(n):
    """Last sample midpoint to the next PWM boundary, microseconds."""
    return (25.5-(start(n)+n))*TICK*1.e6


def shift(n):
    return b.SHIFT-((2*start(n)+n)-25)/50.


def average(h):
    # Integral from 0 to 1 of exp(-h*t).
    return -np.expm1(-h)/h


@dataclass(frozen=True)
class Meter:
    duty:float=.50
    latency:float=110.           # center of extra transition, ns
    first:float=1.2              # two low-pass poles and a zero, microseconds
    second:float=.15
    lead:float=1.

    def instants(self):
        w=np.array([.5-.5*self.duty,.5+.5*self.duty])+self.latency*(1.e-9/TS)
        check(w[0]>0. and w[0]<w[1]<1.,'legal centered pulse')
        return w

    def constants(self):
        return np.array([self.first,self.second,self.lead])*1.e-6/TS


@dataclass(frozen=True)
class Plant:
    length:int
    read:float
    scale:float
    decays:np.ndarray
    source:np.ndarray
    measured:np.ndarray
    direct:float
    amp:float
    during:float

    def winding(self,z):
        # z is inverse here. Each state is evaluated at the start of a pulse.
        p=z[None,:]*self.source[:,None]/(1.-self.decays[:,None]*z[None,:])
        point=(p[0]*self.decays[0]+self.source[0])/self.scale
        mean=p[0]*self.amp+self.during
        y=(self.measured@p+self.direct)*self.read
        return mean,point,y


def build(x,model,n,drive):
    """Normalized edges each carry 1/2 of unit small-signal volt seconds.
    Express all three state memories as exponentially decaying impulse sums.
    The first of these, divided by relative L, is actual winding current.
    """
    L,r,*_=b.constants(x,drive)
    sample=(.5+start(n)+np.arange(n))/25.
    first,second,lead=model.constants()
    poles=np.array([r/L,1./first,1./second])
    prod=(np.roll(poles,1)-poles)*(np.roll(poles,2)-poles)
    # Partial fraction expansion of (1+lead*s)/((s*L+r)(1+t1*s)(1+t2*s)).
    coeff=(1.-lead*poles)/(first*second*L*prod)
    at=model.instants()
    future=(1.-at)
    source=np.mean(np.exp(-poles[:,None]*future[None,:]),axis=1)
    measured=np.mean(np.exp(-poles[:,None]*sample[None,:]),axis=1)*coeff
    dt=sample[:,None]-at[None,:]
    transient=np.exp(-poles[:,None,None]*np.maximum(0.,dt)[None,:,:])
    direct=coeff@np.mean(transient*(dt>=0.),axis=(1,2))
    amp=average(poles[0])/L
    during=np.mean(future*average(future*poles[0]))/L
    return Plant(n,x.read,L,np.exp(-poles),source,measured,direct,amp,during)


@lru_cache(maxsize=128)
def phases(n,weights,torque,refine=1):
    f=np.r_[np.geomspace(.5,15.,30*refine,endpoint=False),np.linspace(15.,30000.,2048*refine)]
    z=np.exp(-2j*np.pi*TS*f)
    v=shift(n)
    H=(.5-v+(.5+v)*z)*z
    F=np.polynomial.polynomial.polyval(z,weights) if torque else 0.
    return f,z,H,F


def response(x,p,drive,refine=1):
    check(drive.lag==0 and not drive.outer,'immediate profile')
    _,_,ohm,kp,ki=b.constants(x,drive)
    f,z,H,F=phases(p.length,tuple(drive.taps),x.axis=='q',refine)
    mean,end,read=p.winding(z)
    y=read*z
    D=(1.-z+.5*ohm*(1.+z))*y
    C=kp+ki/(1.-z)
    P=C*y
    issue=P-(H-D)*F
    stage=(P+D*F)/(1.-H*F)
    step=C/(1.+issue)
    return f,issue,stage,step*mean,step*end,step*y


def matrix(x,p,drive):
    """Causal sample-by-sample state with separate issued and physical errors."""
    check(drive.lag==0 and not drive.outer,'fast path only')
    _,_,ohm,kp,ki=b.constants(x,drive)
    taps=drive.taps if x.axis=='q' else (0.,)
    size=3+5+len(taps)-1
    a,b1,c,y,last,integral,prev,older,*history,cmd,d1,d2=np.eye(size+3)
    modes=np.stack((a,b1,c))
    h=shift(p.length)
    residual=(.5-h)*prev+(.5+h)*older-(y-last)-.5*ohm*(y+last)
    service=[residual,*history]
    total=integral+ki*(cmd-y)
    proposal=total+kp*(cmd-y)+np.asarray(taps)@service
    sent=proposal+d1
    u=sent+d2
    after=modes*p.decays[:,None]+p.source[:,None]*u
    read=p.read*(p.measured@modes+p.direct*u)
    state=np.vstack([after,read,y,total,sent,prev,*service[:-1]])
    out=np.vstack([p.amp*a+p.during*u,after[0]/p.scale,proposal,y])
    return state[:,:size],state[:,size:],out[:,:size],out[:,size:]


def evaluate(x,model,n,drive,refine=1):
    p=build(x,model,n,drive)
    f,N,G,S,A,_=response(x,p,drive,refine)
    m=b.lc.metrics(f,N,G,S,A,p.read)
    M,B,C,D=matrix(x,p,drive)
    pole=float(max(abs(np.linalg.eigvals(M))))
    # Step response at k >= 0 via impulse increments. Assemble 32 points
    # at once, independent from the frequency-domain expressions.
    rows=C[:2]
    powers=[M]
    for _ in range(5):
        rows=np.vstack((rows,rows@powers[-1]))
        powers.append(powers[-1]@powers[-1])
    u=B[:,0]
    parts=[]
    for _ in range(20):
        parts.append(rows@u)
        u=powers[-1]@u
    step=(np.cumsum(np.concatenate(parts).reshape(-1,2),axis=0)+D[:2,0])*p.read-1.
    miss=np.flatnonzero(np.max(abs(step),axis=1)>.02)
    end=2+miss[-1] if len(miss) else 1
    good=pole<1. and m['margin']>=45. and m['band']>=1000. and step.max()<=.15 and end<=len(step)-59
    return dict(margin=m['margin'],before=m['issue_margin'],after=m['stage_margin'],
             band=m['band'],pole=pole,overshoot=max(0.,step.max()),settle_ms=end*TS*1000.,
             passed=int(good))
