"""Select a fixed force controller against competing contact models.

The search uses a small common training set. Save a ranked trace. A
separate set assesses generalization. All scores are engineering choices.
"""
import argparse
from functools import lru_cache

import numpy as np
from scipy.stats import qmc

from ..baseline import save, tab
from ..held import Mismatch, need
from . import EVIDENCE, GF, OUT
from .reference import rounded
from .touch import OBS, JOBS, start, different, measure
from .relax import wu, rapid
from .finger import run, FS, maps, LOOP
from .detent import Readhead

# Preserve the load history. Do not initialize a new controller for steps.
TRAIN = (
    ("light", .1, 1., .208),
    ("dead", .1, 1., 2.568),
    ("hard", .1, 1., .952),
    ("stiff", .1, 1., 5.07),
    ("changed", .1, 1., 1.79),
    ("soft", .1, 1., 3.752),
    ("relax", .1, 1., 4.973),
    ("relax", .016, .5, 5.5),
    ("rapid", .1, 1., .637),
    ("residual", .1, 1., .616),
    ("damped", .5, 1., 4.16),
    ("stiff", 1., 1., 1.02),
)
SPECS = JOBS|dict(relax=wu("B")|dict(viscous=1.),rapid=rapid()|dict(viscous=1.),
                  residual=dict(viscous=.8))
FINE = dict(bits=16,sigma_deg=.01,read_us=30.,rate=FS,signal_uV=4000.,range_N=7.649)
FINE_HEAD = Readhead("fine",16,.01,0.,30.)
BOUND = {
    "push": (.05,2.0), "omega": (20.,365.), "damping": (4.,28.),
    "drag": (.1,10.), "bandwidth": (12.,155.), "lead": (.00045,.0065),
    "rate_hz": (170.,950.), "force_hz": (115.,905.),
    "mass": (.025,.065), "balance_fraction": (.4,1.),
}
LIMITS = np.log(list(BOUND.values()))


def decode(x):
    param=np.exp(LIMITS[:,0]+x*(LIMITS[:,1]-LIMITS[:,0]))
    raw={k:float(f"{v:.7g}") for k,v in zip(BOUND,param,strict=True)}
    raw["integrate"]=round(raw.pop("omega")*(1.+raw["push"]),6)
    return OBS|raw


def encode(law):
    p=dict(law,omega=law["integrate"]/(1.+law["push"]))
    x=np.log([(LOOP|p)[k] for k in BOUND])
    return np.clip((x-LIMITS[:,0])/(LIMITS[:,1]-LIMITS[:,0]),0.,1.)


@lru_cache
def course(fine=False):
    table=maps(FINE_HEAD) if fine else maps()
    extra=different(.22).copy()
    extra[2]=table[2]
    trials=[]
    for i,(job,force,step,theta) in enumerate(TRAIN):
        w=SPECS[job]|dict(theta=theta,seed=202603+i*3)
        w|=FINE if fine else {}
        trials.append((start(force, step),w,extra if job=="residual" else table))
    return trials


def loss(y):
    # Divide the tail by a notional quarter gram-force. Penalize pressure
    # peaks separately. Score the transients without clipping late errors.
    m=measure(y)
    if m["stopped"] or m["overload"] or m["travel_mm"]>5.:
        return 1000.+m["travel_mm"]+m["peak_error_gf"]
    s=y.request[0]/GF
    e=abs(y.actual-y.request)/GF
    after=np.mean(np.minimum(e[round(.035*FS):round(.175*FS)],s))/s
    carry=np.mean(np.minimum(e[round(.240*FS):round(.305*FS)],5.))
    peak=max(m["overshoot_gf"],0.)/(.5+.02*s)
    return ((m["level_gf"]+m["step_error_gf"]+.5*m["peak_error_gf"])/.25
            +peak+8.*after+2.*carry)


def score(law,trials):
    losses=[]
    for u,w,table in trials:
        try:
            value=loss(run(u,w,law,table))
        except Mismatch as e:
            if "divergent state" not in str(e):
                raise
            value=1.e6
        losses.append(value)
        # Every rejected candidate already exceeds the default score on
        # a single training task. It cannot enter the local search.
        if value>=1000.:
            return dict(loss=value,typical=None,worst=None,n=len(losses))
    mean=float(np.mean(losses))
    return dict(loss=.5*(max(losses)+mean),typical=mean,worst=max(losses),n=len(losses))


def tune(fine=False, power=8):
    trials=course(fine)
    search=qmc.Sobol(len(BOUND),scramble=True,seed=20931)
    x0=encode(OBS)
    cloud=np.vstack((x0,search.random_base2(power)))
    rows=[]
    for epoch in range(4):
        results=[]
        for k,x in enumerate(cloud):
            law=decode(x)
            raw=score(law,trials)
            value=raw["loss"]
            results.append(value)
            rows.append(rounded(dict(epoch=epoch,id=k,**raw,**law),8))
        idx=np.argsort(results,kind="stable")[:4]
        need(results[idx[0]]<1000., "no eligible controller")
        best=cloud[idx]
        print("fine" if fine else "wide",epoch,round(results[idx[0]],4),
              decode(best[0]),flush=True)
        if epoch<3:
            # Each generation perturbs four leading settings in log space.
            local=qmc.Sobol(len(BOUND),scramble=True,seed=13370+epoch)
            jitter=(local.random_base2(power-1)-.5)*(.5**(epoch+1))
            cloud=np.clip(np.vstack((best,best[np.arange(len(jitter))%4]+jitter)),0.,1.)
    OUT.mkdir(parents=True,exist_ok=True)
    label="fine" if fine else "wide"
    (OUT/("tuning-"+label+".csv")).write_text(tab(rows))
    chosen=[dict(head=label,**rows[0])]
    for epoch in range(4):
        pick=min((a for a in rows if a["epoch"]==epoch),key=lambda a:a["loss"])
        chosen.append(dict(head=label,**pick))
    return chosen


def main(record=False):
    rows=[]
    for fine in (False,True):
        rows+=tune(fine)
    save(EVIDENCE/"tuning.csv",tab(rows),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(ap.parse_args().record)
