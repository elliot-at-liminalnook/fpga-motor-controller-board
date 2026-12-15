"""Test small adjustments before, during and after the large squeeze.

Use three separate no-adjustment replays. Each shares history through
the first changed sample of its adjustment, including earlier changes.
The finger controller receives no measurement from these replays.
"""
import argparse
from dataclasses import replace

import numpy as np

from ..baseline import save,tab
from ..held import need,Mismatch
from . import GF,EVIDENCE,OUT
from .encounter import specimen,seconds
from .finger import run,FS
from .profiles import setup,STAGES
from .reference import rounded
from .strength import world as fixture
from .transition import window
from .unseen import spectrum,PADS

TRIAL=891843
STEPS=(.25,1.,.25)
LABELS=("before","loaded","after")


def sequence(q,gap,steps=STEPS,hold=.20):
    need(len(steps)==3 and all(0.<x<=2. for x in steps) and hold>=.055,"steps")
    plan=q["plan"]
    extra=seconds(hold)
    longer=replace(plan,before=plan.before+2.*hold,during=plan.during+2.*hold,
                         after=plan.after+2.*hold)
    a,b,c,d,e,n=longer.marks()
    u=longer.inputs(gap)
    moves=[]
    for stop,k,delta in zip((a,c,e),LABELS,steps,strict=True):
        start=stop-2*extra
        u[start:start+extra,0]+=GF*delta
        moves.append(dict(place=k,at=start,count=extra,step_gf=delta))
    return u,moves,longer


def group(y,a,count,key,span):
    return np.array([np.mean(y[key][b-span:b]) for b in (a,a+count,a+2*count)])/GF


def speed(delta,scale):
    # Time within this 200 ms adjustment to reach 90%, then to stay
    # within a band 25% of step height. Keep missing arrivals explicit.
    reach=np.flatnonzero(delta>=.9*scale)
    settled=window(delta-scale,.25*scale)
    return (1.e3*reach[0]/FS if len(reach) else None,settled)


def compare(y,sham,place,at,count,step_gf):
    stop=at+2*count
    span=seconds(.045)
    need(len(sham)==stop and at>=span and count>=span and len(y)>=stop,"matched time")
    need(np.array_equal(y.actual[:at],sham.actual[:at]),"unmatched earlier force")
    need(np.array_equal(y.amps[:at],sham.amps[:at]),"unmatched earlier drive")
    target=group(y,at,count,"request",span)
    ideal=group(sham,at,count,"request",span)
    f=group(y,at,count,"actual",span)
    same=group(sham,at,count,"actual",span)
    sensor=group(y,at,count,"estimated",span)
    need(np.allclose(target-ideal,[0.,step_gf,0.],rtol=0.,atol=1.e-10)
         and np.ptp(ideal)<1.e-10,"matched step history")
    difference=f-same
    response=(y.actual[at:stop]-sham.actual[at:stop])/GF
    rise,lock=speed(response[:count],step_gf)
    fall,unlock=speed(step_gf-response[count:],step_gf)
    def change(x): return x[1]-x[[0,2]]
    def err(x): return max(abs(change(x)-step_gf))
    def whole(key):
        return max(max(abs(y[key][b-span:b]-y.request[b-span:b])) for b in (
                at,at+count,stop))/GF
    limit=step_gf*.25
    ok=err(f)<=limit
    causal=err(difference)<=limit and abs(difference[2])<=limit
    sensed=err(sensor)<=limit
    error=whole("actual")
    estimate=whole("estimated")
    measured=np.ptp(y.actual[at+count-span:at+count])/GF
    held=error<=.25
    good=(not np.any(y.over[:stop]) and not np.any(y.digital[:stop])
          and not np.any(sham.over) and not np.any(sham.digital)
          and min(y.least[at-span:stop])>0. and min(sham.least[at-span:stop])>0.)
    steadier=(lock<count/FS*1.e3 and unlock<count/FS*1.e3)
    return rounded(dict(place=place,base_gf=target[0],step_gf=step_gf,duration_ms=count/FS*1.e3,
        observed_increase_gf=change(f)[0],observed_decrease_gf=change(f)[1],
        indicated_increase_gf=change(sensor)[0],indicated_decrease_gf=change(sensor)[1],
        adjustment_gf=difference[1],remaining_gf=difference[2],caused_decrease_gf=change(difference)[1],
        sign=int(min(change(f))>0. and min(change(difference))>0.),
        apparent=int(ok),causal=int(causal),indicated=int(sensed),hold=int(held),
        signal_only=int(sensed and not ok),wrong_credit=int(ok and not causal),
        steady=int(steadier),valid=int(good),step=int(ok and causal and good),
        both=int(ok and causal and good and held),
        indicated_error_gf=estimate,absolute_gf=error,
        absolute_mean_gf=max(abs(f-target)),ripple_gf=measured,
        causal_error_gf=err(difference),apparent_error_gf=err(f),
        peak_increase_gf=max(response[:count]),min_on_return_gf=min(response[count:]),
        first90_ms=rise,back90_ms=fall,settled_ms=lock,back_ms=unlock,
        moved_um=1.e6*np.ptp(y.finger[at-span:stop]),stuck=np.mean(y.stuck[at:stop])),8)


