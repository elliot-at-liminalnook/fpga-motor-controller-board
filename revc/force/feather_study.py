"""Press gently from a gap. Score the first impact as well as the hold."""
import argparse
from collections import defaultdict
from dataclasses import replace
from pathlib import Path
import numpy as np
from ..baseline import tab,save
from ..held import canonical,digest,need
from . import feather as a,OUT,EVIDENCE,GF
from .reference import rounded

SEED=193758
PACK=range(48)
SMALL=(.025,.05,.10,.25)


def adjust(model,flank):
    if flank=="mirror":return a.reference_pair(model,-1,.85)
    if flank=="locked":return a.reference_pair(model,1,.85)
    if flank=="still":
        return replace(model,t=replace(model.t,model=replace(model.t.model,slide=0.)),
                            other=replace(model.other,actual=replace(model.other.actual,slide=0.)))
    if flank=="blank":return a.reference_pair(model,1,.85)
    need(flank in ("native","single","alternate","old","fast"),"sensor family")
    return model


def strategy(m,i,style,value,seed=SEED):
    reader={"single":"edge","alternate":"bridge","blank":"blank"}.get(style,"both")
    u=adjust(a.select(m,reader,i,seed),style)
    response={"old":0.,"fast":72.}.get(style,42.)
    rate=.00080 if style=="fast" else .0004
    return a.plan(u,push=rate,arrival=min(.03,value*.30),control=a.Law(response))


def comparison(i,m):
    for amount in SMALL:
        opts=dict(target=amount,wait=1.32 if amount==.025 else .75 if amount==.05 else .58)
        for mode in ("old","native","mirror","blank","fast"):
            yield mode,strategy(m,i,mode,amount),opts
    for mode in ("locked","still","single","alternate"):
        yield mode,strategy(m,i,mode,.10),dict(target=.10)
    if i in (0,1,2,6,9,17,20,27,36,43):
        yield "half_dt",strategy(m,i,"mirror",.1),dict(steps=96)
        yield "quarter_dt",strategy(m,i,"mirror",.1),dict(steps=192)


def poses(i,m):
    # Compare a stationary but changed pose with the same noisy readings.
    # A cosine error here is a gravity projection error in standard g.
    model=strategy(m,i,"mirror",.1)
    r=np.random.default_rng([SEED,i,156]).uniform
    cd,cm,err=r(.90,1.10),r(.95,1.05),r(-.01,.01)
    for x in (-.35,-1.):
        for label,options in (
                  ("none",(0.,1.,1.)),("carriage",(x+err,cm,0.)),
                  ("pose",(x+err,cm,cd)),("known",(x,1.,1.))):
            yield label+str(int(-x*100)),a.incline(model,x,*options),dict()


def fields(result,y,model):
    t=model.t
    d=t.head
    v=model.other.actual
    n=result["touch"]
    u=y["time"] if "time" in y else (1.+y["j"])*a.s.FRAME
    incoming=None
    if n>=0:
        k=max(0,n-1)
        incoming=(y["face_w"][k]-np.cos(y["pitch"][k])*y["turn"][k]*model.pad.start)
    return rounded(dict(surface="smooth" if d.onset else "abrupt",reader=model.reader,
           stiffness=d.wall,loss=d.drag,depth_um=d.onset*1.e6,skin=d.skin,disk_mg=d.disk*1.e6,
           rise_um=t.model.slide*1.e6,opposite_um=v.slide*1.e6,rest_um=model.sag*1.e6,
           true_change_gf=d.skin*model.sag/GF,estimate_change_gf=t.regulator.zeroed/GF,
           nose_mm_s=incoming*1.e3 if n>=0 else None,
           acceleration_g=max(abs(np.diff(y["face_w"])))/(a.G*a.s.FRAME),
           zero_demand=t.trim,limit_um=t.regulator.poke*1.e6,
           approach_peak_ms=u[np.argmax(y["peak"])]*1.e3,response=model.law.response,
           at_end_ms=u[-1]*1.e3,stop=int(max(y["limit"])>0.),back=int(max(y["heavy"])>0.),
           before_gf=max(y["peak"][y["j"]<np.argmax(y["target"]>0.)])/GF,
           any_touch=int(n>=0)))


def summarize(items,keys=("group","target_gf","surface")):
    groups=defaultdict(list)
    for x in items:groups[tuple(x[k] for k in keys)].append(x)
    for k,rows in groups.items():
        def sample(key):return [z[key] for z in rows if z[key]!=None]
        stats={name:sum(sample(name)) for name in ("any_touch","early","hold","indication_ok",
                            "strict_hold","live","hit_ok","full","strict","stop","back")}
        stats["trips"]=sum(x["trip"]>=0 for x in rows)
        stats["false_comfort"]=sum(x["indication_ok"] and not x["hold"] for x in rows)
        stats["moving_good"]=sum(x["indication_ok"] and not x["full"] for x in rows)
        allstats=dict(zip(keys,k))|dict(total=len(rows))|stats
        for key in ("peak_gf","max_error_gf","error_mean_gf","ripple_gf","latency_ms",
                    "settle_ms","press_ms","active_mW","release_um"):
            v=np.abs(sample(key))
            for q in (50,95,100):
                allstats[key+"_"+str(q)]=np.percentile(v,q) if len(v)>0 else None
        yield rounded(allstats)


def record(name,trials,write):
    rows=[]
    logs=[]
    cache=OUT/name
    cache.mkdir(exist_ok=True,parents=True)
    for i in PACK:
        m,history=a.upright(i,SEED)
        events=[]
        for group,model,opts in trials(i,m):
            case=len(rows)
            row,y,log=a.absolute(model,**opts)
            events.append(dict(case=case,**log))
            rows.append(dict(case=case,device=i,group=group,
                steps=opts.get("steps",48))|fields(row,y,model)|row)
            if i in (0,1,2,6,9,31) and group in ("old","native","mirror","blank","pose100","none100"):
                np.savez_compressed(cache/(str(case)+".npz"),**y)
        logs.append(dict(device=i,assembly=history,runs=events))
        if i%3==0:print(name,i,len(rows),sum(x["strict"] for x in rows),flush=True)
    meta=dict(study=digest(Path(__file__)),seed=SEED,inputs=a.sources(),devices=logs)
    save(EVIDENCE/(name+".csv"),tab(rows),write)
    save(EVIDENCE/(name+"_summary.csv"),tab(list(summarize(rows))),write)
    save(EVIDENCE/(name+".json"),canonical(meta),write)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    cli.add_argument("--only",choices=("feather_touch","feather_pose"))
    opt=cli.parse_args()
    for name,task in (("feather_touch",comparison),("feather_pose",poses)):
        if opt.only and opt.only!=name:continue
        record(name,task,opt.record)
