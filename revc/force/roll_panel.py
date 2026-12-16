"""Roll the contact across a simulated moving pad. Compare matched instruments."""
import argparse
from dataclasses import replace
from pathlib import Path
import numpy as np

from ..held import digest,data_hash,canonical
from ..baseline import save,tab
from . import EVIDENCE,OUT,GF
from . import rolling as r
from .reference import rounded

s,h,b=r.s,r.h,r.b
SEED=7072955


def make(i,seed=SEED):
    # Apply the same free guide calibration to all sensor choices.
    # Give the two sides independent optical errors but a shared spring.
    initial=b.q.equipment(i,"paired_tare",seed=seed)
    t,meta=b.fit(initial)
    k=h.unit(i,"warm",seed+1)
    g=replace(h.unit(i,"warm",seed+2),spring=k.spring,warm_ratio=k.warm_ratio)
    u=np.random.default_rng([seed,i,37]).uniform
    radius=u(.0039,.0048)
    inertia=t.head.disk*radius**2/4.
    dx=u(.0015,.0029)*(1. if i%2 else -1.)
    travel=r.Pad(inertia=inertia,guide=u(.0004,.00085),viscous=u(.0000001,.0000004),
                radius=u(.00285,.00315),start=dx,finish=-dx,
                left=u(.0028,.0032),right=u(.0028,.0032),width=u(.018,.062),
                begin=u(.512,.543))
    return t,g,travel,meta


def layouts(q):
    # Translation only, static off-centre load, rolling and two guide
    # experiments. The stiff guide is a design target.
    yield "middle",replace(q,start=0.,finish=0.)
    yield "side",replace(q,finish=q.start)
    yield "rolling",q
    yield "stiff",replace(q,guide=q.guide*6.)
    yield "fast",replace(q,guide=q.guide*6.,width=.003)


def trials():
    for i in range(64):
        t,g,pad,meta=make(i)
        for group,x in layouts(pad):
            for read in r.CASES:
                yield group,read,i,t,g,x,meta,48
    for i in (0,2,5,7,15,32):
        t,g,pad,meta=make(i)
        for trial in ("rolling","fast"):
            for n in (24,96,192):
                yield trial+str(n),"both",i,t,g,dict(layouts(pad))[trial],meta,n


def compact(rows):
    groups={}
    for z in rows:
        groups.setdefault((z["group"],z["status"],z["law"]),[]).append(z)
    for (group,reader,law),items in groups.items():
        v={k:sum(x[k] for x in items) for k in (
            "all_tests","calibrated_pass","extrapolated","early","false_pass","complete")}
        for key in ("peak_deg","windows_gf","step_error_gf","peak_gf","delivered_gf","edge_um",
                    "balance_uJ"):
            col=[x[key] for x in items]
            for quant in (50,95,100):
                v[key+"_p"+str(quant)]=np.percentile(col,quant)
        yield rounded(dict(group=group,status=reader,law=law,n=len(items),
               veto=sum(x["trip"]>=0 for x in items),**v))


def study(suite,name,record,generator=None):
    output=OUT/name
    output.mkdir(exist_ok=True,parents=True)
    logs=[]
    rows=[]
    for j,(group,read,i,t,g,pad,cal,steps) in enumerate(suite):
        target=s.step_script(begin=.04,seek=.49,hold=.08,end=.07)
        a=s.frames(t.head,target)
        parameters=r.signature(t,g,pad,read)
        y=r.use(a,parameters,steps)
        result=r.score(t,pad,y,read)
        law="smooth" if t.head.onset else "abrupt"
        rows.append(rounded(dict(case=j,device=i,group=group,law=law,substeps=steps,
                    lever_mm=pad.start*1000.,span_ms=pad.width*1.e3,
                    guide_mNm_rad=1.e3*pad.guide,**result)))
        logs.append(dict(case=j,model=data_hash(parameters.encode()),
                    input=data_hash(a.tobytes()),steps=steps,calibration=cal,
                    response=data_hash(np.array(list(y.values())).tobytes())))
        if i in (0,1,2,5,7) and steps==48:
            np.savez_compressed(output/f"{j}.npz",**y)
        if j%60==0:print("completed",j,flush=True)
    meta=dict(build=r.rig()[1],experiments=digest(Path(__file__)),test=generator,
                frame=digest(Path(r.__file__)),cases=logs,
                calibration=digest(Path(b.__file__)),**r.f.sources(None))
    save(EVIDENCE/(name+".csv"),tab(rows),record)
    save(EVIDENCE/(name+".json"),canonical(meta),record)
    save(EVIDENCE/(name+"_summary.csv"),tab(list(compact(rows))),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    study(trials(),"roll_panel",p.parse_args().record)
