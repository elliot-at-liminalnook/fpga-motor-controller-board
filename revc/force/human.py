"""Lift and release scales from the published WAY-EEG-GAL summaries.

Pool tasks for actuator sizing. Preserve conditional results by mass,
surface code and recent history. The published surface legend conflicts
with the methods. Do not silently translate the numeric codes.
"""
import argparse
import numpy as np

from . import EVIDENCE, GF
from ..baseline import save,tab
from ..held import need
from .way_source import lifts
from .reference import rounded


def validate(x):
    need(len(x)==3528 and np.array_equal(np.unique(x.Part),np.arange(1,13)),"WAY integrity")
    for k in ("CurW","CurS","GF_Hold","LF_Hold","dGF_Max","GF_Max","tLiftOff","tBothDigitTouch"):
        need(np.all(np.isfinite(x[k])) and np.all(x[k]>0.),f"bad {k}")
    start=x.Lift==1
    need(sum(start)==108 and np.array_equal(start,np.isnan(x.PrevW))
         and np.array_equal(start,np.isnan(x.PrevS)),"unknown predecessor")
    for a,b in ((x.CurW,x.PrevW),(x.CurS,x.PrevS)):
        need(np.array_equal(b[~start],np.roll(a,1)[~start]),"mispaired lifts")
    need(np.all(x.CurS[x.BlockType==1]==3.) and np.all(x.CurW[x.BlockType==2]==2.),
         "unexpected fixed conditions")
    need(np.all(x.tLiftOff>x.tBothDigitTouch) and np.all(x.GF_Max>=x.GF_Hold),
         "contact or peak inconsistency")


def groups(x):
    yield "all",x
    # Reliability sensitivity only. Keep the full table above. A 15%
    # load tolerance is deliberately loose relative to the median
    # residual. It is not a transducer accuracy statement.
    good=(abs(x.LF_Hold/(x.CurW*165.*GF)-1.)<=.15)&(x.Dur_LoadPhase>=0.)&(
        x.tReplace>=x.LEDOff-.1)&(x.Dur_Release>0.)
    yield "consistent",x[good]
    for j in (1,2,4):
        yield f"weight-{j*165}",x[(x.BlockType==1)&(x.CurW==j)]
    for k in (1,2,3):
        yield f"surface-{k}",x[(x.BlockType==2)&(x.CurS==k)]
    yield "mixed",x[x.BlockType==3]
    yield "article-check",x[(x.Part==3)&(x.CurW<=2)]


def statistics(x):
    stats=[]
    for task,a in groups(x):
        group=dict(group=task,n=len(a))
        values=dict(hold_N=a.GF_Hold,peak_N=a.GF_Max,rate_Ns=a.dGF_Max,
             ratio=a.GF_Hold/a.LF_Hold,load_to_weight=a.LF_Hold/(a.CurW*165.*GF),
             lift_ms=(a.tLiftOff-a.tBothDigitTouch)*1000.,
             release_ms=a.Dur_Release*1000.)
        for key,v in values.items():
            row=group|dict(measure=key)
            row.update({f"p{i}":float(np.percentile(v,i)) for i in (10,25,50,75,90,95,99)})
            row["largest"]=float(max(v))
            stats.append(rounded(row,7))
    return stats


def headroom(x):
    return [dict(ceiling_N=cap,n=len(x),over_hold=int(sum(x.GF_Hold>cap)),
                 over_peak=int(sum(x.GF_Max>cap)))
            for cap in (4.,4.903325,7.649,9.80665,12.,15.,18.,20.,22.24,29.42)]


def repetition(x):
    # Compare each changed request with its immediate repetition when
    # the very next trial in the run repeats the new condition. Pair
    # within the same hand, without fitting or reordering any trials.
    out=[]
    for code,field,units in ((1,"CurW","mass"),(2,"CurS","surface-code")):
        nxt=np.roll(x,-1)
        pair=(x.BlockType==code)&(nxt.Lift==x.Lift+1)&(x.Part==nxt.Part)&(x.Run==nxt.Run)
        pair&=(nxt.CurW==x.CurW)&(nxt.CurS==x.CurS)&(x.Lift>1)
        prev=x.PrevW if code==1 else x.PrevS
        for direction in (-1,0,1):
            sub=pair&(np.sign(x[field]-prev)==direction)
            a=x[sub]
            b=nxt[sub]
            first=1000.*(a.tLiftOff-a.tBothDigitTouch)
            second=1000.*(b.tLiftOff-b.tBothDigitTouch)
            out.append(rounded(dict(variable=units,direction=direction,n=len(a),
                   hands=len(np.unique(a.Part)),first_lift_ms=np.median(first),
                   next_lift_ms=np.median(second),paired_time_change_ms=np.median(second-first),
                   next_faster=int(sum(first>second)),
                   paired_hold_change_N=np.median(b.GF_Hold-a.GF_Hold),
                   paired_peak_change_N=np.median(b.GF_Max-a.GF_Max),
                   paired_rate_change_Ns=np.median(b.dGF_Max-a.dGF_Max)),7))
    return out


def audit(x):
    ok=x.BlockType==2
    decrease=0
    for i in np.unique(x.Part):
        subset=x[ok&(x.Part==i)]
        med=[np.median((subset.GF_Hold/subset.LF_Hold)[subset.CurS==k]) for k in (1,2,3)]
        decrease+=int(med[0]>med[1]>med[2])
    return dict(records=len(x),runs=int(sum(x.Lift==1)),
          duration_negative=int(sum(x.Dur_LoadPhase<0.)),
          release_zero=int(sum(x.Dur_Release==0.)),
          placed_early=int(sum(x.tReplace<x.LEDOff-.1)),
          weight_error_15pct=int(sum(abs(x.LF_Hold/(x.CurW*165.*GF)-1.)>.15)),
          fixed_surface3=int(sum((x.BlockType==1)&(x.CurS==3))),
          hands_decreasing=decrease)


def main(record=False,fetch=False):
    x=lifts(fetch=fetch)
    validate(x)
    for label,data in (("way_lifts",statistics(x)),("way_ceiling",headroom(x)),
                       ("way_repeat",repetition(x)),("way_audit",[audit(x)])):
        save(EVIDENCE/(label+".csv"),tab(data),record)
        print(tab(data[:7]))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    ap.add_argument("--fetch",action="store_true")
    main(**vars(ap.parse_args()))
