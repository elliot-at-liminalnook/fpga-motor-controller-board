"""20 kHz sensor registration and a 60 kHz candidate winding loop."""
from dataclasses import dataclass,replace
from functools import lru_cache
from itertools import product

import numpy as np
from scipy.optimize import minimize

from . import return_limits as fb,return_path as rp,loop_check as lc
from .records import check

TS=rp.T/3.
SHIFT=.35e-6/TS   # filter group delay for the stationary signal
W=(.5-SHIFT,.5+SHIFT)


@dataclass(frozen=True)
class Fit:
    lag:int
    hz:float
    taps:tuple
    outer:int=0           # 1 uses an unmodeled speed path, always exclude


@dataclass(frozen=True)
class Target:
    lag:int=0
    hz:int=2900
    count:int=20
    band:int=720
    cap:float=1.275
    dc:float=1.
    penalty:float=.0004
    minimum:float=.72
    maximum:float=1.25


def constants(x,d):
    w=rp.c.learn.winding(x.key)
    unit=(w.Lq if x.axis=='q' else w.Ld)/TS
    actual=(w.R*x.R+.005)/unit
    r=(w.R+.005)/unit
    ki=d.hz*2*np.pi*r*TS
    kp=ki/np.expm1(r)
    return x.L,actual,r,kp,ki


def freq(x,d,f):
    # Here x.wait is a fraction of a 16.667 us slot.
    z=np.exp(-2j*np.pi*TS*f)
    L,r,ohm,kp,ki=constants(x,d)
    a,b,u,v,t,s=rp.integrals(L,r,x.wait)
    edge=b*z/(1.-a*z)
    y=x.read*z**(1+d.lag)*((u+t*z)*edge+v+z*s)
    mean=(u+t)*edge+v+s
    H=(W[0]+W[1]*z)*z**(1+d.lag)
    D=(1.-z+.5*ohm*(1.+z))*y
    F=np.polynomial.polynomial.polyval(z,d.taps) if x.axis=='q' else 0.
    C=kp+ki/(1.-z)
    P=C*y
    n=P-(H-D)*F
    loop=(P+D*F)/(1.-H*F)
    u=C/(1.+n)
    return n,loop,u*mean,u*edge/z,u*y,P,H,D


def realization(x,d):
    """Keep the actual remembered voltage separate from the extra drive."""
    L,r,ohm,kp,ki=constants(x,d)
    q=d.taps if x.axis=='q' else (0.,)
    n=6+len(q)+2*d.lag
    i,last,ynew,integ,u1,u2,*queue,cmd,primary,extra=np.eye(n+3)
    if d.lag:
        y,old,u3,*samples=queue
        applied=W[0]*u2+W[1]*u3
        more=[y,u2]
    else:
        y=ynew
        old,*samples=queue
        applied=W[0]*u1+W[1]*u2
        more=[]
    residual=applied-(y-old)-.5*ohm*(y+old)
    previous=[residual,*samples]
    total=integ+ki*(cmd-y)
    regulator=total+kp*(cmd-y)+np.asarray(q)@previous
    sent=regulator+primary
    drive=sent+extra
    def solve(v,dt):
        fraction=np.exp(-r*dt/L)
        end=v*fraction+(1.-fraction)*drive/r
        return end,(dt*drive-L*(end-v))/r
    middle,part=solve(i,1.-x.wait)
    end,finish=solve(middle,x.wait)
    state=np.vstack([end,finish,x.read*(last+part),total,sent,u1,ynew,*more,*previous[:-1]])
    outputs=np.vstack([part+finish,end,regulator,y])
    return state[:,:n],state[:,n:],outputs[:,:n],outputs[:,n:]


def constraints(p):
    frequencies=np.unique(np.r_[np.geomspace(3.,3000.,60),np.arange(220.,30001.,120.),30000.])
    basis=np.exp(-2j*np.pi*TS*np.outer(frequencies,np.arange(p.count)))
    family=Fit(p.lag,p.hz,(0.,))
    parts=[]
    for k,L,R,r,offset in product(('M83','N34','MJ'),(p.minimum,p.maximum),(.78,1.35),
                        (.99,1.01),(-.018,.018)):
        x=rp.Cell(k,L,R,r,SHIFT+offset)
        _,_,_,_,_,P,H,D=freq(x,family,frequencies)
        gain=P/(1.+P)
        impact=(H-D)/(1.+P)
        parts+=[np.stack([gain,-impact,impact]),np.stack([gain,D/(1.+P),impact])]
    return basis,np.transpose(np.asarray(parts),(1,0,2))


