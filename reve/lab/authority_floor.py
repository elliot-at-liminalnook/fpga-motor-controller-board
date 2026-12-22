"""A dual certificate on achievable output with the original effort envelopes."""
from dataclasses import dataclass
import argparse
import math
import numpy as np
from scipy.optimize import minimize,lsq_linear

from . import joint_theory as theory
from .joint import TAU,cc,receipt,check,Setting

INPUTS=[*theory.INPUTS,theory.__file__,__file__]
ROOT2=np.sqrt(2.)
RATES=[1.,5.,10.,12.5,15.,20.,25.,30.,37.5,40.,50.,60.,75.,100.,150.,175.,200.]


def moments(t,ratio):
    """Indefinite integral of (ratio + sin) times (1, sin, cos)."""
    s,c=math.sin(t),math.cos(t)
    return np.array([ratio*t-c,-ratio*c+.5*(t-s*c),ratio*s+.5*s*s])


def halfspace(v,ratio):
    """Exact average on the arc where v0 + v1 sin + v2 cos is positive."""
    c,y,x=v
    r=math.hypot(x,y)
    if c<=-r:return np.zeros(3)
    if c>=r:return np.array([ratio,.5,0.])
    beta=math.acos(-c/r)
    phi=math.atan2(y,x)
    return (moments(phi+beta,ratio)-moments(phi-beta,ratio))/TAU


@dataclass(frozen=True)
class Grant:
    ratio:float                         # constant bias divided by amplitude
    lower:float
    upper:float
    gain:complex

    def matrix(self):
        a,b=self.gain.real,self.gain.imag
        return np.array([[ROOT2,0.,0.],[0.,2.*a,-2.*b],[0.,2.*b,2.*a]])

    def desired(self):return np.array([ROOT2*self.ratio,1.,0.])

    def best(self,n):
        # Among all admissible controls choose the one attaining the
        # largest projection on this *one* direction.
        A=self.matrix()
        W=halfspace(A.T@n,self.ratio)
        return A@(self.lower*np.array([self.ratio,.5,0.])+(self.upper-self.lower)*W)

    def bound(self,n):
        scale=np.linalg.norm(n)
        if scale<1.e-13:return 0.
        return max(n@(self.desired()-self.best(n))/scale,0.)

    def disk(self):
        middle=.5*(self.lower+self.upper)
        radius=2./np.pi*(self.upper-self.lower)*self.ratio
        return max(0.,abs(1.-middle*self.gain)-abs(self.gain)*radius)

    def certificate(self):
        def cost(n):
            r=self.best(n)-self.desired()
            return n@(.5*n+r),n+r
        seed=self.desired()-self.best(np.array([0.,1.,0.]))
        # Every returned vector gives a lower bound, even if the
        # direction search stops early. Include the disk separately.
        outcome=minimize(cost,seed,jac=True,method='BFGS',options={'gtol':1.e-10,'maxiter':80})
        n=outcome.x
        val=self.bound(n)
        if val<1.e-8:return np.zeros(3),0.,0.
        n=n/np.linalg.norm(n)
        candidate=self.best(n)
        primal=np.linalg.norm(candidate-self.desired())
        check(val<=primal+1.e-9,'dual infeasibility')
        return n,val,primal-val

    def sampled(self,points,lag_s,freq):
        # Each hold starts with the authorized point, is delayed by
        # lag_s, and cannot be changed until the next 2 kHz grant.
        N=int(points)
        check(N>=8 and N==points,'inexact number of samples per period')
        phi=np.arange(N)*TAU/N
        beta=phi+np.pi/N+TAU*freq*lag_s
        target=self.ratio+np.sin(phi)
        factor=np.sinc(1./N)
        m=self.matrix()@np.vstack((np.ones(N),factor*np.sin(beta),factor*np.cos(beta)))/N
        lower=self.lower*target
        upper=self.upper*target
        fit=lsq_linear(m,self.desired(),bounds=(lower,upper),method='bvls',tol=1.e-11,
                       max_iter=5000)
        a=self.desired()-m@fit.x
        norm=np.linalg.norm(a)
        n=a/max(norm,1.e-12)
        exposed=n@m
        cert=n@self.desired()-np.sum(np.maximum(lower*exposed,upper*exposed))
        if norm<1.e-7:return 0.,0.
        check(0<=norm-cert+1.e-10<1.e-5,'invalid hold certificate')
        return max(0.,cert),norm


def rows():
    for label in ('H','P','arm'):
        for case in ('rigid','spring'):
            s=Setting(label,condition=case)
            for f in RATES:
                gain=theory.response(s,f)
                for key,low in [('law',s.eta),('wire',0.)]:
                    grant=Grant(s.bias/s.tone,low,1./s.eta,gain)
                    n,bound,gap=grant.certificate()
                    sampled,primal=grant.sampled(40,.0001,f) if f==50. else (None,None)
                    yield dict(task=label,condition=case,kind=key,Hz=f,gain=abs(gain),
                       phase_deg=np.angle(gain,deg=True),mean=n[0],sine=n[1],cosine=n[2],
                       disk_pct=grant.disk()*100.,certified_pct=bound*100.,
                       projection_gap_pct=gap*100.,
                       held_floor_pct='' if sampled is None else sampled*100.,
                       held_gap_pct='' if primal is None else (primal-sampled)*100.)


def run(record=False):
    data=list(rows())
    for r in data:
        if r['Hz']==50.:print(r)
    output=cc.write('effort_floor',[('certificates',data,False)],record)
    receipt('effort_floor',INPUTS,dict(projections=len(data)),record,output)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    run(**vars(p.parse_args()))
