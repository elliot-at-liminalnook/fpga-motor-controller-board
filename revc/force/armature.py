"""Independent static balances of the nonlinear moving coil and the two lever arms."""
from dataclasses import replace
import argparse

import numpy as np
from ..held import need
from ..baseline import save,tab
from . import EVIDENCE
from .linkage import BALANCED,TB,ARC,SEAT,FIRM
from .voice import fixture
from .finger import FS,run,balance,schedule
from .reference import rounded


def equilibrium(w,approach,u,friction):
    """One scalar unknown. Positive approach closes the gap at the object.
    At rest the scale and the external load carry the same force F.
    With rod effort R, F*D = approach + U*R and z = V*R - U*F.
    """
    g,r=w["voice_ratio"],w["voice_pad"]
    kt,kp=w["series"],w["face_spring"]
    d=1./kt+1./kp+1./w["beam_k"]+w["pad"]
    v=g*g/kt+r*r/kp+1./w["rod_k"]
    a=g/kt+r/kp
    def contact(rod):
        f=(approach+a*rod)/d
        return f,v*rod-a*f
    def difference(rod):
        f,z=contact(rod)
        x=z/w["voice_span"]
        stiffness=w["voice_k"]*(1.+w["voice_cubic"]*x**2)
        offset=w["voice_shift"]
        local=(1.+w["voice_fade"]*offset**2)/(1.+w["voice_fade"]*(x-offset)**2)
        motor=w["voice_BL"]*u*local/w["voice_ohm"]
        return rod+friction+z*stiffness-motor
    lo,hi=-2.,2.
    need(difference(lo)<0. and difference(hi)>0.,"root not bracketed")
    for _ in range(59):
        mid=(hi+lo)*.5
        if difference(mid)<0.:lo=mid
        else:hi=mid
    f,z=contact((hi+lo)*.5)
    need(f>0. and abs(z)<w["voice_span"],"static fixture range")
    return f,z


def evaluate(guide,volts,refine=1):
    a=replace(SEAT,drag=guide) if guide else ARC
    w,c=fixture(BALANCED,refine=refine)
    distance=.00255
    n=round(.36*FS)
    t=np.arange(n)/FS
    q=np.sin(.5*np.pi*np.minimum(1.,t/.16))**2
    x=schedule(n/FS,surface=-distance*q,voice_V=volts*q)
    a.apply((x,w,c,None,dict(seed=1,i=0)),FIRM)
    y=run(x,w,c,np.zeros((3,512)))
    # Bound hysteresis without assuming which slip branch the solver picked.
    p=[equilibrium(w,distance,volts,f) for f in (-guide,guide)]
    force=[v[0] for v in p]
    arm=[v[1] for v in p]
    def outside(x,z):
        return max(0.,min(z)-x,x-max(z))
    compression=y.actual[-1]
    e=outside(compression,force)
    z=outside(y.aux_x[-1],arm)
    need(not np.any(y.x) and max(y.aux_stroke)<TB.span and not np.any(y.over),"fixture")
    return rounded(dict(slide_mN=1000.*guide,V=volts,refine=refine,
        actual_N=compression,min_N=min(force),max_N=max(force),
        simulated_mm=1000.*y.aux_x[-1],force_diff_nN=1.e9*e,stroke_diff_nm=1.e9*z,
        last_speed_um_s=y.aux_speed[-1]*1.e6,current_A=y.aux_current[-1],
        readout_N=y.beam_force[-1],error_nJ=max(abs(balance(y)))*1.e9),10)


def main(record):
    rows=[evaluate(g,v,h) for g in (0.,.002,.020) for v in (-.35,.0,.35) for h in (1,4)]
    for name in ("force_diff_nN","stroke_diff_nm","last_speed_um_s","error_nJ"):
        print(name,max(abs(r[name]) for r in rows))
    save(EVIDENCE/"equilibrium.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
