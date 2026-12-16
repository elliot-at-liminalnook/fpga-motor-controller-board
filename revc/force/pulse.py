"""Resolve contact within a control frame and compare with a continuous solution."""
from dataclasses import replace
import argparse
import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq

from ..held import need
from ..baseline import save,tab
from . import GF,EVIDENCE,OUT
from .crown import DISK,PAIR,LIGHTER,SEED
from .sleeve import PILOT,tangent
from .cushion import Locked,STANDARD,CUSHION,BUMP
from .unseen_motion import FS,RAW,MOVE,result,evaluate
from .reference import rounded,rms


def linearize(w,f,k):
    if w.get("skin") or w.get("face_grade"):return tangent(w,f,k)
    need(not w.get("face_curve") and not w.get("face_ramp") and w["power"]==1.,
        "membrane and linear target only")
    l=w["face_span"]
    stiff=2.*w["face_web"]*l**2
    def web(z):return z*(w["face_spring"]+stiff*(1.-l/np.hypot(z,l)))
    def seat(z):return w["face_stiff"]*max(0.,z-w["face_knee"])
    z=brentq(lambda u:web(u)+seat(u)-f,0.,.01)
    need(seat(z)>0.,"seat unoccupied")
    kf=w["face_spring"]+stiff*(1.-(l/np.hypot(l,z))**3)+w["face_stiff"]
    df=w["face_dash"]+w["face_visc"]*seat(z)
    mass=[w["load_mass"]-w["tip_mass"],w["tip_mass"]]
    elastic=[np.hypot(w["series"],np.sqrt(2.*w["curve"]*f)),k]
    damping=[w["transfer"],w["beam_b"]]
    if w.get("under_mass"):
        k1,k2=w["under_spring"],w["under_stiff"]
        extra=k2*(f-k1*w["under_knee"])/(k1+k2)
        need(extra>0.,"load spring open")
        mass.append(w["under_mass"])
        elastic.append(k1+k2)
        damping.append(w["under_dash"]+w["under_visc"]*extra)
    return Locked(tuple(mass+[w["face_mass"]]),tuple(elastic+[kf,1./w["pad"]]),
         tuple(damping+[df,w["dissipation"]*f]),w.get("common_mass",0.))


def exact(m,s,parts=48):
    """Continuous, linear, fixed-rotor reaction to a sin⁴ displacement.

    The two oscillators drive the terminal through its spring and damper.
    Keep the highest frequency at twice the fundamental of the pulse.
    Integrate force as an additional state for exact frame averages.
    """
    n=len(s.masses)
    M=np.diag(s.masses).astype(float)
    M[1,2]=M[2,1]=s.shared
    np.linalg.cholesky(M)
    N=2*n
    H=np.zeros((N+6,N+6))
    H[:n,n:N]=np.eye(n)
    # Ground, carrier, instrument, optional support, face, surface.
    A=np.diff(np.eye(n+2),axis=0)
    D=A[:,1:-1]
    rate=2.*np.pi*FS/m.length
    B=-m.scale*1.e-6*np.array([.375,-.5,0.,.125,0.])
    H[N+1,N+2]=-rate
    H[N+2,N+1]=rate
    H[N+3,N+4]=-2.*rate
    H[N+4,N+3]=2.*rate
    for u,(z,shape) in enumerate(((s.springs,B),(s.dampers,B@H[N:-1,N:-1]))):
        H[n:N,n*u:n*(u+1)]=np.linalg.solve(M,-D.T@(np.asarray(z)[:,None]*D))
        H[n:N,N:-1]+=np.linalg.solve(M,np.outer(-D[-1]*z[-1],shape))
        H[-1,n*(u+1)-1]=z[-1]
        H[-1,N:-1]-=z[-1]*shape
    T=expm(H/(FS*parts))
    state=np.zeros(N+6)
    state[N:N+5]=1.,1.,0.,1.,0.
    samples=[]
    force=[]
    for i in range(m.length):
        state[-1]=0.
        for j in range(parts):
            state=T@state
            samples.append(H[-1]@state)
        force.append(state[-1]*FS)
    return np.array(force),np.array(samples)


