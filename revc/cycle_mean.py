"""Estimate rotating-frame current over one centered switching cycle.

The endpoints and actual voltage pulses support an exact integral under
constant electrical speed and a symmetric linear, sinusoidal machine.
No rotor magnet strength, torque command or previous pulse pattern is needed.
"""
import argparse
import cmath
from dataclasses import dataclass,replace
from itertools import product
import math
import numpy as np

from . import winding_cycle as wc
from .held import HERE,EVIDENCE,canonical,digest,data_hash,need
from .baseline import rounded,tab,save


@dataclass(frozen=True)
class Fit:
    R:float=1.
    L:float=1.
    V:float=1.
    speed:float=1.
    shift_ns:float=0.
    known_ns:float=0.
    timer_ns:float=0.
    step_A:float=0.

    def __post_init__(self):
        need(min(self.R,self.L,self.V)>0. and self.timer_ns>=0. and self.step_A>=0.
             and all(math.isfinite(x) for x in vars(self).values()),'Estimator input')


def coefficients(R,L,volts,hz,theta,duty,method='exact',delay=0.):
    """Return endpoint weight and per-leg pulse contribution.

    theta is electrical rotation in radians over one switching period.
    delay is the sampling offset in fractions of a cycle, positive late.
    """
    need(R>0. and L>0. and volts>0 and hz>0 and math.isfinite(theta)
         and np.isfinite(duty).all() and np.min(duty)>=0. and np.max(duty)<=1.
         and 2.*abs(delay)<=1.-np.max(duty),'Pulse or readout outside interval')
    a=R/(L*hz)
    z=complex(a,theta)
    w=volts/(L*hz)
    d=duty
    if method=='exact':
        g=1./(-np.expm1(-z))-1./z
        f=d*np.sinc(theta*d/math.tau)/z
        q=np.sinh(.5*a*d)/(a*cmath.sinh(.5*z))
        return g,w*(f-q*cmath.exp(-z*delay))
    need(method in ('second','fourth') and delay==0.,'Unknown polynomial or phase')
    g=.5+z/12.
    c=(z-z.conjugate()*d*d)/24.
    if method=='fourth':
        g-=z**3/720.
        c+=((3.*(theta**2-a**2)*z.conjugate()*d*d+10.*a*a*z)*d*d-7.*z**3)/5760.
    return g,w*d*c


def project(current,mid,angle):
    """Complex current q - j d, amplitude invariant."""
    return (2./3.)*np.sum(current*np.conjugate(mid),axis=1)*cmath.exp(-1j*angle)


def estimate(i0,i1,mid,width,R,L,bus,hz,angle,mode='exact',delay=0.):
    g,v=coefficients(R,L,bus,hz,angle,width,mode,delay)
    left=project(i0,mid,angle*(delay-.5))
    right=project(i1,mid,angle*(delay+.5))
    return left+g*(right-left)+project(v,mid,0.)


def signals(p,n):
    """Generate the start current and state by summing earlier switching."""
    mid,width,y0=wc.winding(p,n)
    y1=math.exp(-p.a)*y0+p.source(width)
    back=p.emf/p.z
    return mid,width,y0,y1,back


def endpoints(p,obs,shift):
    """Sample either side of the zero vector while all legs remain low."""
    mid,width,y0,y1,back=obs
    need(2.*abs(shift)<1.-width.max(),'A pulse crosses the sampling aperture')
    def current(y,t):
        return math.exp(-p.a*shift)*y-np.real(back*mid*cmath.exp(1j*p.step*(t+shift)))
    return current(y0,-.5),current(y1,.5)


def reconstruct(p,obs,fit=Fit(),mode='exact'):
    mid,width,*_=obs
    i0,i1=endpoints(p,obs,fit.shift_ns*p.hz*1.e-9)
    if fit.step_A:
        i0,i1=(np.rint(i/fit.step_A)*fit.step_A for i in (i0,i1))
    if fit.timer_ns:
        step=fit.timer_ns*1.e-9*p.hz
        width=np.rint(width/step)*step
    return estimate(i0,i1,mid,width,p.axis.Rs*fit.R,p.inductance*fit.L,p.v*fit.V,p.hz,
                    p.step*fit.speed,mode,fit.known_ns*p.hz*1.e-9)


def truth(p,obs,shift=0.,order=6):
    """Integrate the actual instantaneous rotating current at quadrature nodes.

    Uses the propagated phase states before every edge. Independent of the
    endpoint reconstruction and its inferred motor parameters.
    """
    mid,width,start,_,back=obs
    edges=np.sort(np.hstack((.5*(1.-width),.5*(1.+width))),axis=1)
    out=np.zeros(len(width),complex)
    y=start*math.exp(-p.a*shift)
    abscissae,weight=wc.gauss(order)
    clock=np.full(len(out),shift)
    for stop in (*edges.T,np.full(len(out),1.+shift)):
        length=stop-clock
        need(float(length.min())>=-1.e-12,'Partially observed pulse')
        high=(abs(.5*(clock+stop)[:,None]-.5)<.5*width).astype(float)
        goal=(high-high.mean(axis=1)[:,None])*p.v/p.axis.Rs
        u=length[:,None]*abscissae
        leg=goal[:,None,:]+(y-goal)[:,None,:]*np.exp(-p.a*u)[:,:,None]
        ph=mid[:,None,:]*np.exp(1j*p.step*(clock[:,None]+u-.5))[:,:,None]
        i=leg-np.real(ph*back)
        out+=(2./3.)*length*(np.sum(i*np.conjugate(ph),axis=2)@weight)
        y=goal+(y-goal)*np.exp(-p.a*length[:,None])
        clock=stop
    return out


