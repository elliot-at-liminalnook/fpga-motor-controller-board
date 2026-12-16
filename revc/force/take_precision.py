"""Carry a heavy object and measure a gram-force change against its own replay."""
import argparse
import numpy as np

from ..held import need
from ..baseline import save,tab
from .reference import rounded
from . import EVIDENCE
from .take_weight import equip,DRIFT,shift
from .take_trade import permission
from .take_roll import GLIDE,SHORT
from .incline import readings
from .flight import support,view,compare

FRESH=6479483


def trial(s,g,level,law):
    d=shift(permission(s,level),law)
    m=d.moves[1]
    j,n=m["at"],m["count"]
    w=d.run(j+2*n)
    ref=d.run(omit=m)
    for a,b,c in zip(w,ref,g):
        need(np.array_equal(a[:j],b[:j]) and np.array_equal(a[:len(c)],c),"paired histories")
    commands=[u[:j+2*n].copy() for u in d.commands]
    for u in commands:u[j:j+n,0]=u[j-1,0]
    a,b=readings(d,w)
    rows=[]
    for axis in (0,1,None):
        r=view(w,d.commands,axis)
        r.estimated=a if axis==0 else b if axis==1 else .5*(a+b)
        rows.append(compare(r,view(ref,commands,axis),**m))
    avg=rows[2]
    t=d.plan.marks()[1]+1900
    lifts=[support(r.block,m) for r in (w,ref)]
    sliding=max(max(abs(x[t:]-x[t-1])) for y in (w,ref) for x in (y.block.slip_a,y.block.slip_b))
    travel=max(max(abs(u[x])) for y in (w,ref) for u in y[:2] for x in ("x","finger","carrier"))
    held=(all(x["lift"] for x in lifts) and sliding<.0001 and travel<=.008 and not w.block.denied[-1])
    return dict(held=int(held),step=int(all(x["step"] for x in rows[:2])),
        mean_step=int(avg["step"]),mean_full=int(avg["both"]),both=int(all(x["both"] for x in rows[:2])),
        full_mean=int(held and avg["both"]),full_both=int(held and all(x["both"] for x in rows[:2])),
        slip_um=sliding*1.e6,travel_mm=travel*1000.,minimum_mm=min(x["clearance_mm"] for x in lifts),
        average_gf=avg["adjustment_gf"],observed_gf=avg["observed_increase_gf"],
        estimated_gf=avg["indicated_increase_gf"],true_error_gf=avg["absolute_gf"],
        indicated_error_gf=avg["indicated_error_gf"],
        individual_gf=max(x["absolute_gf"] for x in rows[:2]),
        side_step_gf=max(x["causal_error_gf"] for x in rows[:2]),
        left_gf=rows[0]["adjustment_gf"],right_gf=rows[1]["adjustment_gf"],
        settled_ms=avg["settled_ms"],peak_N=max(max(x.peak) for x in w[:2]))


def groups():
    rng=np.random.default_rng(FRESH)
    records=[[] for j in range(4)]
    for n in range(12):
        i=n*5+4
        k=float(np.exp(rng.uniform(np.log(1000.),np.log(5400.))))
        shape=rng.uniform(.90,1.10)
        for mu,tests in [(.55,[(0,4.,GLIDE)]),(.50,[(1,4.,GLIDE),(2,4.5,GLIDE),(3,5.,SHORT)])]:
            s,ka,g=equip(i,k,DRIFT,FRESH,mu,shape)
            for j,level,law in tests:
                r=rounded(dict(index=i,seed=FRESH,pad_N_m=k,ratio=shape**2,mu=mu,
                     method=law.name,level_N=level,extra_ms=law.extra*1000.,known_N_m=ka)|
                     trial(s,g,level,law),8)
                records[j].append(r)
                print(i,mu,level,*(r[v] for v in ("held","full_mean","step","full_both","average_gf","individual_gf","peak_N")),flush=True)
    return records


def report(rows):
    def v(k):return [r[k] for r in rows]
    same="seed method mu level_N extra_ms".split()
    count="held mean_step mean_full step both full_mean full_both".split()
    valid=[r for r in rows if r["held"]]
    def w(k):return [r[k] for r in valid]
    return rounded({k:rows[0][k] for k in same}|dict(n=len(rows))|
        {k:sum(v(k)) for k in count}|dict(both_changes=sum(w("step")),max_height_loss_mm=20.-min(v("minimum_mm")),
        max_slip_um=max(v("slip_um")),max_peak_N=max(v("peak_N")),max_stroke_mm=max(v("travel_mm")),
        cause_min_gf=min(w("average_gf"),default=None),cause_max_gf=max(w("average_gf"),default=None),
        max_individual_gf=max(w("individual_gf"),default=None),max_avg_gf=max(w("true_error_gf"),default=None),
        max_shift_error_gf=max(w("side_step_gf"),default=None)),8)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    args=p.parse_args()
    data=groups()
    save(EVIDENCE/"take_precision.csv",tab([report(r) for r in data]),args.record)
    save(EVIDENCE/"take_precision_cases.csv",tab([r for d in data for r in d]),args.record)
