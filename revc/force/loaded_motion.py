"""A fixed threshold and a small arm displacement on an unseen grip panel."""
from dataclasses import replace
from pathlib import Path
import argparse
import numpy as np

from . import loaded_step as t,GF,EVIDENCE
from .pinch import MOTION
from .reference import rounded
from ..held import digest,data_hash,canonical,need
from ..baseline import save,tab

SEED=9180263
f=t.f
s=t.s
COMMANDS=(0.,1.,-1.,.5,-.5,.25,-.25,.1,-.1)
HEIGHTS=(0.,25.e-6)
EDGE=200               # 10 ms into the command
DURATION=600           # 30 ms from rest to rest
LIMIT=.25              # gf


def bump():
    # sin^4 returns to rest with zero velocity and acceleration.
    v=np.sin(np.pi*np.arange(1,DURATION+1)/DURATION)**4
    v[-1]=0.
    return v


def single(values,span):
    """Only the two traces and the scheduled edge are visible."""
    need(values.shape==(2,8900) and span in (400,900,2400,4000)
         and np.isfinite(values).all(),"observations")
    end=t.WIDTH+span
    start=end-900 if span==4000 else t.WIDTH
    delta=values[:,start:end].mean(axis=1)-values[:,:t.WIDTH].mean(axis=1)
    if min(delta)>LIMIT:return 1
    if max(delta)<-LIMIT:return -1
    if max(abs(delta))<=LIMIT:return 0
    return 2  # disagreement, no credit


def challenge(d,gf,height):
    scene=t.change(d,gf)
    j,_=f.base.frames(d)
    motion=d.path.copy()
    k=list(MOTION).index("lift")
    need(np.ptp(motion[j:j+4000,k])<1.e-10,"support moving before challenge")
    motion[j+EDGE:j+EDGE+DURATION,k]+=height*bump()
    return replace(scene,path=motion)


def trial(part,grid=1):
    d,valid,_=f.settings(part,"same",grid)
    setup=s.stage.generate(part,d,s.options()["search"])
    j,n=f.base.frames(d)
    before={}
    paired={}
    lead=t.WIDTH+EDGE
    for height in HEIGHTS:
        for gf in COMMANDS:
            scene=challenge(d,gf,height)
            y,r,u=s.stage.run(f.BODIES["centre"],scene,setup)
            all_signals=(*y,r,u)
            prior=f.histories(all_signals,j)
            near=f.histories(all_signals,j+EDGE)
            actual,sensed=t.data(y,scene)
            if not height:
                before[gf]=near
                paired[gf]=actual,sensed
                if not gf:common=prior
            need(common==prior and before[gf]==near,"premature response")
            if gf==0.:reference=y,actual
            values=t.score(y,r,u,scene,setup,reference,valid)
            if not gf:control=values
            values.update(t.judges(values,control,gf))
            truth,shown=paired[gf]
            gap=abs(actual-truth)
            observed=abs(sensed-shown)
            region=slice(lead,t.WIDTH+n)
            means=actual[:,region]-4.5/GF-gf
            peak=np.max(gap[:,region],axis=0)
            read=np.max(observed[:,region],axis=0)
            def cross(signal):
                start=np.flatnonzero(signal>LIMIT)
                return .05*start[0] if len(start) else None
            for k,source in (("delivered",actual),("indicated",sensed)):
                for span in (400,900,2400,4000):
                    values[f"sign_{k}_{span}"]=single(source,span)
            k=int(np.argmax(peak))
            fields=dict(seed=part.seed,index=part.i,refine=grid,command_gf=gf,bump_um=height*1.e6,
                bump_peak_gf=peak[k],bump_at_ms=.05*k if height else None,
                reader_peak_gf=max(read),reader_at_true_gf=read[k],
                bump_cross_ms=cross(peak),reader_cross_ms=cross(read),
                excess_ms=.05*sum(peak>LIMIT),after_gf=np.max(abs(means)))
            yield rounded(fields|values,10),dict(before=prior,pre_motion=near,
                series=[data_hash(z.tobytes()) for z in all_signals],path=data_hash(scene.path.tobytes()))


def source():
    return dict(operations=digest(Path(__file__)),step=t.source(),seed=SEED,
                commands=list(COMMANDS),amplitudes=list(HEIGHTS),delay=EDGE,length=DURATION,limit=LIMIT)


def main(record=False):
    records=[]
    history=[]
    inputs=source()
    for part in f.base.panel(SEED):
        rows=list(trial(part))
        for r,h in rows:
            records.append(r)
            history.append(h)
        print(part.i,"passed",sum(r["complete"] or 0 for r,_ in rows),
              "bump",rows[len(COMMANDS)][0]["bump_peak_gf"],flush=True)
    need(len(records)==216 and inputs==source(),"incomplete trials")
    save(EVIDENCE/"loaded_motion.csv",tab(records),record)
    save(EVIDENCE/"loaded_motion.json",canonical(inputs|dict(items=history)),record)


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--record",action="store_true")
    main(a.parse_args().record)
