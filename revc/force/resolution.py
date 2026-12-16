"""Ask for a change in both directions and replay the matching unaltered force."""
import argparse
from dataclasses import replace
from pathlib import Path

import numpy as np
from ..baseline import save,tab
from ..held import need,digest,data_hash,canonical
from . import OUT,EVIDENCE,GF
from . import foil_stage as fs
from .reference import rounded

r,s=fs.r,fs.s
SEED=3847772
INCREMENTS=(.010,.025,.05,.10,.25)
TASKS=("gauge","centre","two","shift")
BEGIN=800
EDGE=10600  # 40 ms at rest, 490 ms from the start of the search
WIN=400     # last 20 ms of each level


def options(device,pad,seed=SEED):
    still=replace(pad,finish=pad.start)
    yield "gauge",still,"bridge"
    yield "centre",fs.centre(still,device,seed),"edge"
    yield "two",still,"both"
    yield "shift",fs.centre(pad,device,seed),"edge"


def step(delta,ms):
    need(ms>20 and -1.<delta<.5,"test pressure bounds")
    return s.step_script(begin=.040,seek=.49,hold=ms*.001,step=delta*GF,end=.07)


def stable(y,t,read,width):
    # Pass an ordinary press and release. The three steady windows all
    # have the same absolute limits at every tested increment.
    end=EDGE+2*width
    trials=np.r_[EDGE-WIN:EDGE,EDGE+width-WIN:EDGE+width,end-WIN:end]
    on=y["touch"][-1]
    active=slice(EDGE-WIN,end)
    err=max(abs(y["force"][trials]-y["target"][trials]))/GF
    peak=max(y["peak"])/GF
    start=max(y["peak"][:EDGE])/GF
    clean=(y["trip"][-1]<0 and not max(y["limit"]) and not max(y["clip"]) and
            not max(y["warning"]) and not max(y["heavy"]) and
            BEGIN<=on<=y["arrived"][-1]<EDGE-WIN and not max(y["peak"][-600:]) and
            y["nose"][-1]<t.head.level and min(y["light"][active])>0.)
    a=max(y["left"][y["peak"]>0.],default=0.) if read!="bridge" else 0.
    b=max(y["right"][y["peak"]>0.],default=0.) if read=="both" else 0.
    ruled=bool(max(a,b)>fs.f.LIMIT*GF)
    allowed=bool(clean and peak<=1.75 and start<=1.5 and err<=.25 and not ruled)
    return dict(initial_gf=start,peak_gf=peak,hold_error_gf=err,extrapolated=int(ruled),
         live=int(clean),admissible=int(allowed),trip=int(y["trip"][-1]),
         clearance_um=(t.head.level-y["nose"][-1])*1.e6,
         ripple_gf=max(np.ptp(y["force"][trials].reshape(3,WIN),axis=1))/GF)


def means(data,n):
    return np.array([np.mean(data[i-WIN:i]) for i in (EDGE,EDGE+n,EDGE+n*2)])/GF


def compare(y,y0,n,delta):
    keys=("target","voltage","estimated","current","force","nose","pitch")
    for k in keys:
        v="estimate" if k=="estimated" else k
        need(np.array_equal(y[v][:EDGE],y0[v][:EDGE]),"counterfactual prefix "+v)
    need(delta!=0. and abs((y["target"][EDGE]-y0["target"][EDGE])/GF-delta)<1.e-12,
               "pressure perturbation")
    a=means(y["force"],n)
    ref=means(y0["force"],n)
    indicated=means(y["estimate"],n)
    diff=a-ref
    margin=abs(delta)*.25
    expected=np.array([delta,-delta])
    actual=max(abs(np.diff(a)-expected))
    causal=max(abs(np.diff(diff)-expected))
    claimed=max(abs(np.diff(indicated)-expected))
    # A reverse-direction command is required to reverse *actual*
    # pressure. A tiny drift has no credit for being a tiny absolute error.
    correct=min(np.diff(a)*expected)>0.
    return dict(before_gf=a[0],during_gf=a[1],return_gf=a[2],
        seen_gf=indicated[1]-indicated[0],actual_gf=a[1]-a[0],isolated_gf=diff[1],
        both_directions=int(correct),observed_error_gf=actual,caused_error_gf=causal,
        tail_gf=abs(diff[2]),reported_error_gf=claimed,
        no_step_gf=max(abs(np.diff(ref))),observed=int(actual<=margin),
        caused=int(causal<=margin and abs(diff[2])<=margin),claimed=int(claimed<=margin))


