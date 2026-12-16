"""Causal, non-repeating pressure changes. The controller never sees future targets."""
import argparse
from dataclasses import dataclass,replace
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,GF
from .finger import INPUT,FS,run,balance
from .reference import rounded,rms
from .traverse import article
from .agitation import EXTRA
from .weights import exposure
from .harmony import LIGHT,Tone
from .voice import Placement,SPRING,PLATE,SUM,WOOFER,BOTH,COIL
from .touch_gain import RULE
from .offset import inspect

TRAIN=1682207


@dataclass(frozen=True)
class Sequence:
    light:bool=False
    seed:int=1757
    count:int=32
    amplitude:float=0.
    sharp:float=1.
    grip:float=4.

    @property
    def baseline(self):return GF if self.light else self.grip
    @property
    def gf(self):return self.amplitude or (.25 if self.light else 1.)

    def draw(self):
        r=np.random.default_rng(self.seed)
        goals=np.array([-1.,-.5,0.,.5,1.])
        last=0.
        parts=[]
        transitions=[]
        n=0
        for j in range(self.count+1):
            new=r.choice(goals[abs(goals-last)>=.5]) if j<self.count else 0.
            ramp=round(r.choice([.001,.002,.004,.008,.012])*self.sharp*FS)
            dwell=round(r.uniform(.002,.019)*FS) if j<self.count else int(.10*FS)
            need(ramp>=2,"ramp clocks")
            p=(np.arange(ramp)+.5)/ramp
            values=last+(new-last)*p**3*(10.+p*(-15.+6.*p))
            parts.extend((values,np.full(dwell,new)))
            transitions.append((n,ramp,dwell,last,new))
            last=new
            n+=ramp+dwell
        return np.concatenate(parts)*self.gf*GF,transitions


FIRM=Sequence()
FEATHER=Sequence(True)


@dataclass(frozen=True)
class Law:
    name:str="main"
    place:Placement|None=None
    V_gf:float=0.
    cap:float=.66
    feed:float=1.
    scale:float=0.
    smooth:float=1600.
    lead:float=0.       # ms
    accel:float=0.      # ms²
    fb:float=0.
    corner:float=400.
    deriv:float=0.      # ms
    macro:float=0.
    lag:int=1
    codes:int=1024

    def apply(self,w,c,x,j):
        if self.place:self.place.configure(w,c)
        if self.V_gf:
            x[j:,list(INPUT).index("fine")]=1.
            c.update(fine_gain=self.V_gf/GF,fine_bound=self.cap,fine_load=self.scale,
                     fine_filter=self.smooth,fine_ff=self.feed,fine_vel=self.lead*.001,
                     fine_acc=self.accel*1.e-6,fine_p=self.fb,fine_d=self.deriv*.001,
                     fine_hz=self.corner,fine_plan=self.macro,fine_lag=self.lag,fine_steps=self.codes)


PRIOR=Law()
SIMPLE=(PRIOR,Law("link",SPRING,.48),Law("pad",PLATE,.9),Law("sum",SUM,.52),
        Law("woofer",WOOFER,.056),Law("both",BOTH,.044),Law("coil",COIL,.056))
SMALL=(PRIOR,Law("link",SPRING,2.),Law("pad",PLATE,.25),Law("sum",SUM,.46),
       Law("woofer",WOOFER,.29),Law("both",BOTH,.035),Law("coil",COIL,.34))


def rig(i,task,law=PRIOR,seed=TRAIN,pad=RULE,loss=.14,refine=1,adapt=None):
    meta,(moves,plan),(u,w,c,z)=article(i,task.grip,seed=seed)
    j=moves[0 if task.light else 1]["at"]
    curve,changes=task.draw()
    x=np.vstack((u[:j],np.repeat(u[j-1:j],len(curve),axis=0)))
    need(np.all(x[j-1:,0]==task.baseline),"resting command")
    meta.update(start=j,end=j+changes[-1][0]+changes[-1][1],changes=changes,seed=seed,
                first=moves[0]["at"],objective=task.baseline+curve,refine=refine,loss=loss)
    x[j:,0]+=curve
    ix=list(INPUT).index
    x[:,ix("temperature")],x[:,ix("thermometer")]=exposure(len(x),meta["device"])
    t=Tone(load=task.grip)
    replace(LIGHT,refine=refine,loss=loss).apply(i,seed,t)(x,w,c,z,j)
    trial=x,w,c,z,meta
    EXTRA.apply(trial,t)
    pad.apply(trial,t)
    law.apply(w,c,x,j)
    if adapt:adapt(trial,task)
    return trial


