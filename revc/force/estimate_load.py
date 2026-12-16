"""What can a brief movement distinguish about the load at the wrist?

The fit has access to calibrated measurements and known starting time only.
All plant force and payload fields are confined to scoring. This estimator
has no authority to tare, move, or extend a permission.
"""
import argparse
import csv
from dataclasses import dataclass,replace
import numpy as np

from ..held import need,canonical,digest
from ..baseline import save,tab
from . import EVIDENCE
from .reference import rounded,rms
from . import elbow_grid as grid,elbow as obs

SEED=3970827
SAMPLES=64
RELEASE=.012
EARLY=.0195
LATE=.0495
LOOK=.006
OFFSET=.000375
STUDY=(("simple",EARLY),("single",EARLY),("elastic",EARLY),("simple",LATE),
       ("elastic",LATE),("single_elastic",LATE))
# Unknown response terms are expressed in SI units. These are screening
# criteria for the experiment, never application safety thresholds.
BAD_FIT=.15
BAD_FUTURE=.20


@dataclass(frozen=True)
class Frame:
    time:object
    output:object
    seen_a:object
    tip_a:object
    clip:object


def gravity_aligned(p,model):
    fixed=(p.time>.005)&(p.time<.011)
    steady=np.mean(p.acceleration[fixed])
    return obs.G+(obs.taps(p.acceleration,len(model.weight))@model.weight)/sum(model.weight)-steady


def signals(name,d,e,i,model,seed=SEED):
    # The second sensor's only used channel is acceleration.
    hand=obs.read(name,d,i,seed)
    base=obs.read(name,e,i,seed+617)
    need(np.array_equal(base.time,hand.time),"nonmatching sample times")
    a=gravity_aligned(hand,model)
    b=gravity_aligned(base,model)
    r=obs.END/obs.NOM_POSITION
    # Tangential acceleration is affine in distance from the elbow.
    value=b+(a-b)*r
    return Frame(hand.time,model.predict(hand),a,value,hand.clip|base.clip)


def base_device(i,d,seed=SEED):
    # Simultaneous packet delivery, independently varying physical response.
    v=obs.device(i,seed+139)
    return replace(v,point=v.point-obs.NOM_POSITION,phase=d.phase,transit=d.transit)


def sum_center(a):
    return (np.cumsum(a)-.5*a)*obs.PERIOD


def design(p,method):
    a=p.seen_a if method.startswith("single") else p.tip_a
    v=sum_center((a-obs.G)*(p.time>=RELEASE))
    x=sum_center(v)
    # Scale the last two columns to millimetres to aid conditioning.
    elements=(a,np.ones_like(a),x*1000.,v*1000.)
    return np.column_stack(elements if method.endswith("elastic") else elements[:2])


def fit(p,method,end):
    x=design(p,method)
    f=p.output
    mask=(p.time>=obs.START)&(p.time<end)
    m=x[mask]
    y=f[mask]
    need(len(y)>12 and np.isfinite(m).all() and np.isfinite(y).all(),"insufficient record")
    co,res,rank,s=np.linalg.lstsq(m,y,rcond=1.e-12)
    magnitudes=np.linalg.norm(m,axis=0)
    condition=np.inf if min(magnitudes)==0. else np.linalg.cond(m/magnitudes)
    signal=np.std(m[:,0])
    # Explicitly refuse a static observation. Constant acceleration cannot
    # distinguish added mass and constant load.
    bad=(rank!=len(co) or condition>500. or signal<.25 or any(p.clip[p.time<end]))
    if bad:return None
    coefficients=np.pad(co,(0,4-len(co)))
    mass,force,k,b=coefficients*[1.,1.,1000.,1000.]
    residual=f-x@co
    config=(mass>=-.03 and mass<=1.65 and rms(residual[mask])<=BAD_FIT)
    return dict(grams=mass*1000.,static=force,k=k,b=b,condition=condition,accel=signal,
        fit=rms(residual[mask]),accepted=int(config),
        mean_only=1000.*np.sum(y)/np.sum(m[:,0]) if abs(np.mean(m[:,0]))>.1 else np.nan,
        dynamic_force=f-mass*x[:,0],predicted=x@co,residual=residual)


