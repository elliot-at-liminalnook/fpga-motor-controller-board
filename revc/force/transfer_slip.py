"""Test frozen detectors on a different gripper, hardware and surfaces.

No video is available here. Use the normalized robot travel as a proxy
for a latest useful warning. The estimate uses rotations on SO(3).
"""
import argparse
import csv

import numpy as np
from scipy.spatial.transform import Rotation

from ..held import need
from ..baseline import save,tab
from . import EVIDENCE
from .gripping_data import check
from .slip import detectors,scores,persist
from .reference import rounded

ARMS=500    # first block end index is 504, well before movement
START=.025  # motion beyond 50 um or 0.05 degree
LEAD=.020


def movement(t,r,kind):
    """Compute the motion independently. Only the scorer gets this."""
    base=(t>=.08)&(t<.38)
    need(base.sum()>30 and np.all(np.diff(t)>0.),"timing")
    ref=np.median(r[base],axis=0)
    k=0 if r.shape[1]==1 else 2
    mm=np.abs(1000.*(r[:,k]-ref[k]))
    angle=np.zeros(len(r))
    if r.shape[1]==6:
        relative=Rotation.from_rotvec(r[:,3:])*Rotation.from_rotvec(ref[3:]).inv()
        angle=relative.magnitude()*180./np.pi
    if kind=="trans":
        a=b=mm/2.
    elif kind=="rot":
        a=b=angle/2.
    else:
        need(kind=="trans+rot","motion type")
        a=mm/2.
        b=angle/2.
    return np.maximum(a,b),.5*(a+b)


def crossing(y,cut):
    idx=np.flatnonzero(y>=cut)
    return idx[0] if idx.size else len(y)


def window(t,r,kind):
    distance,mean=movement(t,r,kind)
    a=crossing(distance,START)
    b=crossing(distance,1.)
    c=crossing(mean,1.)
    return a,b,c,distance


def thresholds():
    with (EVIDENCE/"slip.csv").open() as f:
        return {r["signal"]:float(r["level"]) for r in csv.DictReader(f)}


def alarms(t,x,levels):
    times=np.arange(ARMS+4,len(t),5)
    for key in ("outer","rapid_outer"):
        lag,method,duration,offset=detectors()[key]
        m=scores(x.transpose(1,2,0)[None],times,lag)[method]
        signal=persist(m,duration)[0]
        n=(2*lag+duration)*5-1
        # The host sometimes delivers a cluster after a long gap.
        # Inhibit decisions dependent on a gap larger than 15 ms.
        jumps=np.cumsum(np.diff(t,prepend=t[0])>.015)
        ok=jumps[times]==jumps[times-n]
        for name,valid in (("all",True),("gated",ok)):
            events=np.flatnonzero((signal>=levels[key])&valid)
            j=times[events[0]] if events.size else len(t)
            yield key,name,j


def grade(row,t,window,idx):
    first,last,middle,r=window
    slip=row["event"]=="slip"
    event=idx<len(t)
    pre=idx<first
    known=last<len(t)
    lead=(t[last]-t[idx]) if event and known else None
    acceptable=(slip and event and not pre and known and lead>=LEAD)
    # Require 20 ms before the first threshold. A second score uses
    # the paper's mean and no extra lead, while still rejecting pre-motion.
    paper=(slip and event and idx>=first and idx<middle and middle<len(t))
    return rounded(dict(alarm_s=t[idx] if event else None,
       fraction=r[idx] if event else None,first_s=t[first] if first<len(t) else None,
       limit_s=t[last] if known else None,mean_limit_s=t[middle] if middle<len(t) else None,
       lead_ms=lead*1e3 if lead is not None else None,
       delay_ms=(t[idx]-t[first])*1e3 if event and first<len(t) else None,
       active_gap_ms=1.e3*max(np.diff(t)[max(first-10,0):min(last+10,len(t))],default=0.),
       evaluated=int(slip and known),in_window=int(acceptable),mean_limit=int(paper),
       early=int(slip and event and pre),late=int(slip and event and not pre and not acceptable),
       miss=int(slip and not event),negative=int(not slip),
       stop_fp=int(not slip and event),stop_pre=int(not slip and event and pre)),7)


def summarize(rows):
    def count(key):
        return sum(r[key] for r in rows)
    def centre(key):
        v=[r[key] for r in rows if r["in_window"]]
        return np.median(v) if v else None
    return rounded(dict(n=len(rows),**{k:count(k) for k in (
        "evaluated","in_window","early","late","miss","mean_limit","negative","stop_fp","stop_pre")},
        big_gap=sum(r["active_gap_ms"]>15 for r in rows),
        median_lead_ms=centre("lead_ms"),median_delay_ms=centre("delay_ms"),
        median_fraction=centre("fraction")),7)


def groups(records):
    for f in ("all","direction","object","v"):
        for k in (["all"] if f=="all" else sorted(set(r[f] for r in records))):
            yield dict(group=f,value=k,**summarize([r for r in records if f=="all" or r[f]==k]))


def main(record=False):
    levels=thresholds()
    details=[]
    for row,t,x,r in check():
        bounds=window(t,r,row["direction"])
        for key,name,j in alarms(t,x,levels):
            details.append(dict(signal=key,gaps=name,**row,**grade(row,t,bounds,j)))
    rows=[]
    for key,gaps in sorted({(a["signal"],a["gaps"]) for a in details}):
        subset=[r for r in details if r["signal"]==key and r["gaps"]==gaps]
        need(len(subset)==216,"population")
        out=[dict(signal=key,gaps=gaps,**r) for r in groups(subset)]
        rows.extend(out)
        print(tab(out[:4]))
    save(EVIDENCE/"transfer_slip.csv",tab(rows),record)
    save(EVIDENCE/"grip_alarms.csv",tab(details),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
