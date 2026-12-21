"""Fit finite causal speed extrapolation while limiting positive feedback."""
from dataclasses import dataclass
from itertools import product
from functools import lru_cache
import numpy as np
from scipy.optimize import minimize

from .return_path import T,PRE,freq,Cell,c,weight,integrals
from .records import check


@dataclass(frozen=True)
class Design:
    n:int=16
    band:int=700
    hf:float=.004
    margin:float=.42
    hz:float=1100.
    cap:float=1.85
    light:float=.50
    heavy:float=1.4


def cells(d):
    for key,small,R,read in product(c.DUTY,(True,False),(.78,1.35),(.99,1.01)):
        yield Cell(key,d.light if small else d.heavy,R,read,
              PRE+(-.008 if small else .008))


def delay_lines(t,f):
    return np.exp(-2j*np.pi*T*np.outer(f,t))


@lru_cache
def envelope(d):
    f=np.linspace(20.,10000.,180)
    phases=delay_lines(np.arange(d.n),f)
    risks=[]
    for x in cells(d):
        loop,res,*_=freq(x,f,d.hz)
        risks.append(res/(1.+loop))
    # Limit the projection toward -1 rather than a large fixed disk.
    pos=np.real(np.array(risks)[:,:,None]*phases).reshape(-1,d.n)/(1.-d.margin)
    # Cap high-frequency voltage noise transfer on a circumscribed polygon.
    sides=12
    cap=np.exp(2j*np.pi*np.arange(sides)/sides)
    z=np.real(cap[:,None,None]*phases).reshape(-1,d.n)/d.cap
    return np.vstack([pos,z])


def fit(d):
    f=np.linspace(1.,d.band*2.5,130)
    delay=np.arange(d.n)
    desired=delay_lines([-1.-.5-PRE],f)[:,0]/np.sinc(f*T)
    wt=1./(1.+(f/d.band)**6)
    transfer=delay_lines(delay,f)
    A=(transfer.conj().T@(transfer*wt[:,None])).real/wt.sum()
    u=(transfer.conj().T@(desired*wt)).real/wt.sum()
    I=A+d.hf*np.eye(d.n)
    # Enforce unit DC and the correct sign for a slope. Allow forecast
    # error on a slope when the constraints would amplify high frequencies.
    unit=np.ones(d.n)
    prior=1./d.n*unit
    Q=envelope(d)
    active=[]
    for _ in range(95):
        conditions=[dict(type='eq',fun=lambda x:x.sum()-1.,jac=lambda x:unit)]
        if active:
            H=Q[active]
            conditions.append(dict(type='ineq',fun=lambda x:1.-H@x,jac=lambda x:-H))
        solve=minimize(lambda x:x@I@x-2.*u@x,prior,jac=lambda x:2.*(I@x-u),
                       method='SLSQP',constraints=conditions,options=dict(ftol=1.e-12,maxiter=200))
        check(solve.success,solve.message)
        v=solve.x
        harm=Q@v
        if max(harm)<1.+1.e-8:
            return tuple(float(x) for x in np.round(v,8))
        idx=int(np.argmax(harm))
        check(idx not in active,'optimizer loop')
        active.append(idx)
        prior=v
    raise ValueError('did not meet all sampled constraints')


def matrix(x,taps,hz=1100.):
    """Exact state transition of the delayed scalar system with a queue."""
    L,r,ohm,kp,ki=x.parameters(hz)
    h,j,k=weight()
    a,b,u,v,t,s=integrals(L,r,x.wait)
    i,last,meas,old,total,v1,v2,v3,*history=np.eye(7+len(taps))
    innovation=h*v1+j*v2+k*v3-(meas-old)-.5*ohm*(meas+old)
    horizon=[innovation,*history]
    output=np.asarray(taps)@np.asarray(horizon)
    integral=total-ki*meas
    next_v=output-kp*meas+integral
    read=x.read*(last+u*i+v*next_v)
    return np.vstack([a*i+b*next_v,t*i+s*next_v,read,meas,integral,next_v,v1,v2,*horizon[:-1]])
