"""Check fast disturbances with an independent locked-rotor model."""
import argparse
from dataclasses import replace,dataclass
import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq
from scipy.signal import fftconvolve

from ..baseline import save,tab
from ..held import need
from . import GF,EVIDENCE,OUT
from .reference import rounded,rms
from .spokes import Web
from .anti_resonance import section
from .unseen_motion import RAW,MOVE,Motion,SEED,result,evaluate,FS
from .agitation import EXTRA
from .harmony import LEARN,Tone,bench

BUMP=Motion(kind="bump",active=.002,scale=25.)


@dataclass(frozen=True)
class Cover:
    name: str="original"
    reach: float=1.
    stiff: float=210000.
    dash: float=.19
    drag: float=.30
    face: float=1.
    link: float=1.
    beam: float=1.
    extra_mg: float=0.

    def apply(self,rig,m):
        _,w,c,_,_=rig
        s=1./self.reach
        lift=.38*s+.62*s**3
        need(s>0. and self.link>0. and self.stiff>0. and self.beam>0.,"impact screen")
        w["face_spring"]*=lift
        w["face_web"]*=s**3
        w["face_span"]*=self.reach
        w["face_stiff"]*=self.stiff/210000.
        w["face_visc"]*=self.drag/.30
        w["face_dash"]*=self.dash/.19
        # Split added strip mass between plate and moving hub.
        more=.5*Web().mass*(self.reach-1.)
        added=w["face_mass"]*(self.face-1.)+self.extra_mg*1.e-6
        w["face_mass"]+=more+added
        w["tip_mass"]+=more
        w["load_mass"]+=more
        c["attached"]+=2.*more+added
        w["series"]*=self.link
        w["curve"]*=self.link
        w["beam_k"]*=self.beam
        c["plan_web"]*=s**3
        c["plan_linear"]*=lift
        c["plan_support"]=self.stiff


STANDARD=Cover()
WIDER=Cover("wide",2.5,1600.)
CUSHION=replace(WIDER,name="soft",dash=.060,drag=.020)


def spring(w,F):
    a=w["face_spring"]
    l=w["face_span"]
    def push(x):
        y=max(0.,x-w["face_knee"])
        r=w["face_ramp"]
        s=w["face_stiff"]*(max(0.,y-r)+.25*r*min(y/r,1.)**4)
        return s+a*x+2.*w["face_web"]*l*l*x**3/(np.hypot(x,l)*(np.hypot(x,l)+l))
    z=brentq(lambda x:push(x)-F,0.,.02,xtol=1.e-16)
    return z,(push(z+1.e-9)-push(z-1.e-9))/2.e-9


@dataclass(frozen=True)
class Locked:
    masses: tuple
    springs: tuple
    dampers: tuple
    shared: float=0.

    def impedance(self,s):
        # Series dynamic stiffness at the moving boundary.
        z=np.asarray(self.springs)+s*np.asarray(self.dampers)
        a=z[0]+self.masses[0]*s*s
        for j in (1,2):
            if j==2 and self.shared:
                a=z[j]+self.masses[j]*s*s-(z[j]-s*s*self.shared)**2/(a+z[j])
            else:
                a=z[j]*a/(z[j]+a)+self.masses[j]*s*s
        return -z[3]*a/(z[3]+a)

    def system(self):
        # Three masses and an imposed surface with constant speed over
        # a frame. Integrate contact force separately in the final row.
        A=np.zeros((9,9))
        A[:4,4:8]=np.eye(4)
        B=np.eye(4)-np.eye(4,k=-1)
        for j,values in enumerate((self.springs,self.dampers)):
            force=-(B.T*values)@B
            A[4:7,4*j:4*j+4]=force[:3]/np.array(self.masses)[:,None]
            A[8,4*j:4*j+4]=force[3]
        if self.shared:
            M=np.diag(self.masses).astype(float)
            M[1,2]=M[2,1]=self.shared
            need(self.shared**2<M[1,1]*M[2,2],"mass matrix")
            A[4:7]=np.linalg.solve(M,A[4:7]*np.array(self.masses)[:,None])
        return A

    def impulse(self,n,h):
        T=expm(self.system()*h)
        ev,V=np.linalg.eig(T[:7,:7])
        weights=(T[8,:7]@V)*np.linalg.solve(V,T[:7,7])
        seq=weights@np.power(ev[:,None],np.arange(n-1))
        need(np.max(abs(seq.imag))<1.e-10,"complex impulse")
        return np.r_[T[8,7],seq.real]/h

    def response(self,pos,h=1./FS):
        speed=np.diff(pos)/h
        return fftconvolve(speed,self.impulse(len(speed),h))[:len(speed)]


