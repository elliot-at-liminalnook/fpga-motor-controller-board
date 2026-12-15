"""Test transfer off the table with two simulated fingers.

Numbers apply per normal contact, or to the arm if a motion is specified.
The first verification uses a spring and constrained vertical point mass.
The second retains both motors, sampled feedback, friction and pad histories.
"""
import argparse
import math

import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,GF
from .finger import FS, DT, schedule, balance
from .reserve import fixture, CENTER, FIRST, spectrum
from .pinch import Finger,path,simulate
from .reference import rounded

MASS=.330
K=4600.
F=4.
MU=.5
G=1000.*GF
INITIAL=.18
SENSOR=dict(range_N=29.42,signal_uV=10000.)
BASE_PAD=dict(kind=2.,stiffness=K,kinetic=.85,drag=2.5)
SEED=583133
IDS=(5,13)


def machine(i,law=FIRST,stage=CENTER,skin=None,seed=SEED,**changes):
    w=fixture(i,stage,seed=seed)|SENSOR|changes
    return Finger(w,law,BASE_PAD if skin is None else skin,spectrum(i,True,seed))


def time(duration):
    return np.arange(round(duration*FS))*DT


def smooth(x,order=3):
    u=np.clip(x,0.,1.)
    if order==3: return u*u*(3.-2.*u)
    need(order==5,"motion order")
    return u**3*(10.+u*(-15.+6.*u))


def staged(order=5,takeup=.00035,prep=.05,span=.32,total=.02,initial=INITIAL,duration=.75):
    t=time(duration)+DT-initial
    need(span>prep>=0. and (prep or not takeup) and initial+span<=duration,"movement timing")
    rise=takeup*smooth(t/prep) if prep else 0.
    return rise+(total-takeup)*smooth((t-prep)/(span-prep),order)


def command(duration,normal,initial=.02):
    return schedule(duration,target=initial+(normal-initial)*smooth(time(duration)/.12))


def lift(trajectory,axes,normal=F,mass=MASS,mu=MU,refine=1,side=0.,down=0.):
    duration=len(trajectory)*DT
    u=command(duration,normal)
    v=path(duration,lift=trajectory,mu_a=mu,mu_b=mu,side=side,down=down)
    return simulate(*axes,v,dict(translation=1.,mass=mass,refine=refine),(u,u))


def first(event):
    i=np.flatnonzero(event)
    return int(i[0]) if len(i) else None


def metrics(g,initial=INITIAL):
    left,right,o=g
    a=first(o.height>0.)
    def at(index):
        return (DT*(index+1)-initial)*1.e3 if index is not None else None
    finger=[left,right]
    peak=lambda key:max(np.max(np.abs(q[key])) for q in finger)
    travel=max(peak("x"),peak("finger"))
    speed=np.diff(o.lift,prepend=0.)*FS
    slip=np.maximum(abs(o.slip_a),abs(o.slip_b))
    def impulse(s):
        return np.sum(abs(np.diff(s,prepend=0.)))
    area=max(impulse(o.slip_a),impulse(o.slip_b))
    return rounded(dict(final_height_mm=o.height[-1]*1.e3,
                max_slip_mm=np.max(slip)*1.e3,total_slip_mm=area*1.e3,
                lift_ms=at(a),bulk_motion_ms=at(first(slip>1.e-6)),
                patch_motion_ms=at(first(np.maximum(abs(o.delta_a),abs(o.delta_b))>40.e-6)),
                lift_speed_mm_s=1.e3*speed[a] if a is not None else None,
                max_speed_mm_s=1.e3*np.max(abs(speed)),max_accel=np.max(abs(np.diff(speed)))*FS,
                max_shear_N=max(np.max(abs(o.shear_a)),np.max(abs(o.shear_b))),
                max_normal_N=peak("peak"),max_phase_A=peak("max_amp"),
                switch_stop=int(peak("digital")),over=int(peak("over")),
                travel_mm=travel*1.e3,travel_ok=int(travel<=.008),
                cross_mm=np.max(abs(o.center))*1.e3,
                average_copper_W=sum(q.heat[-1] for q in finger)*FS/len(o),
                cross_residual_uJ=1.e6*max(abs(o.cross_J)),
                motor_residual_uJ=1.e6*max(max(abs(balance(q))) for q in finger),
                vertical_residual_nJ=1.e9*max(abs(o.balance_J)),
                moving_arm_mJ=1.e3*o.arm_J[-1],friction_mJ=1.e3*o.heat_J[-1],
                stored_mJ=1.e3*o.vertical_J[-1]),8)


