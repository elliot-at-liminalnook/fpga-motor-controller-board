"""Compare gentle contact with a block that can move when touched."""
import argparse
from dataclasses import replace
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,GF,OUT
from .finger import FS
from .lift import Task,create,NEW
from .reference import rounded


UNSEEN=1638011
TOUCH=dict(landing=2.,probe_N=.25*GF,probe_scale=.18*GF,detect_N=.10*GF,
           confirm_s=.0006,gentle_N=.14*GF,budget_Ns=GF*.0036,rendezvous_N=.05*GF,
           origin=1.,wait_seek=1.,wait_s=.005,entry_ff=0.,ease_s=.030)


def prepare(i,t,seed,law=TOUCH,speed=6.,adjust=None):
    s=create(i,t,seed)
    s.rule|=law
    for f in s.devices:
        f.law["seek"]=.001*speed
    if adjust: adjust(s)
    return s


def summary(s):
    k=s.moves[0]["at"]
    a,b,z=s.run(k)
    def first(arr):
        hits=np.flatnonzero(arr)
        return int(hits[0]) if len(hits) else len(arr)
    peak=max(max(a.peak),max(b.peak))/GF
    j=first(z.joined==1.)
    before=max(first(a.actual),first(b.actual))
    left,right=first(z.land_a),first(z.land_b)
    early=left<first(a.actual) or right<first(b.actual)
    tail=max(max(abs(y.actual[-900:]-GF)) for y in (a,b))/GF
    good=all(min(y.least[-900:])>0. and not y.over[-1] and not y.digital[-1]
             for y in (a,b))
    shared=(not s.rule.get("landing") or j<k-900)
    reached=shared and good and tail<=.25
    ok=peak<=1.5 and reached and not early
    return rounded(s.meta|dict(peak_gf=peak,tail_gf=tail,premature=int(early),
        approach_speed=max(max(abs(y.speed)) for y in (a,b))*1000.,
        incoming_mm_s=max(abs(z.lateral[:before+1]))*1000.,
        center_mm=max(abs(z.center))*1000.,
        joined_ms=j*1000./FS if j<k else None,
        first_ms=min(first(a.actual),first(b.actual))*1000./FS,
        second_ms=before*1000./FS if before<k else None,
        measured_ms=min(left,right)*1000./FS if min(left,right)<k else None,
        peak_planned_mm_s=max(max(abs(y.planned)) for y in (a,b))*1000.,
        sharp=int(peak>1.5),ready=int(reached),ok=int(ok)),8)


def policies(develop=False):
    yield "full",{},6.,0.
    if develop:
        yield "threshold",dict(landing=1.),6.,0.
        yield "early",TOUCH|dict(budget_Ns=0.),6.,0.
        yield "past",TOUCH|dict(rendezvous_N=0.,wait_seek=0.),6.,0.
        yield "advance",TOUCH|dict(entry_ff=1.),6.,0.
    yield "together",TOUCH,6.,0.
    yield "soft",TOUCH,4.,.18
    yield "slow",TOUCH,3.,.33
    if not develop:
        yield "plain_slow",{},3.,.33


def combine(name,mass,seed,speed,t,rows):
    def col(k): return np.array([x[k] for x in rows if x[k] is not None])
    def q(k,p=95.):
        d=col(k)
        return np.percentile(d,p) if len(d) else None
    return rounded(dict(policy=name,seed=seed,mass_g=mass*1.e3,seek_mm_s=speed,
            before_ms=440.+1000.*t,n=len(rows),ok=sum(col("ok")),early=sum(col("premature")),
            high=sum(col("sharp")),ready=sum(col("ready")),
            peak_gf=q("peak_gf",100.),peak95_gf=q("peak_gf"),tail95_gf=q("tail_gf"),
            incoming95_mm_s=q("incoming_mm_s"),center95_mm=q("center_mm"),
            start_ms=q("first_ms",50.),both_ms=q("second_ms",50.),
            join_ms=q("joined_ms",50.),late_ms=q("joined_ms"),
            advance_mm_s=q("peak_planned_mm_s",100.)),8)


def main(record):
    table=[]
    all_rows=[]
    for training,seed,n in ((True,NEW,12),(False,UNSEEN,24)):
        for m in (.01,.03,.07,.23,.36):
            base=Task(asymmetry=None,mass=m)
            for k,law,speed,t in policies(training):
                spec=replace(base,delay=t)
                rows=[summary(prepare(i,spec,seed,law,speed))|dict(policy=k) for i in range(n)]
                total=combine(k,m,seed,speed,t,rows)
                all_rows.extend(rows)
                table.append(total)
                print(seed,m,k,total["ok"],total["early"],total["high"],
                    round(total["peak_gf"],3),round(total["tail95_gf"],3),flush=True)
    need(len(all_rows)==sum(r["n"] for r in table),"approach coverage")
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"meeting_all.csv").write_text(tab(all_rows))
    save(EVIDENCE/"meeting.csv",tab(table),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
