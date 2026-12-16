"""Compare a soft film with a direct strike against the same damped object."""
import argparse
from dataclasses import replace
from pathlib import Path
from . import gel as k,OUT,EVIDENCE
import numpy as np
from ..held import digest,canonical
from ..baseline import save,tab

g,s,a=k.g,k.s,k.a
SEED=2893333


def program(m,i,goal,speed,band,rho):
    x=g.change(s.strategy(m,i,"native",goal,SEED),i,rho)
    return a.plan(x,arrival=min(.03,.30*goal),control=a.Law(band),push=speed)


def trials(i):
    m,h=a.upright(i,SEED)
    sheet=k.material(i,SEED)
    for goal in (.05,.10):
        for name,pace,response in (("ordinary",.0004,42.),("fast",.0008,72.),
                                   ("rush",.002,100.)):
            p=program(m,i,goal,pace,response,.95)
            yield name,p,sheet,goal,h,2.,48
        for name,style,rate,rho in (("relaxed",sheet,0.,.95),
                   ("stiffer",replace(sheet,mode=2),2.,.95),
                   ("sliding",replace(sheet,mode=3),2.,.95),
                   ("independent",sheet,2.,0.)):
            yield name,program(m,i,goal,.0004,42.,rho),style,goal,h,rate,48
    if i in (0,1,6,15,29,36,47):
        for steps in (96,192):
            yield "fine",program(m,i,.05,.0004,42.,.95),sheet,.05,h,2.,steps


def main(record):
    cache=OUT/"gel"
    cache.mkdir(exist_ok=True,parents=True)
    logs=[]
    rows=[]
    for i in range(48):
        traces=[]
        for name,m,p,goal,build,damping,steps in trials(i):
            case=len(rows)
            x,y,log=k.run(m,p,damping,goal,steps=steps)
            if name in ("ordinary","fast","rush"):
                plain,z,ref=a.absolute(m,goal,wait=.75,steps=steps)
                log["uncovered"]=ref
                previous=dict(reference_full=plain["strict"],reference_hit=plain["peak_gf"],
                            reference_hold=plain["hold"],reference_ms=plain["settle_ms"])
                if i in (0,2,6,15,20,42):
                    np.savez_compressed(cache/(str(case)+".npz"),
                                        **y,plain=z["force"],maximum=z["peak"])
            else:previous={}
            traces.append(dict(case=case,**log))
            rows.append(dict(case=case,group=name,device=i,**previous,**s.fields(x,y,m),**x))
        logs.append(dict(device=i,model=build,traces=traces))
        if i%4==0:print(i,len(rows),sum(x["ready"] for x in rows),flush=True)
    stats=list(s.summarize(rows))
    for x in stats:
        b=[v for v in rows if (v["group"],v["target_gf"],v["surface"])==
                              (x["group"],x["target_gf"],x["surface"])]
        x["within"]=sum(z["domain"] for z in b)
        x["accepted"]=sum(z["ready"] for z in b)
        x["original"]=sum(z["reference_full"] for z in b) if "reference_full" in b[0] else None
    save(EVIDENCE/"gel.csv",tab(rows),record)
    save(EVIDENCE/"gel_summary.csv",tab(stats),record)
    save(EVIDENCE/"gel.json",canonical(dict(plant=k.sources(),analysis=digest(Path(__file__)),
          seed=SEED,devices=logs)),record)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    main(cli.parse_args().record)