def tests():
    a,b=[machine(i) for i in IDS]
    for label,order,s,pr in (("direct",3,0.,0.),("smooth",5,0.,0.),
              ("short",5,.000315,.05),("transfer",5,.000350,.05),
              ("late",5,.000350,.075),("high",5,.000380,.05)):
        for refine in ((1,2,4,8) if label in ("direct","transfer") else (1,)):
            y=lift(staged(order,s,pr),[a,b],refine=refine)
            yield dict(method=label,refine=refine,takeup_mm=s*1.e3,duration_ms=pr*1.e3,**metrics(y))


def boundary(Ktot,m,capacity,g=G):
    """Constant handle speed, linear dry contact and no damping.

    At lift-off the object has zero velocity. The speed mismatch becomes
    oscillatory traction of amplitude speed*sqrt(Ktot*m). This formula
    applies only if no slip occurred during takeup.
    """
    need(m>0 and Ktot>0 and capacity>m*g,"insufficient grip")
    return (capacity-m*g)/math.sqrt(Ktot*m)


def analytic():
    free=Finger(dict(magnet=0.),dict(drive=0.),dict(stiffness=K,drag=0.))
    critical=boundary(2.*K,MASS,2.*MU*F)
    out=[]
    for ratio in (.8,.999,1.001,1.1,2.):
        speed=ratio*critical
        slope=MASS*G/(2.*speed*K)
        predicted=None if ratio<=1. else slope+math.asin(1./ratio)*math.sqrt(MASS/(2.*K))
        v=path(.08,lift=speed*(time(.08)+DT),load_a=F,load_b=F,mu_a=MU,mu_b=MU)
        z=simulate(free,free,v,dict(mass=MASS,isolated=1.)).block
        # Support depends on interval mean traction, centered half
        # a frame before the reported pose. Interpolate those two
        # samples and retain the original position detection time too.
        j=first(z.height>0.)
        total=z.shear_a+z.shear_b
        need(j is not None and j>0 and total[j-1]<=MASS*G<total[j],"force crossing")
        lift0=DT*(j-.5+(MASS*G-total[j-1])/(total[j]-total[j-1]))
        observed=(j+1)*DT
        slip0=first(z.slip_a>1.e-10)
        event=None if slip0 is None else (slip0+1)*DT
        need(abs(lift0-slope)<.01*DT and ((event is None)==(predicted is None)),"release event")
        need(.49*DT<observed-slope<1.51*DT,"support timing")
        if event is not None: need(abs(event-predicted)<DT,"slip time")
        out.append(rounded(dict(speed_mm_s=speed*1.e3,critical_mm_s=critical*1.e3,
                    analytic_lift_ms=slope*1.e3,lift_ms=lift0*1.e3,position_ms=observed*1.e3,
                    analytic_slip_ms=None if predicted is None else 1.e3*predicted,
                    slip_ms=1.e3*event if event is not None else None,
                    peak_N=max(z.shear_a),residual_nJ=1.e9*max(abs(z.balance_J))),8))
    return out


def main(record=False):
    for name,values in (("constant_speed",analytic()),("transfer",list(tests()))):
        save(EVIDENCE/(name+".csv"),tab(values),record)
        print(tab(values[:3]))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(ap.parse_args().record)
