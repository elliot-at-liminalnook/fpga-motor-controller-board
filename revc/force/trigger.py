"""Try to calibrate a much faster current receiver by looking at duty alone."""
import argparse
from dataclasses import dataclass
import numpy as np
from ..held import need
from ..baseline import save,tab
from . import EVIDENCE,OUT,GF
from .receiver import AMP,QUIET,STANDARD,controller,timing,entry
from .clock_calibrate import devices,scan,fitted,permits,WIDTH,best
from .clock_phase import locked,quantized,MOTOR
from .reference import rounded


SEED=50621134


@dataclass(frozen=True)
class Front:
    key:str
    probe:object=QUIET
    match:float=1.
    ns:float=AMP
    noise:float=1.


CLEAN=Front("quiet")
LOW=Front("standard",STANDARD)
FASTER=Front("unmatched",match=0.)
SLOWER=Front("slow",ns=700.)
OPTIONS=(CLEAN,LOW,FASTER,SLOWER)
AMPS=(.0013,.5,1.4,-1.4)


def sample(d,variant):
    i,lag,a,world=d
    # Vary overall analog response across devices. The pole, sensitivity
    # and offsets do not change just because the white noise seed changes.
    p=variant.probe
    w=p.response(inductance=1.,match=variant.match,noise=variant.noise)
    w.update(world)
    w["main_tau_ns"]=variant.ns*(1.+.4*(lag-.8))
    w["seed"]=SEED+9901*i
    return w


def learn(axis,w):
    x=scan(0.,w,controller(axis=="C"),restricted=True,symmetric=True,drift=.005)
    lag,delay,res,k=fitted(x,axis)
    return dict(fit_ns=1000.*lag,estimate_us=delay,residual_pct=res*100.,
                accepted=int(permits(lag,delay,res,k)),coefficient=k,
                min_ns=min(x[:,2]),duty_range=np.ptp(x[:,1]))


def strategies(axis,w,fit):
    fixed=timing(axis=="C")
    old=quantized(axis,.8)
    # A comparison using *hidden* device values for evaluation only.
    lead=w["main_tau_ns"]+w["main_pole_ns"]-w["main_lead_ns"]
    offset=w["prop_ns"]+w["dead"]*.5e9+(2.5e3/36 if axis=="RTL" else 0.)
    diagnostic=best((lead+offset)*.001,axis)
    need(0.<=diagnostic<WIDTH,"bad timing bound")
    return dict(nominal=fixed,original=fit["estimate_us"] if fit["accepted"] else old,
                fallback=fit["estimate_us"] if fit["accepted"] else fixed,
                diagnostic=diagnostic)


def run(variant,arm,n=24):
    axis="C" if arm else "RTL"
    c=controller(arm)
    for d in devices(n,SEED):
        i,lag,angle,_=d
        w=sample(d,variant)
        fit=learn(axis,w)
        shots={}
        for method,t in strategies(axis,w,fit).items():
            for q in AMPS:
                if (t,q) not in shots:
                    shots[t,q]=locked(q,angle,0.,t,c,w,seconds=.04)
                r=shots[t,q]
                yield rounded(dict(axis=axis,sensor=variant.key,i=i,seed=SEED,plan=method,
                      pole_ns=w["main_tau_ns"],**fit,**r),9)


def summary(rows):
    for name in ("original","nominal","fallback","diagnostic"):
        data=[x for x in rows if x["plan"]==name]
        def v(k):return np.asarray([x[k] for x in data])
        a=abs(v("motor_error_mA"))
        b=abs(v("bias_mA"))
        zero=v("target_A")==AMPS[0]
        need(len(data)==sum(zero)*len(AMPS),"incomplete timing study")
        yield rounded(dict(axis=data[0]["axis"],sensor=data[0]["sensor"],plan=name,
            n=len(data),devices=sum(zero),accept=sum(v("accepted")[zero]),
            typical_est_ns=np.median(v("fit_ns")),high_est_ns=max(v("fit_ns")),
            min_cal_ns=min(v("min_ns")),min_run_ns=min(v("closest_ns")),
            typical_fit_pct=np.median(v("residual_pct")),worst_fit_pct=max(v("residual_pct")),
            med_abs_mA=np.median(a),p95_abs_mA=np.percentile(a,95),max_abs_mA=max(a),
            med_sense_mA=np.median(b),p95_sense_mA=np.percentile(b,95),max_sense_mA=max(b),
            under_gf=sum(a*MOTOR*.001<=GF),wrong=sum(v("motor_error_mA")[zero]<-1.3),
            worst_small_mA=max(a[zero])),9)


def main(record):
    data=[]
    groups=[]
    for arm in (True,False):
        with entry(arm):
            for mode in OPTIONS:
                rows=list(run(mode,arm))
                data+=rows
                g=list(summary(rows))
                groups+=g
                print(tab(g),flush=True)
    OUT.mkdir(parents=True,exist_ok=True)
    save(EVIDENCE/"trigger.csv",tab(groups),record)
    save(EVIDENCE/"trigger_sweep.csv",tab([x for x in data if x["plan"]=="nominal" and
                                         x["target_A"]==AMPS[0]]),record)
    (OUT/"trigger_cases.csv").write_text(tab(data))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