def model(w,F,k):
    h=section(w,F)
    ks=np.sqrt(w["series"]**2+2.*w["curve"]*F)
    need(not (w.get("gap") or w.get("progressive") or w.get("output_dry") or w.get("guide_k")),
         "additional spring or resistance")
    return Locked((w["load_mass"]-h.moving,h.moving,h.face),
                  (ks,k,h.cover_k,h.load_k),
                  (w["transfer"],w["beam_b"],h.loss,h.object_loss))


def test(i,m=BUMP,a=MOVE,style=STANDARD,seed=SEED,p=RAW,fit=EXTRA):
    rig,y=result(i,m,p,seed,a,fit,style.apply)
    x,w,c,_,meta=rig
    e=evaluate(rig,y,m,p,a)
    j=meta["first"]+m.start
    k=meta["first"]+m.end
    short=slice(j,k)
    path=m.motion(i,seed,len(y)-meta["first"])
    linear=model(w,m.load,y.reaction_k[j])
    analytic=linear.response(path[m.start:m.end+1])
    initial=y.actual[j-80:j].mean()
    physical=y.actual[short]-initial
    z,tangent=spring(w,m.load)
    need(abs(tangent-linear.springs[2])<2.e-6*tangent,"plate derivative")
    v=y.foot-y.finger
    trial=dict(cover=style.name,k_N_mm=tangent*.001,beam_N_mm=y.reaction_k[j]*.001,
         weight_mg=w["face_mass"]*1.e6,travel_mm=1.e3*z,span_mm=1.e3*w["face_span"],
         worst_strain_pct=100.*(np.hypot(w["face_span"],max(abs(v)))/w["face_span"]-1.),
         real_mm=1.e3*np.mean(v[j-80:j]),stroke_mm=1.e3*max(y.x),
         motor_um=1.e6*np.ptp(y.x[short]),base_gf=(initial-m.load)/GF,
         linear_peak_gf=max(abs(analytic))/GF,delta_gf=max(abs(physical))/GF,
         miss_gf=rms(analytic-physical)/GF,acc_peak_g=max(y.acc_peak)/9.80665,
         rail=int(np.any(y.acc_rail[short])))
    return e|rounded(trial,8)


MID=replace(CUSHION,name="middle",reach=2.,stiff=3100.,link=2.5)
HEAVY=replace(CUSHION,name="heavy",extra_mg=100.)
BRISK=replace(CUSHION,name="brisk",link=4.)
STEEL=replace(CUSHION,name="spring",reach=2.,stiff=3350.,link=5.,extra_mg=70.)


def summary(rows):
    def col(k):return np.array([r[k] for r in rows if r[k] is not None])
    def q(k,n=100):return float(np.percentile(col(k),n)) if len(col(k)) else None
    row=rows[0]
    return rounded({k:row[k] for k in ("cover","seed","load_N","kind","active_ms","amplitude_um","refine","loss")}|
      dict(n=len(rows),task=sum(col("held")),stroke=sum(col("stroke_mm")<=8.),
        within=sum(col("peak_gf")<=.10*row["load_N"]/GF),
        typical_gf=q("peak_gf",50),peak95_gf=q("peak_gf",95),worst_gf=q("peak_gf"),
        rebound_gf=q("after_gf"),worst_read_gf=q("alarm_gf"),rail=sum(col("rail")),
        worst_error_gf=q("miss_gf"),analytic_gf=q("linear_peak_gf"),
        max_g=q("acc_peak_g"),motor_um=q("motor_um"),max_mm=q("stroke_mm"),cover_mm=q("travel_mm"),
        max_strain_pct=q("worst_strain_pct"),k_N_mm=q("k_N_mm",50),mass_mg=q("weight_mg",50),
        recover95_ms=q("recover_ms",95),settled=sum(col("settled")),max_N=q("peak_N"),
        balance_nJ=q("balance_nJ")),8)


def cases(extended):
    if extended:
        for f in (4.,10.5):
            for style in (STANDARD,CUSHION,BRISK,MID,STEEL):
                yield style,replace(BUMP,load=f),9840736
    else:
        for style in (STANDARD,WIDER,CUSHION,HEAVY,MID):
            yield style,BUMP,SEED


def main(record,extended):
    all_rows=[]
    out=[]
    for cover,m,seed in cases(extended):
        group=[test(i,m,style=cover,seed=seed) for i in range(15)]
        all_rows+=group
        s=summary(group)
        out.append(s)
        print(cover.name,m.load,*(s[k] for k in ("task","stroke","within","worst_gf","rebound_gf",
                "analytic_gf","max_mm","max_strain_pct","rail")),flush=True)
    key="cushion_load" if extended else "cushion"
    (OUT/(key+"_all.csv")).write_text(tab(all_rows))
    save(EVIDENCE/(key+".csv"),tab(out),record)
    if not extended:
        save(EVIDENCE/"cushion_cases.csv",tab([r for r in all_rows if r["i"] in (0,1,2)]),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--loads",action="store_true")
    args=p.parse_args()
    main(args.record,args.loads)
