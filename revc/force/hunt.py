"""Screen moving-reference controllers and progressive springs together.

A continuous-stiffness response test precedes every time simulation.
The candidate encoding never sees the actual force or the hidden world.
Early rejection is allowed to lose good designs. This is a search for
counterexamples and useful settings, not a global optimality proof.
"""
import argparse
import csv
from functools import lru_cache
import math

import numpy as np
from scipy.stats import qmc

from ..baseline import save, tab
from ..held import need, Mismatch
from . import EVIDENCE, OUT
from .admittance import endpoint
from .campaign import BASE, STAGE, SEED, world, assessment, LEVELS
from .finger import run, FS, LOOP
from .reference import rounded
from .unseen import stimulus, spectrum

# A linear stiffness plus curvature times absolute travel gives tangent
# stiffness, k(F) = sqrt(k0^2 + 2 curvature |F|), either direction.
CENTER = dict(series=600.,curve=800000.,transfer=2.)
FIRST = BASE|dict(boost=2.,boost_hz=140.,boost_error=.003,boost_below=.055,
                follow_hz=4.,follow_speed=.0013,follow_above=.17)
LIMITS = dict(series=(350.,1100.),curve=(4.8e5,1.90e6),transfer=(.45,4.75),
              anchor=(7200.,36000.),integrate=(1150.,3950.),push=(.12,2.6),
              damping=(15.,72.),bandwidth=(97.,480.),force_hz=(170.,950.),
              portion=(.2,1.),mass=(.026,.055),boost=(.6,3.5),boost_hz=(25.,380.),
              follow_hz=(1.8,8.),velocity_limit=(.034,.083))
BOUNDS = np.log(list(LIMITS.values()))
GRID = np.geomspace(.5,4000.,200)

# Loading and unloading challenges and a range of dry friction and angles.
TRAIN = (
    ("one",1),("one",13),("pinch",5),("pinch",1),
    ("gentle",13),("pinch",13),("one",29),("gentle",1),
    ("fine",6),("support",9),("pinch",6),("gentle",28),
    ("one",2),("support",13),("pinch",28),("one",61),
)


def decode(x):
    values=np.exp(BOUNDS[:,0]+(BOUNDS[:,1]-BOUNDS[:,0])*x)
    spec={k:float(f"{v:.7g}") for k,v in zip(LIMITS,values,strict=True)}
    stage={k:spec.pop(k) for k in CENTER}
    return stage,FIRST|spec


def encode(stage,law):
    cfg=LOOP|stage|law
    values=np.log([cfg[k] for k in LIMITS])
    return np.clip((values-BOUNDS[:,0])/(BOUNDS[:,1]-BOUNDS[:,0]),0.,1.)


def settings(i,stage,style="mechanics",seed=SEED):
    w=world(i,style,seed)
    a,b=w["series"],w["series"]+w["progressive"]
    w.update(series=stage["series"]*a/STAGE["series"],
             curve=stage["curve"]*b/(STAGE["series"]+STAGE["progressive"]),
             progressive=0.,knee=0.,
             transfer=stage["transfer"]*w["transfer"]/STAGE["transfer"])
    return w


def tangent(w,f):
    return math.sqrt(w["series"]**2+2.*abs(f)*w["curve"])


def sliding(w,f):
    return w|dict(series=tangent(w,f),curve=0.,dry=0.,output_dry=0.,per_load=0.,
                  pre=0.,hard_share=0.,gap=0.,g1=0.,g2=0.,g3=0.)


def local(law,f):
    """Fixed gain at a steady preload. Scheduling slopes multiply zero error."""
    c=law.copy()
    d=c.get("boost_below",0.)
    if d: c["boost"]*=min(1.,max(0.,2.-abs(f)/d))
    value=c.get("follow_above",0.)
    if value:
        part=min(1.,max(0.,abs(f)/value-1.))
        c["follow_share"]=c.get("follow_share",1.)*part
        if part==0.: c["follow_hz"]=0.
    c["boost_below"]=c["follow_above"]=0.
    return c


def harmonic(stage,law):
    # Negative damping is evidence against a setting. The finite scan is
    # not a substitute for checking reference levels and free dynamics.
    low=1.e6
    for i in (13,29,5):
        w=settings(i,stage)
        for f in (.055,4.2,.16):
            free=endpoint(GRID,sliding(w,f),local(law,f))[0]
            loss=np.real(1./free)
            low=min(low, float(min(loss[GRID>=5.])))
            if low<.08 or min(loss)<0.:
                return False,low
    return True,low