def trials():
    return [
        ('exact',Fit()),('second',Fit()),('fourth',Fit()),
        ('low_R',Fit(R=.80)),('high_R',Fit(R=1.2)),
        ('low_L',Fit(L=.9)),('high_L',Fit(L=1.1)),
        ('low_V',Fit(V=.98)),('high_V',Fit(V=1.02)),
        ('slow',Fit(speed=.95)),('fast',Fit(speed=1.05)),
        ('early',Fit(shift_ns=-24.)),('late',Fit(shift_ns=24.)),
        ('one_tick',Fit(shift_ns=1.e9/168.e6)),('known_late',Fit(shift_ns=24.,known_ns=24.)),
        ('width_tick',Fit(timer_ns=1.e9/168.e6)),('adc',Fit(step_A=.048828125)),
        ('combined',Fit(R=.8,L=1.1,V=.98,speed=1.05,shift_ns=1.e9/168.e6,
                        timer_ns=1.e9/168.e6,step_A=.048828125))
    ]


def compare(p,layout,case,n=243):
    obs=signals(p,n)
    mid,width,*_=obs
    exact=truth(p,obs)
    left,_=endpoints(p,obs,0.)
    raw=project(left,mid,-.5*p.step)
    need(abs(exact.mean().real-wc.evaluate(p,n)['iq_A'])<1.e-7,'Independent integration')
    for label,fit in trials():
        base=truth(p,obs,fit.known_ns*p.hz*1.e-9) if fit.known_ns else exact
        mode=label if label in ('second','fourth') else 'exact'
        measured=reconstruct(p,obs,fit,mode)
        diff=measured-base
        if label in ('exact','known_late'):
            need(abs(diff).max()<1.e-7,'Reconstruction')
        limit=20.+5.*p.amps
        bias=diff.real.mean()*1000.
        yield rounded(dict(layout=layout,gear=int(p.axis.G),Hz=p.hz,speed_rad_s=p.speed,
            L_uH=p.inductance*1.e6,command_A=p.amps,case=case,condition=label,
            current_A=float(base.real.mean()),raw_A=float(raw.real.mean()),
            measured_A=float(measured.real.mean()),bias_mA=float(bias),
            vector_max_mA=float(abs(diff).max()*1000.),
            q_max_mA=float(abs(diff.real).max()*1000.),d_max_mA=float(abs(diff.imag).max()*1000.),
            limit_mA=limit,mean_miss=int(abs(bias)>limit),
            reversal=int(measured.real.mean()*base.real.mean()<0. and abs(base.real.mean())>.005),
            low_half_us=float(1.e6*(1.-width.max())/(2*p.hz))))


def calendar(n=243):
    for gear,(name,hz) in product((8,12),(('buy',15000),('buy',24000),('buy',30000),('region',60000))):
        u=wc.loaded('H',gear,name,9)
        a=replace(u.motor,util=1.-2.4e-6*hz if name=='buy' else u.motor.util)
        for speed,l,(k,i) in product((0.,12.,-12.,24.),(1.,.55),
                                    [('zero',0.),('small',.05),('working',u.i/2),('peak',u.i)]):
            point=wc.Point(a,37.8,hz,i,speed,l)
            if point.margin>=0.:
                yield from compare(point,name,k,n)


def rollup(rows):
    for hz,(code,_) in product((15000,24000,30000,60000),trials()):
        group=[r for r in rows if r['Hz']==hz and r['condition']==code]
        small=[r for r in group if r['command_A']<=.05]
        yield rounded(dict(Hz=hz,condition=code,cases=len(group),small=len(small),
            misses=sum(r['mean_miss'] for r in group),small_misses=sum(r['mean_miss'] for r in small),
            reversed_means=sum(r['reversal'] for r in group),
            small_worst_mean_mA=max(abs(r['bias_mA']) for r in small),
            worst_mean_mA=max(abs(r['bias_mA']) for r in group),
            max_vector_mA=max(r['vector_max_mA'] for r in group),
            shortest_us=min(r['low_half_us'] for r in group)))


def verify(record=False):
    rows=list(calendar())
    grouped=list(rollup(rows))
    need(len(grouped)==72 and len(rows)==len(trials())*256,'Endpoint coverage')
    src=['cycle_mean.py','winding_cycle.py','installed_support.py','actuator.py',
         'evidence/winding-cycle.json']
    doc=dict(inputs=wc.ins.inputs(),trials={k:vars(u) for k,u in trials()},tables={})
    for n in src:
        doc['inputs']['revc/'+n]=digest(HERE/n)
    for name,items in [('observations',rows),('sweep',grouped)]:
        body=tab(items)
        save(EVIDENCE/('cycle-mean-'+name+'.csv'),body,record)
        doc['tables'][name]=data_hash(body.encode())
        print(name,len(items))
    save(EVIDENCE/'cycle-mean.json',canonical(doc),record)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
