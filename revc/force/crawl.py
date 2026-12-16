"""Can a nearly stationary guide approach an abrupt contact quietly enough?"""
import argparse
from dataclasses import replace
from pathlib import Path
import numpy as np
from ..baseline import save,tab
from ..held import digest,canonical
from . import EVIDENCE,OUT,GF,drift as g
from .reference import rounded

s,a=g.s,g.a
SEED=770341


def quiet(m,angle=1.,drive=1.,gain=1.,derivative=1.,pace=32.,target=.05):
    h=m.t.head
    head=replace(h,pitch=h.pitch*angle,pos_noise=h.pos_noise*angle,
                 i_pitch=h.i_pitch*drive,v_step=h.v_step*drive)
    u=a.plan(m,push=pace*1.e-6,control=a.Law(52.),arrival=target*.3,
             stiffness=620.*gain,damping=5.4*derivative)
    return replace(u,t=replace(u.t,head=head))


def cases(m):
    # Keep displacement authority and commands fixed for each comparison.
    # The softer gains reduce response to position count and speed errors.
    mild=dict(gain=150./620.,derivative=.4/5.4)
    for k,opt in (("fast",dict(pace=400.)),("slow",{}),("position",dict(angle=.1)),
        ("drive",dict(drive=.1)),("both",dict(angle=.1,drive=.1)),
        ("soft",mild),("softer_slow",mild|dict(pace=16.)),
        ("half_rate",dict(pace=16.)),("fine_slow",dict(angle=.1,drive=.1,pace=16.)),
        ("soft_fine",mild|dict(angle=.1,pace=16.))):
        rate=opt.get("pace",32.)
        yield k,quiet(m,**opt),dict(target=.05,wait={400.:.6,32.:3.15,16.:5.25}[rate])


def arrival(y,h,t):
    k=int(y["touch"][-1])
    v_std=v_max=v_mean=vhit=None
    if k>601:
        v=y["face_w"]-np.cos(y["pitch"])*h.pad.start*y["turn"]
        prior=v[k-600:k]*1.e6
        v_std=np.std(prior)
        v_max=np.max(prior)
        v_mean=np.mean(prior)
        vhit=v[k-1]*1.e6
    limit=1.5*t*GF/h.t.head.drag
    return rounded(dict(mean_um_s=v_mean,std_um_s=v_std,maximum_um_s=v_max,impact_um_s=vhit,
                hypothetical_um_s=limit*1.e6,permitted_um_s=h.t.regulator.poke*1.e6,
                sigma_um=h.t.head.pos_noise*1.e6,count_um=h.t.head.pitch*1.e6,
                guide_N_m=h.t.regulator.k_position,viscous=h.t.regulator.d_position,
                initial_pressure_ms=(k-800)*.05 if k>=800 else None))


def run(record):
    logs=[]
    rows=[]
    cache=OUT/"crawl"
    cache.mkdir(exist_ok=True,parents=True)
    for i in range(0,144,6):
        u,history=a.upright(i,SEED,travel=.000060)
        base=g.change(s.strategy(u,i,"native",.05,SEED),i,.95)
        series=[]
        for label,m,p in cases(base):
            case=len(rows)
            x,y,h=a.absolute(m,**p)
            obs=arrival(y,m,.05)
            rows.append(dict(case=case,device=i,group=label,**s.fields(x,y,m),**obs,**x))
            series.append(dict(case=case,**h))
            if i in (0,6,12):
                start=max(0,x["touch"]-1600)
                np.savez_compressed(cache/(str(case)+".npz"),
                   **{k:v[start:start+5400] for k,v in y.items()})
        logs.append(dict(device=i,assembly=history,logs=series))
        print("approach",i,len(rows),sum(x["strict"] for x in rows),flush=True)
    save(EVIDENCE/"crawl.csv",tab(rows),record)
    save(EVIDENCE/"crawl_summary.csv",tab(list(s.summarize(rows))),record)
    save(EVIDENCE/"crawl.json",canonical(dict(study=digest(Path(__file__)),
          inputs=a.sources(),generator=digest(Path(g.__file__)),family=digest(Path(s.__file__)),
          trials=logs,seed=SEED)),record)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    run(cli.parse_args().record)
