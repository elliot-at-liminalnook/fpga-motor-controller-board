"""Small-signal return at a break after the controller, before replay.
The current controller, issued pulse model and winding share one tick edge.
This is a linear single-axis screen, not certification of the rotating system.
"""
from dataclasses import dataclass
from itertools import product
import numpy as np

from . import couple as c

T=c.s.T
PRE=1./3.+.007
MODES=('nominal','gentle','fast')


@dataclass(frozen=True)
class Cell:
    key:str
    L:float=1.
    R:float=1.
    read:float=1.
    wait:float=PRE
    axis:str='q'

    def parameters(self,hz=1100.):
        w=c.learn.winding(self.key)
        unit=(w.Lq if self.axis=='q' else w.Ld)/T
        ohm=(w.R+.005)/unit
        r=(w.R*self.R+.005)/unit
        scale=hz*2*np.pi*T
        kp=scale*min(w.Lq,w.Ld)/(unit*T)
        ki=ohm*scale
        return self.L,r,ohm,kp,ki


def integrals(L,r,wait):
    """Each state interval contributes y=a*i0+b*u to the average."""
    rate=r/L
    t=1.-wait
    first=-np.expm1(-rate*t)/rate
    all_=-np.expm1(-rate)/rate
    second=all_-first
    return np.exp(-rate),all_/L,first,(t-first)/r,second,(wait-second)/r


def weight():
    # Last record plus previous record. The pulse center is invariant.
    up1=(PRE+1./6.)*2./3.+1./9.
    up2=(PRE+1./6.)/3.-1./9.
    return 2./3.-up1,1./3.-up2+up1,up2


def gains(a,b,h):
    """Speed forecast transfer from raw electrical travel in z^-1."""
    return np.array([a+h*b,b-a-h*b]),np.array([1.,a+b-2.,1.-a])


def freq(x,f,hz=1100.):
    """Response to a one-tick rectangular pulse in normalized volts."""
    L,r,ohm,kp,ki=x.parameters(hz)
    z=np.exp(-2j*np.pi*T*np.asarray(f))
    a,b,u,v,t,s=integrals(L,r,x.wait)
    i=b*z/(1.-a*z)
    y=x.read*z*((u+t*z)*i+v+z*s)
    applied=sum(c0*z**j for j,c0 in enumerate(weight(),1))
    resistance=.5*ohm*(1.+z)
    flux=1.-z
    residual=applied-(resistance+flux)*y
    ref=kp+ki/(1.-z)
    return ref*y,residual,y,ref,i


def response(x,f,alpha,beta,lead,hz=1100.):
    z=np.exp(-2j*np.pi*T*np.asarray(f))
    k,l=gains(alpha,beta,lead)
    G=(k[0]+k[1]*z)/(1.+l[1]*z+l[2]*z*z)
    loop,residual,y,ref,i=freq(x,f,hz)
    return loop-G*residual


def matrix(x,alpha,beta,lead,hz=1100.,mode=1):
    """State-space implementation independent of rational functions.
    At update k the shaft is stationary. The last full tick's voltage
    remains available in v1, with v2 and v3 for the triangular kernel.
    Inputs are request, unmodeled voltage, then post-controller injection.
    """
    L,r,ohm,kp,ki=x.parameters(hz)
    A,B,U,V,X,Y=integrals(L,r,x.wait)
    h,j,k=weight()
    # old current, partial integral, measurement, preceding measurement,
    # integrated error, three voltage commands, last estimate and slope
    i,s,y,yold,m,v1,v2,v3,g,d,target,noise,cut=np.eye(13)
    dv=h*v1+j*v2+k*v3-(y-yold)-.5*ohm*(y+yold)
    diff=dv-(g+d)
    rate=(g+d+alpha*diff)*mode
    accel=(d+beta*diff)*mode
    m=m+ki*(target-y)
    out=m+kp*(target-y)+rate+lead*accel
    drive=out+cut
    voltage=drive+noise
    w=x.read*(s+U*i+V*voltage)
    state=np.vstack([A*i+B*voltage,X*i+Y*voltage,w,y,m,drive,v1,v2,rate,accel])
    return state[:,:10],state[:,10:],out[:10],out[10:]


def probes(cell,alpha,beta,ahead,hz=1100.,mode=1):
    M,N,r,t=matrix(cell,alpha,beta,ahead,hz,mode)
    poles=np.linalg.eigvals(M)
    v=poles[np.argmax(np.abs(poles))]
    return float(abs(v)),float(abs(np.angle(v))/(2*np.pi*T))


def trial(x,a,b,h,n=160,hz=1100.,mode=1):
    M,N,r,t=matrix(x,a,b,h,hz,mode)
    vals=np.empty((n,10))
    v=np.zeros(10)
    for k in range(n):
        v=M@v+N[:,0]
        vals[k]=v
    return vals