def measure(i,m,pad,seed=SEED,a=MOVE):
    rig,y=result(i,m,RAW,seed,a,change=pad.apply)
    out=evaluate(rig,y,m,RAW,a)
    x,w,c,z,meta=rig
    j,k=meta["first"]+m.start,meta["first"]+m.end
    system=linearize(w,m.load,y.reaction_k[j])
    analytic,peak=exact(m,system)
    base=y.actual[j-60:j].mean()
    q=slice(j,k)
    data=(y.actual[q]-base)/GF
    low=min(y.least[q])
    high=max(y.peak[q])
    worst=max(high-base,base-low)
    whole=abs(peak).max()
    # Multiplying the average force and displacement misses work
    # when velocity changes significantly within a sample.
    path=m.motion(i,seed,len(y)-meta["first"])[m.start:m.end+1]
    assumed=y.actual[q]@np.diff(path)
    work=y.surface_work[k-1]-y.surface_work[j-1]
    clear=None
    if w.get("under_mass"):
        clear=(.0065-.00239*1.05-max(y.foot-y.under)+w["under_knee"])*1.e3
    return out|rounded(dict(cover=pad.name,smooth=int(m.smooth),peak_frame_gf=max(abs(data)),
       change_gf=worst/GF,analytic_gf=whole/GF,model_rms_gf=rms(data-analytic/GF),
       lowest_sub_N=low,highest_sub_N=high,under_mm=max(y.foot-y.under)*1000.,remaining_mm=clear,
       max_g=max(y.acc_peak[q])/9.80665,rail=int(max(y.acc_rail)),clip=int(max(y.acc_clip[q])),
       peak_A=max(y.max_amp),miss_nJ=abs(work-assumed)*1.e9,stroke_mm=max(abs(y.x))*1.e3,
       sub_us=1.e6/(a.refine*c.get("samples",6.)*FS),outside_mg=w["face_mass"]*1.e6),9)


def compare(record,vented=False):
    from .vent import VENT,LOW,GUIDED,SEED as FINAL
    rows=[]
    cases=[]
    panels=(STANDARD,VENT,LOW,GUIDED) if vented else (STANDARD,CUSHION,PILOT,DISK,PAIR,LIGHTER)
    for pad in panels:
        for t in (.0005,.001,.002):
            m=replace(BUMP,active=t,smooth=True)
            d=[measure(i,m,pad,seed=FINAL if vented else SEED) for i in range(9)]
            cases+=d
            keys=("seed","cover","active_ms","load_N","amplitude_um","refine","smooth")
            line={k:d[0][k] for k in keys}
            line["n"]=len(d)
            for k in ("held","clip","rail","settled"):line[k]=sum(r[k] for r in d)
            for k in ("change_gf","peak_frame_gf","peak_gf","peak_N","analytic_gf","model_rms_gf",
                      "after_gf","max_g","miss_nJ","recover_ms","balance_nJ","stroke_mm"):
                line[k]=max((r[k] for r in d if r[k] is not None),default=None)
            print(pad.name,t,*(line[k] for k in ("held","clip","rail","change_gf","analytic_gf",
                    "model_rms_gf","after_gf","max_g")),flush=True)
            rows.append(line)
    tag="pulse_vent" if vented else "pulse"
    save(EVIDENCE/(tag+".csv"),tab(rows),record)
    save(EVIDENCE/(tag+"_cases.csv"),tab(cases),record)


def convergence(record):
    rows=[]
    for pad in (STANDARD,PILOT,PAIR):
        for smooth in (False,True):
            for r in (4,8,16):
                m=replace(BUMP,active=.0005,smooth=smooth)
                data=measure(2,m,pad,a=replace(MOVE,refine=r))
                print(pad.name,smooth,r,*(data[k] for k in ("peak_frame_gf","change_gf",
                      "analytic_gf","model_rms_gf","miss_nJ","max_g")),flush=True)
                rows.append(data)
    save(EVIDENCE/"pulse_refine.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--refine",action="store_true")
    p.add_argument("--vent",action="store_true")
    args=p.parse_args()
    if args.refine:convergence(args.record)
    else:compare(args.record,args.vent)
