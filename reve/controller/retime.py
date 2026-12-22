"""Prepare a trajectory proposal on the host. Never change an active grant."""
from dataclasses import dataclass
from .identify import require,Refusal
import numpy as np

DT=.0005


@dataclass(frozen=True)
class Plan:
    position:np.ndarray        # includes the arrival point
    seconds:float
    predicted_A:float
    maximum_speed:float
    maximum_accel:float


def quintic(knots,spacing,t):
    """Angle, speed and acceleration at t. Each knot specifies all three."""
    n=len(knots)-1
    require(knots.shape==(n+1,3) and 2<=n<=1000 and t.ndim==1 and len(t)<=4001
            and 0.<spacing<=.05 and np.isfinite(knots).all() and np.isfinite(t).all()
            and t.min()>=0. and t.max()<=n*spacing+1.e-9,
            'Check the segment samples, timestamps, dimensions and units.')
    index=np.clip(np.floor(t/spacing).astype(int),0,n-1)
    u=t/spacing-index
    p,v,a=knots[index].T
    x,y,z=knots[index+1].T
    b=v*spacing
    c=a*spacing**2*.5
    d=x-p-b-c;e=y*spacing-b-2*c;f=z*spacing**2-2*c
    alpha=10*d-4*e+.5*f
    beta=-15*d+7*e-f
    gamma=6*d-3*e+.5*f
    return np.column_stack((
        p+u*(b+u*(c+u*(alpha+u*(beta+u*gamma)))),
        (b+u*(2*c+u*(3*alpha+u*(4*beta+5*gamma*u))))/spacing,
        (2*c+u*(6*alpha+u*(12*beta+20*gamma*u)))/spacing**2))


def profile(knots,spacing,ticks,edge):
    require(type(ticks)is int and 100<=ticks<=3800 and 0.<=edge<=.25
            and abs(knots[0,1])+abs(knots[-1,1])<1.e-6,
            'Use a complete rest-to-rest trajectory within the reviewed duration.')
    u=np.arange(ticks+1,dtype=float)/ticks
    s=u.copy()
    first=np.ones_like(s);second=np.zeros_like(s)
    if edge>0.:
        f=np.minimum(u,1.-u)
        take=f<edge
        phase=np.pi*f[take]/edge
        tail=.5*(f[take]-edge*np.sin(phase)/np.pi)
        reverse=u[take]>.5
        s=(s-edge*.5)/(1.-edge)
        s[take]=np.where(reverse,1.-tail/(1.-edge),tail/(1.-edge))
        first[take]=.5*(1.-np.cos(phase))
        first/=1.-edge
        second[take]=np.where(reverse,-1.,1.)*.5*np.pi*np.sin(phase)/(edge*(1.-edge))
    initial=spacing*(len(knots)-1)
    ratio=initial/(ticks*DT)
    vals=quintic(knots,spacing,initial*np.clip(s,0.,1.))
    vals[:,2]=vals[:,2]*(ratio*first)**2+vals[:,1]*ratio*second/(ticks*DT)
    vals[:,1]*=ratio*first
    return vals


def proposal(knots,spacing,observed,K,command_A,share,edge,initial_ticks,latest_ticks):
    require(not observed.reason() and np.isfinite([observed.inertia,observed.sliding,
            observed.bias,observed.viscous,observed.condition,observed.residual,
            observed.validation,K,command_A]).all() and
            .005<=K<=1. and .1<=command_A<=12. and .4<=share<=.9
            and type(initial_ticks)is int and type(latest_ticks)is int and
            100<=initial_ticks<=latest_ticks<=3800 and initial_ticks%20==0,
            'Review the fitted mechanism, available current and fixed arrival constraints.')
    for n in range(initial_ticks,latest_ticks+1,initial_ticks//20):
        q=profile(knots,spacing,n,edge)
        p,v,a=np.abs(q).T
        # Bound summands separately. The speed-dependent terms never
        # reduce the predicted headroom by opposing the acceleration.
        need=(observed.inertia*a+abs(observed.viscous)*v+
              abs(observed.sliding)+abs(observed.bias))/K
        if (max(need)<=command_A*share and max(p)<=.85 and max(v)<=22.
              and max(a)<=650. and np.max(abs(np.diff(q[:,0])))<=.035):
            q.setflags(write=False)
            return Plan(q,n*DT,max(need),max(v),max(a))
    raise Refusal('The motion needs more time or less load. Keep the original current limit.')
