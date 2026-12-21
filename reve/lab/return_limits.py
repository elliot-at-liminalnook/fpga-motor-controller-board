"""Two loop breaks, sampled constraints and an independent state-space replay."""
from dataclasses import dataclass
from functools import lru_cache
from itertools import product

import numpy as np
from scipy.optimize import minimize

from . import return_path as rp
from .records import check

T=rp.T


@dataclass(frozen=True)
class Regulator:
    hz:float=900.
    exact:bool=True
    split:bool=True

    def gains(self,winding,axis):
        L=winding.Lq if axis=='q' else winding.Ld
        use=L if self.split else min(winding.Ld,winding.Lq)
        ratio=(winding.R+.005)*T/use
        p=(ratio/np.expm1(ratio)) if self.exact else 1.
        return self.hz*2.*np.pi*T*use/L*p


@dataclass(frozen=True)
class Profile:
    regulator:Regulator
    weights:tuple

    def coefficients(self,cell):
        L,r,ohms,_,ki=cell.parameters(self.regulator.hz)
        kp=self.regulator.gains(rp.c.learn.winding(cell.key),cell.axis)
        return L,r,ohms,kp,ki


@dataclass(frozen=True)
class Design:
    hz:int=900
    n:int=16
    low:float=.78
    high:float=1.25
    bound:float=1.24
    span:int=500
    penalty:float=.004
    dc:float=1.


def freq(x,c,f):
    """Return ratios and command response to sampled mean and true current.

    Cut 1 changes drive and its remembered history. Cut 2 changes only the
    physical voltage. Use exp(-j omega T) for one interval of delay.
    """
    z=np.exp(-2j*np.pi*T*f)
    L,r,ohms,kp,ki=c.coefficients(x)
    a,b,u,v,t,s=rp.integrals(L,r,x.wait)
    edge=b*z/(1.-a*z)
    y=x.read*z*((u+t*z)*edge+v+z*s)
    mean=(u+t)*edge+v+s
    H=z*np.polynomial.polynomial.polyval(z,rp.weight())
    D=(.5*ohms*(1.+z)+1.-z)*y
    C=(kp+ki/(1.-z))
    P=C*y
    F=np.polynomial.polynomial.polyval(z,c.weights)
    issue=P-(H-D)*F
    stage=(P+D*F)/(1.-H*F)
    request=C/(1.+issue)
    # The end sample belongs to the same applied pulse as the mean.
    # The state used for the measurement equations is its starting edge.
    return issue,stage,request*mean,request*edge/z,request*y,P,H,D


def realization(x,c):
    """Slice the winding twice in each update and pass the deferred samples.

    Excitation columns are request, issue (remembered) and stage (unseen).
    Output columns are mean current over the physical tick, final current,
    regulator proposal before injection and sensor value at decision time.
    """
    L,r,ohms,kp,ki=c.coefficients(x)
    n=7+len(c.weights)
    i,rest,y,old,integ,u1,u2,u3,*tail,cmd,issue,stage=np.eye(n+3)
    a=x.wait
    def evolve(before,v,dt):
        change=(v-r*before)*(-np.expm1(-dt*r/L))/r
        return before+change,(dt*v-L*change)/r
    ha,hb,hc=rp.weight()
    innovation=ha*u1+hb*u2+hc*u3-(y-old)-.5*ohms*(y+old)
    queue=[innovation,*tail]
    total=integ+ki*(cmd-y)
    proposal=total+kp*(cmd-y)+np.asarray(c.weights)@queue
    routine=proposal+issue
    voltage=routine+stage
    part,first=evolve(i,voltage,1.-a)
    end,second=evolve(part,voltage,a)
    next_y=x.read*(rest+first)
    step=np.vstack([end,second,next_y,y,total,routine,u1,u2,*queue[:-1]])
    output=np.vstack([first+second,end,proposal,y])
    return step[:,:n],step[:,n:],output[:,:n],output[:,n:]


def moves(x,c,samples=400):
    A,B,U,V=realization(x,c)
    p=np.linalg.eigvals(A)
    first=np.zeros(A.shape[0])
    values=[]
    for _ in range(samples):
        values.append(U@first+V[:,0])
        first=A@first+B[:,0]
    return np.stack(values),p


def envelope(d):
    """Sample nominal and adverse shapes. Each row constrains both cuts."""
    test=Profile(Regulator(d.hz),(0.,))
    f=np.unique(np.r_[np.geomspace(1.,750.,37),np.arange(75.,10001.,50.),10000.])
    ll=[]
    for k,(L,r,read),wait in product(('N34','M83','GBM','MJ'),
            product((d.low,d.high),(.78,1.35),(.99,1.01)),(-.008,.008)):
        x=rp.Cell(k,L,r,read,rp.PRE+wait)
        _,_,_,_,_,P,H,D=freq(x,test,f)
        div=1.+P
        gain=P/div
        risk=(H-D)/div
        ll.extend([np.stack([gain,-risk,risk]),np.stack([gain,D/div,risk])])
    # T=(a+b*F)/(1-c*F). Bound it by constraining the numerator magnitude
    # to at most the target times the real part of the normalized denominator.
    return f,np.transpose(np.asarray(ll),(1,0,2))


def problem(d):
    t=np.arange(d.n)
    f=np.linspace(2.,4*d.span,200)
    lead=1.5+rp.PRE
    C=np.exp(-2j*np.pi*T*np.outer(f,t))
    target=np.exp(2j*np.pi*T*f*lead)/np.sinc(T*f)
    weights=1./(1.+(f/d.span)**6)
    weights/=weights.sum()
    linear=(C.conj().T@(weights*target)).real
    square=(C.conj().T@(C*weights[:,None])).real+d.penalty*np.eye(d.n)
    return linear,square


@lru_cache
def fit(d):
    """Add tangent half-planes only for the worst observed violations."""
    check(0.<=d.dc<=1. and 2<=d.n<=24 and .3<d.low<=1.<=d.high,'fit inputs')
    r,S=problem(d)
    f,(a,b,c)=envelope(d)
    delay=np.exp(-2j*np.pi*T*np.outer(f,np.arange(d.n)))
    rows=[]
    start=np.full(d.n,d.dc/d.n)
    unit=np.ones(d.n)
    for _ in range(150):
        conditions=[dict(type='eq',fun=lambda x:x.sum()-d.dc,jac=lambda x:unit)]
        if rows:
            G=np.asarray(rows)
            conditions.append(dict(type='ineq',fun=lambda x:1.-G@x,jac=lambda x:-G))
        out=minimize(lambda x:x@S@x-2.*r@x,start,jac=lambda x:2*(S@x-r),method='SLSQP',
                     constraints=conditions,options=dict(ftol=3.e-13,maxiter=140))
        check(out.success,f'no sampled fit for {d} after {len(rows)} cuts, {out.message}')
        x=out.x
        F=delay@x
        transfer=a+b*F
        deviation=abs(transfer)-d.bound*(1.-(c*F).real)
        index,code=np.unravel_index(np.argmax(deviation),deviation.shape)
        take=(index,code)
        if deviation[take]<2.e-7:
            return tuple(np.round(x,9).tolist())
        aim=np.conj(transfer[take])/abs(transfer[take])
        divisor=d.bound-(aim*a[take]).real
        check(divisor>0.,'PI alone violates sampled constraint')
        rows.append(((aim*b[take]+d.bound*c[take])*delay[code]).real/divisor)
        start=x
    raise ValueError('cut limit exceeded')
