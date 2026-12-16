"""Independent loads and switched readback for the periodic servo."""
from dataclasses import replace
import argparse
import numpy as np

from ..held import need
from ..baseline import tab,save
from . import GF,EVIDENCE,OUT
from .agitation import sample,EXTRA,PREVIOUS
from .harmony import LEARN,RAW,play,LIGHT,stats,Tone,summary,NEXT,NEW
from .reference import rounded

DAMPED=replace(LIGHT,loss=.14,refine=4)


def validation():
    for tone in (Tone(50),Tone(80),Tone(50,.5*GF),Tone(80,GF),Tone(100)):
        yield tone,EXTRA,LEARN
    yield Tone(80),PREVIOUS,LEARN
    yield Tone(80),EXTRA,RAW


def runset(record):
    out=[]
    data=[]
    for t,fit,p in validation():
        d=[]
        for i in range(18):
            r=sample(i,t,DAMPED,p,NEXT,fit)
            d.append(r)
        s=summary(d)|dict(training=fit.name)
        print(t.Hz,t.size,fit.name,p.name,*(s[k] for k in ("task","both","rms50_gf","rms95_gf",
                        "worst_gf","peak_gf","peak_all_gf","gain05","gain95","ms50")),flush=True)
        out.append(s)
        data.extend(d)
    (OUT/"period_valid_all.csv").write_text(tab(data))
    save(EVIDENCE/"period_valid.csv",tab(out),record)


def point(i,t,seed,a,tag="average",phase=None,p=LEARN,fit=EXTRA):
    def install(rig,t):
        fit.apply(rig,t)
        w=rig[1]
        if phase is not None:
            w.update(switched=1.,sample_phase=phase,pole_nf=.8)
    rig,ys=play(i,t,a,p,seed,which=(1,),change=install)
    y=ys[1]
    s=stats(t,rig,y)
    k=rig[-1]["first"]+t.window.start
    return rounded(dict(i=i,seed=seed,hz=t.Hz,model=tag,loss=a.loss,refine=a.refine,phase=phase,
        peak_pp_A=max(y.current_pp),max_in_g=max(y.acc_peak)/9.80665,valid_acc=np.mean(y.acc_ready[k:]),
        near_pct=100.*np.mean(y.close_samples)/6.,margin_ns=min(y.edge_margin_ns) if phase is not None else None,
        late_q_pp_A=np.ptp(y.q[k:]))|s,8)


def switched(record):
    out=[]
    # Different stiffnesses, a severe bias and a strong third harmonic
    # in the original cases. Compare refinement and both ADC phases.
    for i,f in ((1,50),(4,50),(6,80),(7,80),(3,100)):
        for name,phase,r in (("default",None,1),("fine",None,4),
                             ("edge1",.25,4),("edge2",.75,4)):
            x=point(i,Tone(f),NEW,replace(LIGHT,refine=r),name,phase)
            print(i,f,name,*(x[k] for k in ("rms_gf","peak_pp_A","balance_nJ","near_pct")),flush=True)
            out.append(x)
    save(EVIDENCE/"period_switched.csv",tab(out),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--switched",action="store_true")
    args=p.parse_args()
    (switched if args.switched else runset)(args.record)