@lru_cache
def work(i,task):
    return stimulus(task),spectrum(i,True,SEED)


def score(y,task):
    # Unacceptable motion always loses to the initial seed. Keep the
    # contact transient, sign, energy and final guard bands distinct.
    load,step=LEVELS[task]
    m=assessment(y,step)
    if not m["valid"]:
        return 1.e4+m["travel_mm"]
    c=0.25 if load<1. else .5
    peak=max(0.,m["overshoot_gf"])/(.5+1.4*load)
    error=m["peak_error_gf"]/c
    delta=m["step_error_gf"]/(.25*step)
    mean=m["level_gf"]/.25
    u=y.request
    contact=np.mean(abs(u[:FS//5]-y.actual[:FS//5]))/load
    # Measure the middle half of the up-step, before the 45 ms scoring window.
    a=slice(round(.36*FS),round(.46*FS))
    early=np.mean(abs(u[a]-y.actual[a]))/(step*.00980665)
    return error+delta+mean+.45*peak+4.*contact+1.25*early


def assess(x,count,best=np.inf):
    stage,law=decode(x)
    ok,damp=harmonic(stage,law)
    if not ok: return 1.e6-damp,0,damp
    losses=[]
    for t,i in TRAIN[:count]:
        u,tab=work(i,t)
        try:
            y=run(u,settings(i,stage),law,tab)
            value=score(y,t)
        except Mismatch as e:
            if "divergent" not in str(e) and "transmission needs" not in str(e): raise
            value=2.e4
        losses.append(value)
        # This lower bound uses only nonnegative terms. The training
        # curriculum changes, so previous candidates are re-evaluated.
        rank=.55*max(losses)+.45*sum(losses)/count
        if rank>max(2.*best,1000.) or (len(losses)>=4 and rank>2.*best):
            return rank,len(losses),damp
    return rank,count,damp


def optimize():
    initial=encode(CENTER,FIRST)
    sample=qmc.Sobol(len(LIMITS),scramble=True,seed=795761)
    proposals=sample.random_base2(10)
    rng=np.random.default_rng(73126)
    # Mix broad acquisition with local changes of the incumbent.
    proposals[:384]=np.clip(initial+.13*rng.normal(size=proposals[:384].shape),0.,1.)
    candidates=np.vstack((initial,proposals))
    histories=[]
    winners=[]
    for epoch,count in enumerate([4,8,12,16]):
        records=[]
        best=np.inf
        for index,x in enumerate(candidates):
            value,n,minimum=assess(x,count,best)
            if n==count: best=min(best,value)
            stage,law=decode(x)
            records.append(rounded(dict(round=epoch,index=index,tasks=count,ran=n,
                               loss=value,high_min_Ns_m=minimum,**stage,**law),8))
        histories.extend(records)
        ranked=sorted((m for m in records if m["ran"]==count),key=lambda m:m["loss"])
        need(len(ranked)>=8,"no robust survivors")
        winners.extend(ranked[:4])
        print(epoch,count,len(records),len(ranked),ranked[0],flush=True)
        if epoch<3:
            survivors=[r["index"] for r in ranked[:(24 if epoch==0 else 12)]]
            accepted=candidates[survivors]
            around=np.repeat(accepted[:8],14,axis=0)
            shifts=rng.normal(size=around.shape)*(.08,.048,.025)[epoch]
            candidates=np.vstack((initial,accepted,np.clip(around+shifts,0.,1.)))
    return histories,winners


def best():
    with (EVIDENCE/"control_search.csv").open() as src:
        rows=list(csv.DictReader(src))
    need(len(rows)==16 and all(int(r["tasks"])==int(r["ran"]) for r in rows),"incomplete search")
    result=rows[-4]
    return ({k:float(result[k]) for k in CENTER},
            {k:float(v) for k,v in result.items() if k in LOOP})


def main(record=False):
    rows,candidates=optimize()
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"hunt-all.csv").write_text(tab(rows))
    save(EVIDENCE/"control_search.csv",tab(candidates),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(ap.parse_args().record)
