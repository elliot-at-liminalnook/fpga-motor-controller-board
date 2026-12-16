"""Require the same one- and quarter-gram steps after changing fingertip compliance."""
from dataclasses import replace
import argparse
import numpy as np

from ..held import need
from ..baseline import save,tab
from . import EVIDENCE,OUT,GF
from .cushion import STANDARD,WIDER,CUSHION,HEAVY,MID,BRISK,STEEL,SEED
from .agitation import EXTRA
from .harmony import LIGHT,LEARN,Tone,one,summary,NEW
from .finger import run,INPUT,balance
from .traverse import article
from .carry_test import pairs
from .delicate import complete
from .reference import rounded


def slow(i=0,f=4.,style=STANDARD,seed=SEED,fit=EXTRA,instrument=LIGHT,change=None,side=False):
    meta,leg,parts=article(i,f,seed=seed)
    x,w,c,z=parts
    if not side:
        x[:,list(INPUT).index("tangent")]=0.
        x[:,list(INPUT).index("side_read")]=0.
    k=leg[0][1]["at"]
    t=Tone(load=f)
    instrument.apply(i,seed,t)(x,w,c,z,k)
    rig=(*parts,meta)
    fit.apply(rig,t)
    style.apply(rig,t)
    if change:change(rig,t)
    return run(*parts),leg,parts


def score(i,f,style,seed=SEED,side=False,**kw):
    y,leg,parts=slow(i,f,style,seed,side=side,**kw)
    return readback(i,f,style,seed,side,y,leg,parts)


def readback(i,f,style,seed,side,y,leg,parts,points=None):
    if points is None:points=list(pairs(y,{},leg,parts))
    r=complete(y,leg[1],leg[0])
    a,b,c=points
    step=all(x["step"] for x in points)
    good=all(x["both"] for x in points)
    v=(y.under if parts[1].get('under_mass') else y.foot)-y.finger
    L=parts[1]["face_span"]
    strain=100.*(np.hypot(max(abs(v)),L)/L-1.) if L else None
    return dict(i=i,seed=seed,load_N=f,cover=style.name,side=int(side))|r|rounded(dict(
       step=int(step),steady=int(good),
       task=int(good and r["cycle_ok"]),space_task=int(good and r["cycle_ok"] and r["space"]),
       initial_gf=a["absolute_gf"],high_gf=b["absolute_gf"],final_gf=c["absolute_gf"],
       max_gf=max(q["absolute_gf"] for q in points),
       response_gf=max(q["causal_error_gf"] for q in points),
       high_90_ms=b["first90_ms"],initial_90_ms=a["first90_ms"],final_90_ms=c["first90_ms"],
       deflect_mm=max(abs(v))*1.e3,strain_pct=strain,
       max_A=max(y.max_amp),high_mg=max(y.acc_peak)*1000./9.80665,
       rail=int(max(y.acc_rail)),balance_nJ=max(abs(balance(y)))*1.e9),8)


def totals(d):
    def x(k):return np.array([r[k] for r in d if r[k] is not None])
    def q(k,p=100):return np.percentile(x(k),p) if len(x(k)) else None
    keys=("seed","cover","load_N","side")
    counts=("cycle_ok","contact","clear","instrument","step","steady","task","space","space_task","rail")
    return rounded({k:d[0][k] for k in keys}|dict(n=len(d))|{k:sum(x(k)) for k in counts}|
        dict(peak_N=q("peak_N"),first_gf=q("first_gf"),movement95_ms=q("high_90_ms",95),
             biggest_gf=q("max_gf"),error_gf=q("response_gf"),stroke_mm=q("travel_mm"),
             mm95=q("travel_mm",95),strain_pct=q("strain_pct"),heat_J=q("heat_J"),
             balance_nJ=q("balance_nJ")),8)


def holds(record,big):
    seed=9216741
    f=10.5 if big else 4.
    out=[]
    data=[]
    for cover in (STANDARD,CUSHION,MID,STEEL):
        group=[score(i,f,cover,seed=seed) for i in range(15)]
        s=totals(group)
        out.append(s)
        data+=group
        print(cover.name,f,*(s[k] for k in ("cycle_ok","step","steady","task","space_task",
                    "rail","first_gf","biggest_gf","stroke_mm","strain_pct")),flush=True)
    key="elastic_big" if big else "elastic_hold"
    (OUT/(key+"_all.csv")).write_text(tab(data))
    save(EVIDENCE/(key+".csv"),tab(out),record)


def periodic(record):
    seed=9216741
    out=[]
    data=[]
    for cover in (STANDARD,CUSHION,MID,STEEL):
        def install(rig,t):
            EXTRA.apply(rig,t)
            cover.apply(rig,t)
        for hz in (50,80):
            group=[one(i,Tone(hz),LIGHT,LEARN,seed,install) for i in range(15)]
            s=summary(group)|dict(cover=cover.name)
            data.extend([r|dict(cover=cover.name) for r in group])
            print(cover.name,hz,*(s[k] for k in ("task","both","rms50_gf","rms95_gf","worst_gf","peak_all_gf")),flush=True)
            out.append(s)
    (OUT/"elastic_tone_all.csv").write_text(tab(data))
    save(EVIDENCE/"elastic_tone.csv",tab(out),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    group=p.add_mutually_exclusive_group()
    group.add_argument("--tones",action="store_true")
    group.add_argument("--strong",action="store_true")
    args=p.parse_args()
    if args.tones:periodic(args.record)
    else:holds(args.record,args.strong)