def complete(y,plan,moves):
    a,b,c,d,e,n=plan.marks()
    width=seconds(.05)
    contact=np.all(y.least[moves[0]["at"]-width:e]>0.)
    reach=max(np.max(abs(y[k])) for k in ("x","finger","carrier"))*1000.
    first=max(y.peak[:moves[0]["at"]])/GF
    strong=max(y.peak)
    low=max(y.peak[:a])/GF
    stop=not (np.any(y.digital) or np.any(y.over))
    clear=not np.any(y.peak[n-width:])
    ok=contact and clear and stop and first<=1.5 and low<=1.+moves[0]["step_gf"]+.5 and strong<=1.1*plan.high
    return rounded(dict(contact=int(contact),instrument=int(stop),clear=int(clear),
        first_gf=first,low_max_gf=low,peak_N=strong,heat_J=y.heat[-1],travel_mm=reach,
        cycle_ok=int(ok),space=int(reach<=8.)),8)


def replay(i,q,seed=TRIAL,object_set="fixtures",steps=STEPS,hold=.20,inputs=None,refine=1):
    if object_set=="fixtures":
        gap,w=fixture(i,q,seed)
        material=str(round(1./w["pad"]))+"N/m"
    else:
        need(object_set=="range","unknown objects")
        gap,w=specimen(i,q["stage"],seed,q["style"])
        w["tip_mass"]*=q["place"]
        w.update(q["extra"])
        material=PADS[i%8]
    u,moves,plan=sequence(q,gap,steps,hold)
    if inputs: inputs(w,u,moves,plan)
    lookup=spectrum(i,True,seed)
    while True:
        try:
            w["refine"]=refine
            y=run(u,w,q["law"],lookup)
            stats=complete(y,plan,moves)
            compares=[]
            for m in moves:
                start,count=m["at"],m["count"]
                sham=u[:start+count*2].copy()
                sham[start:start+count,0]=u[start-1,0]
                ref=run(sham,w,q["law"],lookup)
                compares.append(compare(y,ref,**m))
                del ref
            group=dict(seed=seed,i=i,material=material,object_set=object_set,
                       refine=refine,load_N=plan.high,**stats)
            return y,[group|a for a in compares]
        except Mismatch as err:
            if "shorter integration" not in str(err) or refine>=8: raise
            refine*=2


def totals(rows):
    # Count the two light adjustments and the loaded one separately
    # and require the same physical finger to pass all three.
    all_ids={(r["seed"],r["i"]) for r in rows}
    need(len(rows)==3*len(all_ids),"expected three moves")
    def key(a): return (a["seed"],a["i"])
    for name in LABELS:
        sub=[r for r in rows if r["place"]==name]
        need({key(r) for r in sub}==all_ids,"missing adjustment")
        def v(k): return np.array([r[k] for r in sub if r[k] is not None])
        def p(k,q=95.):
            a=v(k)
            return np.percentile(a,q) if len(a) else None
        def count(k): return sum(v(k))
        all_moves=all_ids-{key(r) for r in rows if not r["step"]}
        force=all_ids-{key(r) for r in rows if not (r["both"] and r["cycle_ok"])}
        passing=force-{key(r) for r in rows if not r["space"]}
        first=sub[0]
        yield rounded(dict(name=first["name"],place=name,seed=first["seed"],load_N=first["load_N"],
            duration_ms=first["duration_ms"],step_gf=first["step_gf"],n=len(all_ids),
            **{k:count(k) for k in ("cycle_ok","valid","space","sign","indicated","signal_only",
            "wrong_credit","apparent","causal","step","hold","both","steady")},
            adjustments=len(all_moves),all_force=len(force),complete=len(passing),
            apparent95_gf=p("apparent_error_gf"),causal95_gf=p("causal_error_gf"),
            causal05_gf=p("adjustment_gf",5.),causal_median_gf=p("adjustment_gf",50.),
            causal_high_gf=p("adjustment_gf",95.),absolute95_gf=p("absolute_gf"),
            mean95_gf=p("absolute_mean_gf"),ripple95_gf=p("ripple_gf"),max_gf=max(v("absolute_gf")),
            first90_ms=p("first90_ms",50.),missing_up=len(sub)-len(v("first90_ms")),
            back90_ms=p("back90_ms",50.),missing_down=len(sub)-len(v("back90_ms")),
            median_settle_ms=p("settled_ms",50.),settle95_ms=p("settled_ms"),
            median_back_ms=p("back_ms",50.),back95_ms=p("back_ms"),
            max_entry_gf=max(v("first_gf")),max_N=max(v("peak_N")),
            max_travel_mm=max(v("travel_mm"))),8)


def study(tests,seed,n):
    for label,options in tests:
        rows=[]
        for i in range(n):
            y,r=replay(i,seed=seed,**options)
            rows.extend(dict(name=label,**x) for x in r)
            del y
        summary=list(totals(rows))
        print(label,*(x["both"] for x in summary),summary[0]["all_force"],
              summary[0]["complete"],flush=True)
        yield rows,summary


def evaluate(name,tests,seed,n,record):
    OUT.mkdir(parents=True,exist_ok=True)
    need(name.isidentifier() and name.startswith("trim_"),"distinct trim study name")
    data=list(study(tests,seed,n))
    (OUT/(name+"_all.csv")).write_text(tab([r for rows,_ in data for r in rows]))
    save(EVIDENCE/(name+".csv"),tab([r for _,rows in data for r in rows]),record)


def comparisons():
    for force,group in ((4.,"range"),(10.5,"fixtures")):
        for law in ("base","pressure","calm"):
            # Use one nominal sensor for all three force levels.
            s=setup(force,STAGES["plain"],law)
            yield law+str(int(force)),dict(q=s,object_set=group)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    evaluate("trim_levels",comparisons(),TRIAL,24,p.parse_args().record)
