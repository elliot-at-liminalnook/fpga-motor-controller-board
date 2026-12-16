"""Predict the error of two phase-current samples for a stationary motor."""
import argparse
from contextlib import nullcontext
import math

import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,GF
from .reference import rounded
from .clock_steps import EDGES
from . import clocked,finger

PERIOD=1./60000.
ARM=1./42.e6
FPGA=1./36.e6
MOTOR=8.*.032909/.035


def ideal(ratio,sense,delay,voltage=12.,r=.79,l=.000165):
    """Independent RL circuit and one-pole sensor in continuous time.

    Subtract the exact DC solution. Solve for two decaying modes in
    periodic steady state, then evaluate at both measurement times.
    No dead time, sample rounding, pole charge, driver resistance or
    rotating back electromotive force in this reference.
    """
    t=l/r
    need(.08<=ratio<=.92 and 0.<sense<.2*t and abs(delay)<PERIOD,"reference domain")
    on,off=PERIOD*ratio,PERIOD*(1.-ratio)
    peak=voltage*(1.-ratio)/r
    base=-voltage*ratio/r
    def advance(pair,end,h):
        x,y=pair
        a,b=math.exp(-h/t),math.exp(-h/sense)
        return (end+(x-end)*a,
                end+(y-end)*b+(x-end)*t/(t-sense)*(a-b))
    # Solve the affine one-period map directly, not by integrating frames.
    def turn(pair):
        return advance(advance(pair,peak,on),base,off)
    f,g=turn((0.,0.))
    x=f/(-math.expm1(-PERIOD/t))
    y=(g+x*t/(t-sense)*(math.exp(-PERIOD/t)-math.exp(-PERIOD/sense)))/(-math.expm1(-PERIOD/sense))
    start=x,y
    need(max(abs(a-b) for a,b in zip(start,turn(start)))<1.e-10,"periodic closure")
    center=advance(start,peak,on)
    def sample(when):
        u=when%PERIOD
        return advance(start,peak,u)[1] if u<on else advance(center,base,u-on)[1]
    return .5*(sample(on/2.+delay)+sample(on+off/2.+delay))


def predict(q,angle,lag_us,time_us,r=.79,l=.000165,bus=12.):
    d=np.array([-math.sin(angle-j*math.tau/3) for j in range(3)])
    level=q*d*r/bus
    duty=.5+level-.5*(max(level)+min(level))
    est=[ideal(x,lag_us*1.e-6,time_us*1.e-6,bus,r,l) for x in duty]
    return 2./3.*np.dot(d,est)


def shaft(q,angle,lag_us,time_us,settings=None,world=None,seconds=.025):
    w=EDGES|dict(dry=100.,magnet=0.,sigma_deg=0.,shape_deg=0.,third_deg=0.,
                 commutation=angle,lag_us=lag_us,sample_phase=time_us*2.e-6/PERIOD)
    if world:w.update(world)
    c=dict(drive=2.,factor=MOTOR,origin=angle)
    if settings:c.update(settings)
    u=finger.schedule(seconds,current=q)
    y=finger.run(u,w,c)
    need(not np.any(y.digital) and not np.any(y.x),"free shaft or current fault")
    return y[round(.005*finger.FS):]


def locked(q,angle,lag_us,time_us,settings=None,world=None,seconds=.025):
    v=shaft(q,angle,lag_us,time_us,settings,world,seconds)
    return rounded(dict(target_A=q,angle_deg=math.degrees(angle),lag_us=lag_us,delay_us=time_us,
            bias_mA=1000.*np.mean(v.q_adc-v.q),
            motor_error_mA=1000.*(np.mean(v.q)-q),
            ripple_mA=1000.*np.std(v.q),
            peak_mA=1000.*max(abs(v.q-q)),
            d_mA=1000.*np.mean(v.d_adc),
            closest_ns=min(v.edge_margin_ns),margin_pct=100.*np.mean(v.close_samples)/6.),9)


def quantized(ctrl,lag_us):
    # Extra time to the digital edge and charge transfer depends on
    # current direction. Use one half of the gate spacing as a proposal.
    tick=FPGA if ctrl=="RTL" else ARM
    clock=2.5*FPGA if ctrl=="RTL" else 0.
    delay=lag_us*1.e-6+14.e-9+clock+EDGES["dead"]*.5
    return round(delay/tick)*tick*1.e6


def profiles():
    for code,context in (("C",nullcontext()),("RTL",clocked.rtl())):
        with context:
            for angle in (math.pi/2.,math.radians(21.),math.radians(-35.)):
                for lag in (.30,.80,1.30):
                    for q in (.012,.5,1.4,-1.4):
                        for name,delay in (("timer",0.),("half",1.e6*PERIOD*.25),
                                    ("fixed",quantized(code,.8)),("known",quantized(code,lag))):
                            t=(2.5*FPGA if code=="RTL" else 0.)+14.e-9+EDGES["dead"]*.5
                            analytic=predict(q,angle,lag,delay-t*1.e6)
                            r=locked(q,angle,lag,delay)
                            yield rounded(dict(controller=code,timing=name,model_mA=1000.*analytic,
                                residual_mA=r["bias_mA"]-1000.*analytic,**r),8)


def summary(rows):
    for ctrl in ("C","RTL"):
        for mode in ("timer","half","fixed","known"):
            group=[r for r in rows if r["controller"]==ctrl and r["timing"]==mode]
            def v(k):return np.array([r[k] for r in group])
            e=abs(v("bias_mA"))
            yield rounded(dict(controller=ctrl,timing=mode,n=len(e),
                median_mA=np.median(e),worst_mA=max(e),worst_gf=max(e)*MOTOR*.001/GF,
                current_mA=max(abs(v("motor_error_mA"))),
                median_model_mA=np.median(abs(v("residual_mA"))),max_model_mA=max(abs(v("residual_mA"))),
                worst_margin_ns=min(v("closest_ns")),near=sum(v("margin_pct")>0.)),8)


def main(record):
    data=list(profiles())
    rows=list(summary(data))
    print(tab(rows))
    save(EVIDENCE/"clock_phase.csv",tab(rows),record)
    save(EVIDENCE/"clock_phase_cases.csv",tab(data),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
