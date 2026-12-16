"""Independent small-signal stability and frequency test for current trim.

Linear contact or free sliding tip, ideal sine current, one q winding,
constant bus, exact integration over a hold, no saturation or friction.
The eigenvalues are local diagnostics. They cannot clear contact or faults.
"""
import argparse
from dataclasses import dataclass
from functools import lru_cache
from itertools import product

import numpy as np
from scipy.linalg import expm

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE
from .reference import rounded

T=50.e-6
K=.032909
RATIO=8./.035
MOTOR=RATIO*K
J=24.2e-7


@dataclass(frozen=True)
class Point:
    load:float=.045
    drag:float=.5
    spring:float=0.
    r:float=.802
    inductance:float=.000165
    sensor:float=1.
    kt:float=K
    count:int=6
    skip:int=1
    late:int=0


@lru_cache(maxsize=3000)
def matrices(p):
    # States are winding current, speed, optional position, applied
    # voltage and integral of current. The voltage is reset once per hold.
    n=3 if p.spring else 2
    m=J*RATIO**2+p.load
    a=np.zeros((n+2,n+2))
    a[0,0]=-p.r/p.inductance
    a[0,1]=-2./3.*RATIO*p.kt/p.inductance
    a[0,n]=1./p.inductance
    a[1,0]=RATIO*p.kt/m
    a[1,1]=-p.drag/m
    if p.spring:
        a[1,2]=-p.spring/m
        a[2,1]=1.
    a[-1,0]=1.
    # Propagate the complete state basis. Split the six samples across
    # the preceding two holds according to their actual acquisition time.
    B=expm(a*T/p.count)
    power=[np.linalg.matrix_power(B,j) for j in range(p.count+1)]
    step=power[-1][:n,:n+1]
    mean=power[-1][-1,:n+1]/T
    old=np.zeros((2,n+1))
    need(0<=p.skip<p.count and p.late in (0,1),"sample latency")
    for j in range(1+p.skip,1+p.skip+p.count):
        periods,rem=divmod(-j,p.count)
        old[-periods-1]+=p.sensor*power[rem][0,:n+1]/p.count
    return step,mean,old


def close(p,hz=0.,age=1,decay=.020,gain=.38):
    # Exact discrete linear feedback map. The last input is independent
    # target current. Other entries are states available at this boundary.
    step,mean,old=matrices(p)
    n=len(step)
    fields=n+2+p.late+2+age
    eye=np.eye(fields+1)
    measured,carry=eye[n:n+2]
    delayed=eye[n+2:n+2+p.late]
    integral,trim=eye[n+2+p.late:n+4+p.late]
    target=eye[-1]
    history=eye[n+4+p.late:-1]
    compare=delayed[0] if p.late else measured
    error=target+trim-compare
    kp=gain*.790/np.expm1(T*.790/.000165)
    area=integral+gain*.790*error
    u=kp*error+area
    effective=history[-1] if age else target
    extra=(np.exp(-T/decay)*trim - np.expm1(-2.*np.pi*hz*T)*(effective-compare)
           if hz else np.zeros_like(trim))
    inp=np.vstack((eye[:n],u))
    samples=old@inp
    update=np.vstack((step@inp,samples[0]+carry,samples[1],
                      *([measured] if p.late else []),area,extra,
                      *([target,*history[:-1]] if age else [])))
    need(update.shape==eye[:-1].shape,"linear state mapping")
    return update[:,:-1],update[:,-1],mean@inp


def response(p,hz,age,frequency,decay=.020,gain=.38):
    a,b,sense=close(p,hz,age,decay,gain)
    z=np.exp(2j*np.pi*frequency*T)
    v=np.linalg.solve(z*np.eye(len(a))-a,b)
    y=sense[:-1]@v+sense[-1]
    return y


def stability(p,hz,age=1,decay=.020,gain=.38):
    a,b,sense=close(p,hz,age,decay,gain)
    values=np.linalg.eigvals(a)
    mode=values[np.argmax(abs(values))]
    return abs(mode),abs(np.angle(mode))/(T*2.*np.pi)


def comparisons():
    for p,hz,age,f in product((Point(),Point(count=4),Point(spring=7000.),
          Point(spring=100000.),Point(drag=1.,load=100.)),
          (0.,100.,420.,750.),(0,1,2),(5.,25.,50.,100.,200.,450.,900.,1500.,2400.)):
        g=response(p,hz,age,f)
        rho,critical=stability(p,hz,age)
        yield rounded(dict(load_kg=p.load,spring_N_m=p.spring,n=p.count,hz=hz,age=age,
                 input_Hz=f,gain=abs(g),phase_deg=np.angle(g,deg=True),error=abs(1.-g),
                 rms_mA=abs(1.-g)*1400./np.sqrt(2.),radius=rho,mode_Hz=critical),10)


def corners():
    for late,scale,hz,count in product((0,1),(.5,.65,.8,1.,1.2),(0.,100.,420.,750.),(4,6)):
        data=[]
        for r,s,k,m,g in product((.70,1.05),(.98,1.02),(0.,2000.,50000.,200000.),
                                  (.01,.045,.50),(.9,1.1)):
            p=Point(r=r,sensor=s,spring=k,count=count,load=m,late=late,
                    kt=K*g,inductance=.000165*scale)
            data.append((*stability(p,hz),r,s,k,m,g))
        worst=max(data)
        yield rounded(dict(late=late,L=scale,hz=hz,n=count,points=len(data),
            unstable=sum(x[0]>=1. for x in data),high=worst[0],critical_Hz=worst[1],
            r=worst[2],sensor=worst[3],spring_N_m=worst[4],load_kg=worst[5],
            kt_x=worst[6]),10)


def main(record):
    rows=list(comparisons())
    table=list(corners())
    save(EVIDENCE/"trim_linear.csv",tab(rows),record)
    save(EVIDENCE/"trim_corners.csv",tab(table),record)
    print(tab([x for x in table if x["n"]==6 and x["hz"] in (0.,420.)]))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    main(parser.parse_args().record)
