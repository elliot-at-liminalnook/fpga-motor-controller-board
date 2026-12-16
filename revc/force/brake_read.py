"""Audit matched impact cases, force impulse and the final release interval."""
import argparse
import csv
from dataclasses import replace
import json
from functools import lru_cache

import numpy as np

from ..baseline import save,tab
from ..held import need,data_hash
from . import OUT,EVIDENCE
from .reference import rounded
from .brake_stress import cases
from .brake_clear import panel

DT=.00005


@lru_cache(None)
def report(title):
    with (EVIDENCE/(title+".csv")).open() as file:
        rows=list(csv.DictReader(file))
    source=cases if title=="brake_stress" else panel
    return list(zip(rows,json.loads((EVIDENCE/(title+".json")).read_text())["runs"],
                    source(),strict=True))


def read(title,index):
    r,item,(name,t)=report(title)[index]
    need(data_hash(t.line().encode())==item["plan"] and r["group"]==name and
         item["case"]==index and index==int(r["case"]),"matched arm settings")
    with np.load(OUT/title/f"{index}.npz",allow_pickle=False) as file:
        wave=dict(file)
    need({k:data_hash(v.tobytes()) for k,v in wave.items()}==item["signals"],"arm trace changed")
    return t,r,wave


def collect():
    for i in range(64):
        group="development" if i<32 else "fresh"
        if i<32:
            checks=[("brake_stress",19+i*3),("brake_stress",20+i*3),
                    ("brake_stress",21+i*3),("brake_clear",i)]
        else:
            checks=[("brake_clear",2*i-32),("brake_clear",2*i-31)]
        original=None
        for title,n in checks:
            t,r,w=read(title,n)
            at=int(r["retreat"])
            need(at>=0 and int(r["rejected"])==0,"late or unauthorized action")
            if original is None:original=t,r,w
            prior,ref,y=original
            need(t.guide==prior.guide and t.spec.height_mm==prior.spec.height_mm,
                "fixture mismatch")
            need(replace(t.spec,retreat_mm=prior.spec.retreat_mm)==prior.spec,
                "different drive or surface")
            for k in y:
                need(np.array_equal(w[k][:at],y[k][:at]),"unmatched approach "+k)
            need(at==int(ref["retreat"]),"capture frame")
            wall=t.spec.height_mm*.001
            over=np.flatnonzero(w["peak"]>0.)
            need(len(over)>0,"no contact")
            last=int(over[-1])
            impulse=sum(w["direct"])
            need(abs(float(r["contact_Ns"])-impulse)<1.e-8,"force impulse")
            interval=slice(-200,None)
            sep=1000.*(wall-w["face"][interval])
            clear=min(sep)>0. and max(w["peak"][interval])==0.
            active=int(r["trip"])<0
            bottom=int(r["stop"])>=0
            passed=active and clear and not bottom
            yield rounded(dict(group=group,pair=i,source=title,index=n,
                  case=r["group"],height_mm=t.spec.height_mm,delay_ms=.5*t.spec.delay,
                  wall_N_mm=t.spec.barrier*.001,drag=t.guide.wall_drag,ramp_mm=t.guide.length*1000.,
                  load_g=t.spec.load*1000.,moving_g=t.guide.mass*1000.,
                  tolerance_deg=t.spec.clearance,rate=t.brake.rate_h,
                  retreat_mm=t.spec.retreat_mm,latch=at,first=over[0],
                  peak_N=max(w["peak"]),initial_N=max(w["peak"][:at],default=0.),
                  hit_ms=(at-over[0])*.05,impulse_Ns=impulse,bottom=int(bottom),
                  travel_mm=max(w["high"])*1000.,trip=int(r["trip"]),
                  within_first_ms=max(w["peak"][over[0]:over[0]+20]),
                  after_ms=(last-over[0]+1)*.05,tail_ms=(len(w["face"])-last-1)*.05,
                  last10_N=max(w["peak"][interval]),last10_gap_mm=min(sep),
                  last10_clear=int(clear),accepted=int(passed)))


def main(record):
    rows=list(collect())
    save(EVIDENCE/"brake_read.csv",tab(rows),record)
    for k in dict.fromkeys((r["group"],r["rate"],r["retreat_mm"]) for r in rows):
        b=[v for v in rows if (v["group"],v["rate"],v["retreat_mm"])==k]
        print(k,len(b),*[sum(x[n] for x in b) for n in ("last10_clear","accepted","bottom")])
        for n in ("last10_gap_mm","tail_ms","peak_N","within_first_ms","impulse_Ns"):
            print(n,*np.round(np.quantile([x[n] for x in b],[0.,.5,1.]),6))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
