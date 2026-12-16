"""Independent first compression of a free point mass at a spring.

No commanded effort, housing or arm. Predict exactly when the first
instant of a unilateral linear damper sets the peak. Compare onset ramps
by numerical integration and the coupled drives by their observed speeds.
"""
import argparse
import csv
import math
from itertools import product

from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar,brentq

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,GF
from .reference import rounded


def linear(m,k,d,speed):
    # Dimensionless time is physical time times sqrt(k/m), velocity
    # is scaled by initial velocity and displacement by initial velocity
    # divided by natural frequency. The wall resists compression only.
    need(m>0. and k>0. and d>=0. and speed>0.,"impact signs")
    natural=math.sqrt(k/m)
    z=d/(2.*math.sqrt(m*k))
    if z>=.5:return d*speed,0.
    b=math.sqrt(1.-z*z)
    def response(t):
        x=math.exp(-z*t)*math.sin(b*t)/b
        v=math.exp(-z*t)*math.cos(b*t)-z*x
        return x+2.*z*v,(1.-4.*z*z)*v-2.*z*x
    halt=math.acos(z)/b
    at=brentq(lambda t:response(t)[1],0.,halt) if z else halt
    return speed*math.sqrt(k*m)*response(at)[0],at/natural


def incoming(m,k,d,speed,length=0.):
    need(length>=0. and m>0. and k>0. and d>=0. and speed>0.,"contact onset")
    def resistance(x,v):
        multiplier=min(1.,max(0.,x)/length) if length else 1.
        return k*x+multiplier*d*max(v,0.)
    def f(t,p):return p[1],-resistance(*p)/m
    def hit(t,p):return p[1]
    hit.terminal=True
    hit.direction=-1.
    scale=math.sqrt(m/k)
    y=solve_ivp(f,(0.,5.*scale),[0.,speed],method="DOP853",rtol=2.e-10,
           atol=(1.e-14,1.e-11),max_step=.06*scale,dense_output=True,events=hit)
    need(y.success and len(y.t_events[0])==1,"unresolved compression")
    stop=y.t[-1]
    # Search every local extremum and the knee in the damping law.
    g=lambda t:resistance(*y.sol(t))
    samples=list(y.t)
    if length and y.y[0,-1]>length:
        samples.append(brentq(lambda t:y.sol(t)[0]-length,0.,stop))
        samples.sort()
    values=list(map(g,samples))
    candidates=list(zip(values,samples))
    # At the transition the maximizer falls between the initial value
    # and the first accepted solver step. Refine both boundaries too.
    for i,value in enumerate(values):
        lo,hi=max(0,i-1),min(len(values)-1,i+1)
        if value>=max(values[lo],values[hi]):
            a=minimize_scalar(lambda t:-g(t),bounds=(samples[lo],samples[hi]),
                              method="bounded",options={"xatol":1.e-12})
            candidates.append((-a.fun,a.x))
    peak,t=max(candidates)
    return peak,t,stop,y.y[0,-1]


def grid():
    for m,k,d in product((.005,.01,.045,1.025),(2500.,25000.,100000.),(0.,9.,18.,36.)):
        theory,t=linear(m,k,d,1.)
        numerical,when,stop,depth=incoming(m,k,d,1.)
        need(abs(theory-numerical)<2.e-7 and abs(when-t)<1.e-7,"unilateral damper solution")
        yield rounded(dict(g=1000*m,k=k,d=d,force_at_1_N=theory,
             switch_g=d*d/k*1000.,max_at_us=t*1.e6,hard_stop_ms=stop*1.e3,
             compression_mm=depth*1000.,speed_for_gf_mm_s=1000.*GF/theory,
             maximum_error_uN=1.e6*abs(theory-numerical)),10)


def compare(rows):
    for x in rows:
        if int(x["hit"])<0:continue
        m=(float(x["moving_g"])*.001 or float(x["free_kg"]))
        k=float(x["wall_N_m"])
        d=float(x["wall_drag"])
        speed=float(x["incoming_m_s"])
        rise=float(x["wall_rise_mm"])*.001
        pred,t,stop,depth=incoming(m,k,d,speed,rise)
        need(t<=stop and stop>0.,"bounds")
        yield rounded(dict(case=x["case"],profile=x["profile"],guide=x["guide"],
             mass=m,k=k,drag=d,v=speed,rise_mm=rise*1000.,
             model_N=pred,instant_ms=t*1000.,rest_ms=stop*1000.,
             predicted_mm=depth*1000.,coupled_N=float(x["peak_N"]),
             difference_N=float(x["peak_N"])-pred,observed_ms=x["peak_at_ms"],
             active=x["active"],denied=x["trip"],bottom_mm=x["bottom_mm"]),9)


def main(record):
    save(EVIDENCE/"wrist_limit.csv",tab(list(grid())),record)
    with (EVIDENCE/"wrist_skins.csv").open() as f:
        rows=list(compare(csv.DictReader(f)))
    save(EVIDENCE/"wrist_difference.csv",tab(rows),record)
    print(tab([x for x in rows if x["k"]==25000. and x["profile"]=="fast"]))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
