"""A small change, a full squeeze, another small change, return and release."""
from dataclasses import replace
import argparse
import numpy as np
from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,GF
from .finger import FS,INPUT,run
from .linkage import BALANCED,TEST,LEARN,FEATHER,FIRM,STRONG,command,TB
from .tandem import model
from .traverse import article
from .elastic_trials import EXTRA,LIGHT,Tone,readback
from .offset import inspect
from .carry_test import pairs
from .reference import rounded


def replay(i,t=FIRM,method="both",seed=TEST,refine=1,kind=LEARN,adapt=None):
    need(method in ("main","mounted","light","heavy","both"),"drive plan")
    _,pad,h=model(i,t,seed)
    m,leg,parts=article(i,t.grip,seed=seed)
    x,w,c,z=parts
    moves,plan=leg
    u=Tone(load=t.grip)
    replace(LIGHT,refine=refine,loss=.14).apply(i,seed,u)(x,w,c,z,moves[1]["at"])
    rig=x,w,c,z,m
    EXTRA.apply(rig,u)
    pad.apply(rig,u)
    h.apply(rig,u)
    idx=list(INPUT).index("fine")
    if method=="mounted":
        BALANCED.configure(w,c)
        replace(kind,rate=0.).apply(rig,t)
    elif method!="main":
        law=command(t)
        law.apply(w,c,x,len(x))
        kind.apply(rig,t)
        # Use one configured profile at high pressure. A fixed smaller
        # gain handles the entrance and exit at one gram-force.
        c.update(fine_touch=command(FEATHER).V_gf/GF)
        for j,mv in enumerate(moves):
            if method!="both" and ((j==1) != (method=="heavy")):continue
            start,n=mv["at"],mv["count"]
            x[start:start+2*n,idx]=1.
    if adapt:adapt(rig,leg)
    return run(*parts),leg,parts


def record_case(i,t,method,seed=TEST,**kw):
    y,leg,parts=replay(i,t,method,seed,**kw)
    points=list(pairs(y,{},leg,parts))
    q=readback(i,t.grip,BALANCED,seed,False,y,leg,parts,points)
    settled=[max(v["settled_ms"],v["back_ms"]) for v in points]
    q["cover"]=method
    d=inspect(y,parts)
    a,b,c,f,e,stop=leg[1].marks()
    j,k,n=leg[0]
    ranges=[]
    for step in (j,k,n):
        ix,count=step["at"],step["count"]
        lo=ix+2*count
        delta=(y.peak[ix:lo]-y.request[ix-1])/GF
        ranges.append(max(delta))
    stroke=100.*max(y.aux_stroke)/TB.span
    peak=max(y.aux_peak)
    inhibited=bool(max(y.fine_block))
    bound=not inhibited and d["small"] and stroke<=100. and peak<=.2
    return q|rounded(dict(refine=parts[1]["refine"],method=method,
        initial_lock_ms=settled[0],loaded_lock_ms=settled[1],final_lock_ms=settled[2],
        complete_lock=int(all(p["steady"] for p in points)),
        rise_peak_gf=points[1]["peak_increase_gf"],return_peak_gf=points[1]["min_on_return_gf"],
        tilt_deg=d["tilt_deg"],arm_mm=d["lever_mm"],small=d["small"],fit=int(bound),
        passed=int(bound and q["space_task"]),independent=int(bound and q["task"]),
        active_ms=sum(y.fine_ok)*1000./FS,block=int(inhibited),max_stroke_pct=stroke,
        max_winding_A=peak,winding_J=y.aux_heat[-1],critical_N=max(y.aux_rod),
        first_delta_gf=ranges[0],loaded_delta_gf=ranges[1],after_delta_gf=ranges[2],
        final_mg=max(y.peak[stop-FS//25:])*1000./GF,actual_low_gf=max(y.peak[f:e])/GF),8)


def aggregate(b):
    def x(k):return [i[k] for i in b if i[k] is not None]
    def q(k,p=100):return np.percentile(x(k),p) if x(k) else None
    return rounded({k:b[0][k] for k in ("seed","load_N","method","refine")}|
       dict(n=len(b),**{k:sum(x(k)) for k in ("passed","space","fit","block","complete_lock","step","contact",
          "clear","cycle_ok","task","independent","rail","small")},
          maximum_mm=q("travel_mm"),initial_gf=q("first_gf"),peak_N=q("peak_N"),
          final_mg=q("final_mg"),after_gf=q("actual_low_gf"),
          pulse1_gf=q("first_delta_gf"),pulse2_gf=q("loaded_delta_gf"),pulse3_gf=q("after_delta_gf"),
          first90_ms=q("initial_90_ms",50),loaded90_ms=q("high_90_ms",50),after90_ms=q("final_90_ms",50),
          initial_lock_ms=q("initial_lock_ms",50),loaded_lock_ms=q("loaded_lock_ms",50),
          final_lock_ms=q("final_lock_ms",50),loaded_lock95_ms=q("loaded_lock_ms",95),
          rise_peak_gf=q("rise_peak_gf"),return_peak_gf=q("return_peak_gf",0),
          loaded95_ms=q("high_90_ms",95),max_winding_A=q("max_winding_A"),
          max_stroke_pct=q("max_stroke_pct"),peak_J=q("heat_J"),worst_gf=q("max_gf"),
          paired_gf=q("response_gf"),tilt_deg=q("tilt_deg"),energy_nJ=q("balance_nJ")),8)


def main(record):
    data=[]
    out=[]
    for t in (FIRM,STRONG):
        for m in ("main","both"):
            group=[]
            for i in range(24):
                s=record_case(i,t,m)
                print(i,m,t.grip,s["passed"],s["initial_90_ms"],s["high_90_ms"],s["clear"],flush=True)
                group.append(s)
            a=aggregate(group)
            need(a["energy_nJ"]<2.,"lap work")
            out.append(a)
            data+=group
            print(a,flush=True)
    save(EVIDENCE/"pressure_lap.csv",tab(out),record)
    save(EVIDENCE/"pressure_lap_cases.csv",tab(data),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