def evaluate(name,p,method,end):
    # Future data and independent references enter here, only after the estimate.
    w=fit(p,method,end)
    if w is None:return dict(valid=0)
    v=(p.time>=end)&(p.time<end+LOOK)
    raw=obs.run(name)
    k=np.minimum(len(raw["equivalent"])-1,np.maximum(0,((p.time-OFFSET)/obs.DT).astype(int)-1))
    torque_equiv=raw["equivalent"][k]
    hold=rms(w["residual"][v])
    return {k:float(u) for k,u in w.items() if np.isscalar(u)}|dict(valid=1,
        prediction=hold,future=int(hold<=BAD_FUTURE and not any(p.clip[v])),
        usable=int(w["accepted"] and hold<=BAD_FUTURE and not any(p.clip[v])),
        force_rms=rms((w["dynamic_force"]-torque_equiv)[v]),
        future_level=float(np.mean(torque_equiv[v])))


def summary(key,base,rows):
    name,method,end=key
    samples=[d for d in rows if d["valid"]]
    item=dict(case=name,method=method,span_ms=round((end-obs.START)*1000.,6),
        simulations=len(rows),valid=len(samples),candidate=sum(x["accepted"] for x in samples),
        consistent=sum(x["usable"] for x in samples))
    def v(s):return np.asarray([t[s] for t in samples])
    def mid(s):return np.median(v(s)) if samples else ""
    def p95(s):return np.percentile(v(s),95) if samples else ""
    def band(s,target):return np.percentile(abs(v(s)-target),95) if samples else ""
    g=1000.*float(base["kg"])
    f=float(base["first_N"])
    return rounded(item|dict(grams=g,preload_N=f,k_N_per_m=float(base["N_m"]),drag_Ns_per_m=float(base["Ns_m"]),
        estimated_g=mid("grams"),error95_g=band("grams",g),mean_only_g=mid("mean_only"),
        force_N=mid("static"),force_error95_N=band("static",f),spring=mid("k"),damping=mid("b"),
        k_error95=band("k",float(base["N_m"])),b_error95=band("b",float(base["Ns_m"])),
        condition95=p95("condition"),accel_rms=mid("accel"),fit95_N=p95("fit"),
        forecast95_N=p95("prediction"),next_rms95_N=p95("force_rms"),
        actual_next_N=mid("future_level")),8)


def trace(name,p):
    z=obs.run(name)
    a=fit(p,"simple",EARLY)
    b=fit(p,"elastic",LATE)
    if not a or not b:return
    for k,t in enumerate(p.time):
        if t<.01 or t>.058:continue
        j=min(len(z["equivalent"])-1,int(t/obs.DT)-1)
        yield rounded(dict(case=name,ms=t*1000.,equivalent_N=z["equivalent"][j],
            inferred_acceleration=p.tip_a[k],unexplained_N=p.output[k],
            simple_g=a["grams"] if t>=EARLY else "",
            simple_force_N=a["dynamic_force"][k] if t>=EARLY else "",
            elastic_g=b["grams"] if t>=LATE else "",
            elastic_force_N=b["dynamic_force"][k] if t>=LATE else ""),8)


def main(record):
    with (EVIDENCE/"cargo.csv").open() as f:
        cases={x["case"]:x for x in csv.DictReader(f)}
    rows={};traces=[]
    for i in range(SAMPLES):
        d=obs.device(i,SEED)
        model=grid.calibrate(d,i,SEED)["learned"]
        e=base_device(i,d)
        for name,r in cases.items():
            need(r["stop"]=="-1" and float(r["length"])*obs.DT>LATE+LOOK,"bad identification trial")
            p=signals(name,d,e,i,model)
            if i==0 and name in ("cargo_250","cargo_pull250","cargo_both0","cargo_change340",
                                  "cargo_spring1","cargo_damper1"):
                traces.extend(trace(name,p))
            for method,t in STUDY:
                rows.setdefault((name,method,t),[]).append(evaluate(name,p,method,t))
        if i%8==0:print("sensor set",i,flush=True)
    table=[summary(key,cases[key[0]],values) for key,values in rows.items()]
    save(EVIDENCE/"estimate_load.csv",tab(table),record)
    save(EVIDENCE/"estimate_traces.csv",tab(traces),record)
    save(EVIDENCE/"estimate_load.json",canonical(dict(seed=SEED,sensors=SAMPLES,
         cases=len(cases),training=obs.CAL,times=STUDY,
         inputs={k:digest(EVIDENCE/k) for k in ("cargo.csv","cargo.json","percussion.json")})),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(ap.parse_args().record)
