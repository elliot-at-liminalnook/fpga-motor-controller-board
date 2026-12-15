"""Distinguish a requested change from drift that would happen anyway."""
import argparse
import numpy as np

from ..baseline import save, tab
from ..held import need
from . import EVIDENCE, GF, OUT
from .campaign import BASE, world, SEED
from .finger import FS, run, schedule
from .reference import rounded
from .touch import start
from .unseen import LEVELS, PADS, spectrum


def windows(y,wait,length,span=.045):
    t=np.rint(FS*np.array([wait,wait+length,wait+length*2])).astype(int)
    n=round(span*FS)
    need(min(wait,length)>=span and t[-1]==len(y.actual),"measurement window")
    return np.array([np.mean(y.actual[b-n:b]) for b in t])/GF


def compare(stim,sham,wait,length,step):
    r=round(wait*FS)
    need(np.array_equal(stim.actual[:r],sham.actual[:r]),"unmatched prehistory")
    pulse=windows(stim,wait,length)
    blank=windows(sham,wait,length)
    action=pulse-blank
    return rounded(dict(start_error_gf=pulse[0]-stim.request[0]/GF,
            apparent_up_gf=pulse[1]-pulse[0],apparent_down_gf=pulse[1]-pulse[2],
            blank_up_gf=blank[1]-blank[0],blank_down_gf=blank[1]-blank[2],
            causal_up_gf=action[1],causal_down_gf=action[1]-action[2],
            remnant_gf=action[2],
            step_error_gf=max(abs(pulse[[0,2]]-pulse[1]+step)),
            causal_error_gf=max(abs(action[[0,2]]-action[1]+step)),
            max_abs_gf=max(abs(pulse-stim.request[0]/GF-[0.,step,0.])),
            no_touch_final=np.mean(stim.actual[-round(.045*FS):]<=0.),
            stopped=int(max(stim.digital[-1],sham.digital[-1],stim.over[-1],sham.over[-1])),
            travel_mm=max(np.max(abs(a)) for y in (stim,sham) for a in (y.x,y.finger))*1e3),8)


def matched(i,task,wait=.31,length=.20,style="mechanics",law=BASE,
            seed=SEED,table=None,settings=None,**extra):
    target,step=LEVELS[task]
    w=world(i,style,seed) if settings is None else settings
    if table is None:
        table=spectrum(i,True,seed)
    yes=run(start(target,step,wait,length),w|extra,law,table)
    no=run(schedule(wait+2*length,target=target),w|extra,law,table)
    return dict(i=i,material=PADS[i%len(PADS)],task=task,style=style,
                wait_s=wait,length_s=length,change_gf=step,
                **compare(yes,no,wait,length,step))


def evaluate():
    rows=[]
    for i in range(32):
        table=spectrum(i,True,SEED)
        for task in ("one","gentle","pinch"):
            for wait,duration in ((.31,.20),(1.2,.2),(1.2,.5)):
                rows.append(matched(i,task,wait,duration,table=table))
        if i%8==7:
            print("paired trials",len(rows),flush=True)
    return rows


def aggregate(rows):
    records=[]
    for t,w,l in dict.fromkeys((r["task"],r["wait_s"],r["length_s"]) for r in rows):
        matched=[r for r in rows if r["task"]==t and r["wait_s"]==w and r["length_s"]==l]
        def col(k):
            return np.array([r[k] for r in matched])
        keep=(col("stopped")==0)&(col("travel_mm")<8.)
        ok=col("change_gf")*.25
        plain=(col("step_error_gf")<=ok)&keep
        causal=(col("causal_error_gf")<=ok)&keep
        records.append(rounded(dict(task=t,wait_s=w,duration_s=l,n=len(matched),
                 valid=int(sum(keep)),apparent=int(sum(plain)),causal=int(sum(causal)),
                 false_success=int(sum(plain&~causal)),false_failure=int(sum(causal&~plain)),
                 max_blank_gf=max(abs(col("blank_up_gf"))),max_remnant_gf=max(abs(col("remnant_gf"))),
                 worst_apparent_gf=max(col("step_error_gf")),worst_causal_gf=max(col("causal_error_gf")),
                 worst_force_gf=max(col("max_abs_gf")),max_travel_mm=max(col("travel_mm"))),7))
    return records


def main(record=False):
    rows=evaluate()
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"persistence-all.csv").write_text(tab(rows))
    result=aggregate(rows)
    save(EVIDENCE/"persistence.csv",tab(result),record)
    print(tab(result))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(ap.parse_args().record)