def run(t,g,pad,read,ms,delta,nstep=48):
    a=s.frames(t.head,step(delta,ms))
    spec=r.signature(t,g,pad,read)
    y=r.use(a,spec,nstep)
    audit,_=r.inventory(t.head,pad,y)
    score=stable(y,t,read,ms*20)
    record=dict(parameters=data_hash(spec.encode()),input=data_hash(a.tobytes()),
        signals=data_hash(np.array(list(y.values())).tobytes()),substeps=nstep)
    return y,score|audit,record


def evaluate(device,t,g,pad,read,ms,levels,nstep=48):
    y0,z0,reference=run(t,g,pad,read,ms,0.,nstep)
    for level in levels:
        for delta in (level,-level):
            y,z,runlog=run(t,g,pad,read,ms,delta,nstep)
            v=compare(y,y0,ms*20,delta)
            ok=int(z["admissible"] and z0["admissible"] and v["observed"] and v["caused"])
            row=rounded(dict(device=device,span_ms=ms,step_gf=delta,amount=level,read=read,
                     initial_valid=z0["admissible"],onset_um=t.head.onset*1.e6,
                     original_pos_mm=pad.start*1.e3,locus_um=pad.left*1.e6,
                     body_mg=t.head.disk*1.e6,spring=t.head.skin,**z,**v,full=ok))
            yield row,y,y0,dict(run=runlog,reference=reference)


def cases():
    # Fresh devices. Keep every abrupt surface in the count.
    for i in range(48):
        t,g,p,history=fs.prepare(i,SEED)
        for name,pad,read in options(i,p):
            yield name,i,t,g,pad,read,80,INCREMENTS,history,48


def reduction(rows):
    groups={}
    for x in rows:
        key=(x["mode"],x["span_ms"],x["amount"],x["surface"])
        groups.setdefault(key,{}).setdefault(x["device"],[]).append(x)
    for (name,ms,delta,surface),pair in groups.items():
        need(all(len(v)==2 and v[0]["step_gf"]==-v[1]["step_gf"] for v in pair.values()),
             "unpaired pressure tests")
        out=dict(mode=name,span_ms=ms,amount=delta,surface=surface,devices=len(pair))
        for k in ("admissible","both_directions","observed","caused","claimed","full"):
            out[k]=sum(all(q[k] for q in v) for v in pair.values())
        out["with_raw"]=sum(all(q["full"] and q["raw_gate"] for q in v) for v in pair.values())
        for key in ("observed_error_gf","caused_error_gf","tail_gf","no_step_gf","ripple_gf",
                   "hold_error_gf","peak_gf"):
            maxima=[max(q[key] for q in v) for v in pair.values()]
            for z in (50,95,100):out[key+"_p"+str(z)]=np.percentile(maxima,z)
        yield rounded(out)


def record_suite(name,group,record,extra=None):
    dest=OUT/name
    dest.mkdir(exist_ok=True,parents=True)
    rows=[]
    logs=[]
    for j,(label,i,t,g,pad,read,ms,series,history,nstep) in enumerate(group):
        batch=[]
        for row,y,y0,trace in evaluate(i,t,g,pad,read,ms,series,nstep):
            case=len(rows)
            rows.append(dict(case=case,mode=label,surface="abrupt" if not t.head.onset else "smooth",
                     raw_gate=history["gate"]["raw_accepted"],**row))
            batch.append(dict(case=case,**trace))
            if i in (0,1,2) and row["step_gf"] in (.025,.10):
                np.savez_compressed(dest/f"{case}.npz",**y,reference=y0["force"])
        logs.append(dict(input=history,mode=label,device=i,batch=batch))
        if j%10==0:print("ran",j,flush=True)
    meta=dict(build=r.rig()[1],source=digest(Path(__file__)),motion=fs.source(),test=extra,
              seed=SEED,cases=logs)
    save(EVIDENCE/(name+".csv"),tab(rows),record)
    save(EVIDENCE/(name+"_summary.csv"),tab(list(reduction(rows))),record)
    save(EVIDENCE/(name+".json"),canonical(meta),record)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    record_suite("resolution",cases(),cli.parse_args().record)