@lru_cache
def fit(p):
    """Trade prediction error against a pair of return sensitivity constraints."""
    check(p.lag in (0,1) and 2<=p.count<=64 and .2<=p.dc<=1.,'carrier shape')
    basis,(a,b,c)=constraints(p)
    frequencies=np.linspace(1.,4*p.band,140)
    cost=np.exp(-2j*np.pi*TS*np.outer(frequencies,np.arange(p.count)))
    weights=1./(1.+(frequencies/p.band)**6)
    weights/=weights.sum()
    target=np.exp(2j*np.pi*TS*frequencies*(p.lag+1.5+SHIFT))/np.sinc(frequencies*TS)
    r=(cost.conj().T@(target*weights)).real
    S=(cost.conj().T@(cost*weights[:,None])).real+p.penalty*np.eye(p.count)
    x=np.full(p.count,p.dc/p.count)
    rows=[]
    bounds=[]
    for _ in range(135):
        conditions=[dict(type='eq',fun=lambda v:v.sum()-p.dc,jac=lambda v:np.ones_like(v))]
        if rows:
            A=np.asarray(rows)
            K=np.asarray(bounds)
            conditions.append(dict(type='ineq',fun=lambda v:K-A@v,jac=lambda v:-A))
        sol=minimize(lambda v:v@S@v-2.*r@v,x,jac=lambda v:2*(S@v-r),constraints=conditions,
              method='SLSQP',options=dict(ftol=3.e-13,maxiter=160))
        check(sol.success,sol.message)
        x=sol.x
        F=basis@x
        signal=a+b*F
        miss=abs(signal)-p.cap*(1.-(c*F).real)
        if miss.max()<2.e-7:
            return Fit(p.lag,p.hz,tuple(np.round(x,9).tolist()))
        n,k=np.unravel_index(np.argmax(miss),miss.shape)
        angle=np.conj(signal[n,k])/abs(signal[n,k])
        rows.append(((angle*b[n,k]+p.cap*c[n,k])*basis[k]).real)
        bounds.append(p.cap-(angle*a[n,k]).real)
    raise ValueError('too many cuts')


def profile(x,d,m=1):
    f=np.r_[np.geomspace(.5,15.,25*m,endpoint=False),np.linspace(15.,30000.,4100*m)]
    N,L,a,b,*_=freq(x,d,f)
    r=lc.metrics(f,N,L,a,b,x.read)
    A,B,C,D=realization(x,d)
    roots=np.linalg.eigvals(A)
    pole=max(abs(roots))
    q=d.taps if x.axis=='q' else (0.,)
    memory=max(abs(np.roots(np.r_[1.,np.zeros(d.lag),-np.convolve(W,q)])))
    state=np.zeros(len(A))
    values=np.empty((600,2))
    for k in range(len(values)):
        values[k]=C[:2]@state+D[:2,0]
        state=A@state+B[:,0]
    y=values*x.read-1.
    miss=np.flatnonzero(abs(y).max(axis=1)>.02)
    time=miss[-1]+2 if len(miss) else 1
    good=(not d.outer and pole<1. and memory<1.00001 and r['margin']>=45. and
         r['band']>=1000. and y.max()<=.15 and time<=len(y)-59)
    return dict(**r,pole=pole,memory=memory,high=max(0.,y.max()),settle_ms=time*TS*1000.,
                good=int(good))


def scope():
    for k,axis in product(rp.c.DUTY,('q','u')):
        yield 'nominal',rp.Cell(k,axis=axis,wait=SHIFT)
        for L,R,read,offset in product((.72,1.25),(.78,1.35),(.99,1.01),(-.018,.018)):
            yield 'corner',rp.Cell(k,L,R,read,SHIFT+offset,axis)
        for L,R in product((.52,1.4),(.78,1.35)):
            yield 'outside',rp.Cell(k,L,R,1.,SHIFT,axis)
