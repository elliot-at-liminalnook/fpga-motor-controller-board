"""Independent three-mass impact check and closed-form energy scales."""
import argparse
import math

import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq

from ..baseline import save,tab
from ..held import need
from . import GF,EVIDENCE
from .reference import rounded
from .finger import WORLD,LOOP,DT,FS,balance,run,schedule


def free(speed,mass,stiffness):
    """Compression of a bare mass with no drive, damping or other force."""
    need(speed>=0 and min(mass,stiffness)>0,"impact constants")
    return speed*np.sqrt(mass*stiffness),.5*np.pi*np.sqrt(mass/stiffness)


def reference(motor,body,face,k1,d1,k2,d2,wall,speed):
    # The first maximum always precedes separation. Form a continuous
    # state model independent of the C++ iteration and sample clock.
    need(min(motor,body,face,k1,k2,wall,speed)>0 and min(d1,d2)>=0,"passive fixture")
    incidence=np.array([[1.,-1.,0.],[0.,1.,-1.],[0.,0.,1.]])
    inverse=1./np.array([motor,body,face])[:,None]
    def coefficients(values):
        return -inverse*(incidence.T@np.diag(values)@incidence)
    gen=np.block([[np.zeros((3,3)),np.eye(3)],
                  [coefficients([k1,k2,wall]),coefficients([d1,d2,0.])]])
    state=np.r_[np.zeros(3),np.repeat(speed,3)]
    def exact(t):
        return expm(gen*t)@state
    # Isolate the first change of sign with the highest elastic
    # frequency. Sample the trajectory strictly before any separation.
    rate=np.sqrt(np.max(np.abs(np.linalg.eigvals(gen[3:,:3]))))
    step=.05/rate
    j=1
    while j<12000 and exact(step*j)[-1]>0.: j+=1
    need(j<12000,"impact peak missed")
    peak=brentq(lambda t:exact(t)[-1],step*(j-1),step*j,xtol=1.e-16)
    return float(wall*exact(peak)[2]),peak,exact


def check(mass,wall,refinements=(1,2,4),speed=.009):
    w=dict(v0=speed,magnet=0.,viscous=0.,series=600.,transfer=2.,load_mass=.012,
           face_mass=mass,face_spring=120.,face_dash=.1,pad=1./wall,power=1.)
    rotor=WORLD["inertia"]*(WORLD["ratio"]/WORLD["radius"])**2
    target,limit,exact=reference(rotor,.012,mass,600.,2.,120.,.1,wall,speed)
    count=math.ceil((limit+min(limit*.45,.0004))*FS)
    desired=schedule(count*DT)
    j=max(1,round(limit*FS))
    visible=exact(j*DT)[2]>0.
    for refine in refinements:
        # For very stiff examples the first peak may precede any
        # actuator tick. The substep maximum is still recorded.
        h=DT/(LOOP["samples"]*refine)
        if h*math.sqrt(wall/mass)>=1.:
            continue
        r=run(desired,w|dict(refine=refine),dict(drive=0.,command=0.))
        sample=r[j-1]
        observed=np.array([sample.x,sample.carrier,sample.finger,
                           sample.v,sample.carrier_speed,sample.speed])
        delta=observed-exact(j*DT)
        approx=max(r.peak)
        yield rounded(dict(face_mg=mass*1.e6,wall_N_m=wall,speed_mm_s=speed*1.e3,
                refine=refine,h_us=h*1.e6,peak_us=limit*1.e6,
                isolated_gf=free(speed,mass,wall)[0]/GF,
                exact_gf=target/GF,simulated_gf=approx/GF,
                peak_error_pct=100.*(approx-target)/target,
                position_nm=1.e9*max(abs(delta[:3])) if visible else None,
                speed_um_s=1.e6*max(abs(delta[3:])) if visible else None,
                residual_pJ=max(abs(balance(r)))*1.e12),8)


def matrix():
    for m in (.00004,.00015,.0004):
        for k in (10000.,30000.,250000.):
            yield from check(m,k,refinements=(1,2,4,8))


def main(record=False):
    rows=list(matrix())
    need(len(rows)==36 and max(abs(r["peak_error_pct"]) for r in rows if r["refine"]==8)<.1,
         "cover impact convergence")
    save(EVIDENCE/"impact.csv",tab(rows),record)
    print(tab([r for r in rows if r["refine"]==8]))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