def trace(i,task,law=PRIOR,**kw):
    model=rig(i,task,law,**kw)
    return model,run(*model[:4])


def metrics(model,y,task,law):
    x,w,c,z,m=model
    j,k=m["start"],m["end"]
    tj=slice(j,k)
    goal=m["objective"][:k-j]
    e=(y.actual[tj]-goal)/GF
    gap=(y.corrected[tj]-goal)/GF
    delta=(goal-task.baseline)/GF
    high=(y.peak[tj]-goal)/GF
    low=(y.least[tj]-goal)/GF
    span=max(abs(y.x))
    outer=inspect(y,model[:4])
    stroke=y.aux_stroke[-1]/law.place.voice.span if law.place else 0.
    peak=y.aux_peak[-1]
    b=bool(max(y.digital) or max(y.over) or max(y.fine_block))
    ret=max(abs(y.actual[-800:]-task.baseline))/GF
    hold=int(min(y.least[j:])>0. and not b and outer["small"] and span<.008 and
             stroke<=1. and peak<=.20 and ret<=.25)
    # Score the approach separately, even when the test keeps contact.
    touch=max(y.peak[:m["first"]])/GF
    ok=bool(min(y.least[m["first"]-1000:m["first"]])>0. and
        max(abs(y.actual[m["first"]-900:m["first"]]/GF-1.))<=.25 and touch<=1.5)
    return rounded(dict(i=m["i"],device=m["device"],material=m["material"],law=law.name,
        loaded=task.baseline,step_gf=task.gf,sharp=task.sharp,seed=m["seed"],changes=task.seed,
        loss=m["loss"],refine=m["refine"],held=hold,touch=int(ok),approach_gf=touch,
        blocked=int(b),sensor_clip=outer["clip"],small=outer["small"],rotor_mm=span*1.e3,
        rms_gf=rms(e),read_error_gf=rms(gap),estimate_gf=rms(gap-e),mean_gf=np.mean(e),
        p95_gf=np.percentile(abs(e),95),peak_gf=max(abs(e)),extreme_gf=max(max(high),-min(low)),
        base_gf=rms(delta),gain=np.mean(delta*(delta+e))/np.mean(delta**2),
        residual_gf=ret,unloaded_gf=min(y.least[j:])/GF,travel_pct=100.*stroke,
        elbow_um=y.fine_stroke[-1]*1.e6,scale_V_gf=y.fine_scale[-1]*GF,peak_A=peak,
        max_N=max(y.peak),max_motor_A=max(y.max_amp),rod_N=y.aux_rod[-1],
        extra_mW=1000.*(y.aux_heat[k-1]-y.aux_heat[j-1])*FS/(k-j),
        total_W=(y.heat[k-1]-y.heat[j-1])*FS/(k-j),
        limited_pct=np.mean(y.fine_full[tj])*100.,balance_nJ=max(abs(balance(y)))*1.e9),8)


def one(i,task,law=PRIOR,**kw):
    model,y=trace(i,task,law,**kw)
    return metrics(model,y,task,law)


def summary(rows):
    def v(k):return np.array([r[k] for r in rows])
    def q(k,p=100):return np.percentile(v(k),p)
    names=("law","loaded","step_gf","sharp","seed","changes","loss","refine")
    return rounded({k:rows[0][k] for k in names}|dict(n=len(rows),held=sum(v("held")),
        touch=sum(v("touch")),inhibited=sum(v("blocked")),clipped=sum(v("sensor_clip")),
        rms50_gf=q("rms_gf",50),rms95_gf=q("rms_gf",95),worst_gf=q("rms_gf"),
        within=sum((v("rms_gf")<=.25)*v("held")*v("touch")),peak_gf=q("extreme_gf"),
        seen_gf=q("read_error_gf",95),estimate_gf=q("estimate_gf",95),
        gain05=q("gain",5),gain95=q("gain",95),travel_pct=q("travel_pct"),
        peak_A=q("peak_A"),extra_mW=q("extra_mW"),total_W=q("total_W"),
        base_gf=q("base_gf"),residual_gf=q("residual_gf"),balance_nJ=q("balance_nJ")),8)


def main(record):
    rows=[]
    report=[]
    for task,laws in ((FIRM,SIMPLE),(FEATHER,SMALL)):
        for a in laws:
            r=[one(i,task,a) for i in range(6)]
            summary_row=summary(r)
            print(a.name,*(summary_row[k] for k in
                  ("loaded","rms50_gf","worst_gf","peak_gf","held")),flush=True)
            rows+=r
            report.append(summary_row)
    save(EVIDENCE/"flick.csv",tab(report),record)
    save(EVIDENCE/"flick_cases.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
