"""Follow a slowly yielding object without chasing motion on a hard stop."""
import argparse

import numpy as np

from ..baseline import save,tab
from . import OUT,EVIDENCE,GF
from .delicate import TRIAL,sequence
from .strength import world as fixture
from .encounter import specimen
from .unseen import PADS,spectrum
from .face_trial import CHOICE
from .finger import run
from .grip_panel import change
from .profiles import setup
from .reference import rounded


def approach(q,name):
    if name=="base": return q
    if name=="fixed": return change(q,follow_hz=0.)
    q=change(q,follow_hz=14.,follow_above=.17)
    if name=="always": return q
    if name=="compression": return change(q,follow_gate=2.,follow_compliance=.76)
    if name=="motion": return change(q,follow_gate=1.,follow_motion=4.e-6)
    if name=="creep": return change(q,follow_gate=3.,follow_motion=4.e-6)
    raise ValueError("unknown observation")


OPTIONS=("fixed","always","compression","motion","creep")


def design(load,name):
    return approach(setup(load,CHOICE,"base" if name=="base" else "pressure"),name)


def conditions(i,group,seed,q):
    if group=="fixtures":
        gap,w=fixture(i,q,seed)
        label=str(round(1./w["pad"]))+"N/m"
    elif group=="range":
        gap,w=specimen(i,q["stage"],seed,q["style"])
        w["tip_mass"]*=q["place"]
        w|=q["extra"]
        label=PADS[i%8]
    else: raise ValueError("unknown objects")
    return gap,w,label


def read(i,q,group,name,seed=TRIAL,inputs=None):
    gap,w,label=conditions(i,group,seed,q)
    u,moves,plan=sequence(q,gap)
    if inputs: inputs(w,u,moves,plan)
    a,b,c,d,e,n=plan.marks()
    y=run(u[:c],w,q["law"],spectrum(i,True,seed))
    k=moves[1]["at"]
    offset=slice(k-900,k)
    span=slice(k-400,k)
    old=slice(k-2400,k-2000)
    time_error=(y.actual-y.request)/GF
    drift=np.mean(y.x[span])-np.mean(y.x[old])
    limit=max(abs(time_error[j-900:j]).max() for j in (k,k+4000,c))
    rise=np.mean(y.actual[k+3100:k+4000]-y.actual[offset])/GF
    return rounded(dict(name=name,i=i,material=label,force_N=plan.high,
        seed=seed,probe=y.scale[a-1],ramp=y.scale[b-1],late=y.scale[k-1],
        drift_um=1.e6*drift,detected_um=1.e6*np.mean(y.yielding[span]),
        fraction=np.mean(y.follow[offset]),error_gf=np.mean(time_error[offset]),
        first_gf=max(abs(time_error[offset])),peak_gf=limit,
        rise_gf=rise,detected=np.mean(y.follow[b:c]),upper_gf=max(abs(time_error[a:b])),
        sticking=np.mean(y.stuck[k-2000:k]),tripped=int(y.over[-1] or y.digital[-1]),
        space_mm=max(abs(y.x))*1000.,set=group),8)


def aggregates(rows):
    for name in ("base",*OPTIONS):
        for group in ("elastic","relaxing","linear"):
            def subset(r):
                if r["set"]=="fixtures": return "linear"
                return "relaxing" if r["material"] in PADS[:3] else "elastic"
            a=[r for r in rows if subset(r)==group and r["name"]==name]
            def v(k): return np.array([r[k] for r in a])
            good=~v("tripped").astype(bool)
            yield rounded(dict(name=name,group=group,n=len(a),
                valid=sum(good),before_ok=sum(good&(v("first_gf")<=.25)),
                hold_ok=sum(good&(v("peak_gf")<=.25)),
                drift_min_um=min(v("drift_um")),drift_max_um=max(v("drift_um")),
                minimum_follow=min(v("fraction")),maximum_follow=max(v("fraction")),
                error95_gf=np.percentile(v("peak_gf"),95.),
                rise_error95_gf=np.percentile(abs(v("rise_gf")-1.),95.),
                worst_gf=max(v("peak_gf")),up95_gf=np.percentile(v("upper_gf"),95.)),8)


def compare():
    for group,load in (("range",4.),("fixtures",10.5)):
        for name in ("base",*OPTIONS):
            q=design(load,name)
            for i in range(24):
                yield read(i,q,group,name)
            print(group,name,flush=True)


def main(record=False):
    OUT.mkdir(parents=True,exist_ok=True)
    rows=list(compare())
    (OUT/"observer.csv").write_text(tab(rows))
    save(EVIDENCE/"observations.csv",tab([r for r in rows if r["name"]=="fixed"]),record)
    save(EVIDENCE/"observer.csv",tab(list(aggregates(rows))),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
