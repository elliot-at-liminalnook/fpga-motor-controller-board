"""Challenge the electrical veto with drift and slow travel faults.

Retrospective. No actuator sees a new decision during these comparisons.
A flagged record is evidence of detection only, never of a safe outcome.
"""
import argparse
from pathlib import Path
import csv
import json
import numpy as np

from . import coil_motion as m,GF,EVIDENCE
from .reference import rounded
from ..baseline import tab,save
from ..held import need,canonical,digest

GAP=200     # Keep the most recent 10 ms out of the trend fit.
BOX=256     # 12.8 ms
APART=640   # 32 ms between centres
CAP=.04     # micrometres per 50 us sample, 0.8 mm/s
RAMP=(0.,-.002,.002,-.005,.005)
SOURCES=("mounted_count","glide","timed_hold","surface_watch","extension")


def signals(y,lag,drift):
    # Independently reconstruct the same finite-window inverse model.
    # All motion is inferred from sensor words available to this channel.
    V=m.voltage(y["voltage"],drift=drift)
    k=y["wire_A"]
    I=.5*(k[1:]+k[:-1])
    t=np.arange(len(k))*m.STEP
    pred=np.array([np.r_[0.,np.cumsum(V[:-1])*m.STEP],np.r_[0.,np.cumsum(I)*m.STEP],k,t]).T
    b=y["position"]
    j=np.arange(1000,7400,4)
    start=np.tile(j,4)
    stop=start+np.repeat([20,50,100,175],len(j))
    X=pred[stop]-pred[start]
    F=b[stop+lag]-b[start+lag]
    # Algebraically different fit via QR so the check does not call
    # the singular-value decomposition or the deployed normal equations.
    q,r=np.linalg.qr(X)
    a=np.linalg.solve(r,q.T@F)
    need(.2<a[0]<.8 and a[1]<0 and a[2]<0 and np.isfinite(a).all(),"invalid trend fit")
    offset=(pred[:len(b)-lag]@a-b[lag:])*1.e6
    return np.r_[np.zeros(lag),offset]


def adjust(series,begin,end):
    # Positive trend looks like extra travel. Subtract the integral of
    # the rate estimated before the most recent potentially faulty input.
    need(GAP+BOX+APART<=begin<end<=len(series),"motion history")
    i=np.arange(begin,end)-GAP
    p=np.r_[0.,np.cumsum(series)]
    mean=(p[i]-p[i-BOX])/BOX
    earlier=(p[i-APART]-p[i-APART-BOX])/BOX
    rate=np.clip((mean-earlier)/APART,-CAP,CAP)
    return series[begin:end]-np.cumsum(rate)


def screen(error,begin):
    need(len(error)>=m.BLUR,"interval length")
    means=np.convolve(error,np.ones(m.BLUR)/m.BLUR,"valid")
    mins=np.lib.stride_tricks.sliding_window_view(np.pad(means,(m.SPAN,0),mode="edge"),m.SPAN+1)
    increase=means-mins.min(axis=1)
    hits=np.flatnonzero(increase>m.BOUND)
    return (int(begin+hits[0]+m.BLUR-1) if len(hits) else -1),float(max(increase))


def read(y,lag,drift):
    on=np.flatnonzero(y["target"]>0.)
    begin=int(on[0])
    end=int(on[-1]+1)
    need(np.all(np.diff(on)==1) and begin>7580,"unusable trend visit")
    bias=signals(y,lag,drift)
    first,peak=screen(bias[begin:end],begin)
    after,remains=screen(adjust(bias,begin,end),begin)
    return first,after,peak,remains


def simulate(source,row,receipt,old):
    y=m.ex.r.evidence(source,receipt)
    previous=int(old["old"])
    injection=int(row.get("injection",-1))
    high=np.flatnonzero(y["peak"]>1.5*float(row["target_gf"])*GF)
    limit=int(high[0]) if len(high) else -1
    def early(k):return int(0<=k and (previous<0 or k<previous))
    calibrated=int(old["calibrated"])
    for drift in RAMP:
        if calibrated:
            lag=int(old["lag"])
            orig,now,top,bottom=read(y,lag,drift)
            if drift==0.:
                need(orig==int(old["first"]) and np.isclose(top,float(old["maximum_um"]),atol=1.e-7),
                     "independent drift-free check")
            if drift==.002:need(early(orig)==int(old["offset"]),"drift comparison")
        else:
            # A failed lag or fit leaves the previous veto in force.
            orig=now=int(old["first"])
            top=bottom=None
        yield rounded(dict(suite=source,case=row["case"],group=row["group"],device=row["device"],
            accepted=row["accepted"],calibrated=calibrated,drift_mV_s=1000.*drift,previous=previous,
            injected=injection,over=limit,fixed=orig,corrected=now,new_fixed=early(orig),new_corrected=early(now),
            margin_ms=(limit-now)*.05 if early(now) and limit>=0 else None,
            delay_ms=(now-injection)*.05 if early(now) and injection>=0 else None,
            fixed_um=top,corrected_um=bottom),10)


def slow():
    # A count is lost whenever unreported motion crosses half a
    # division. Sweep its phase over an entire 3.175 um interval.
    n=10000
    start=2800
    injected=4100
    dt=m.STEP
    period=3.175
    samples=np.arange(n)
    for rate in (0.,.1,.2,.35,.50,.60,.70,.80,1.,1.5):
        for offset in np.arange(16)/16.:
            change=np.minimum(np.maximum(0.,samples-injected)*dt*rate*1000.,25.)
            err=period*np.floor(offset+change/period)
            ordinary,_=screen(err[start:],start)
            update,_=screen(adjust(err,start,n),start)
            yield dict(um_s=round(rate*1.e3),phase_16=round(offset*16),
                   fixed=ordinary,corrected=update,missing_um=max(err),
                   at_fixed_um=err[ordinary] if ordinary!=-1 else None,
                   at_corrected_um=err[update] if update!=-1 else None)


def source():
    return dict(readback=digest(Path(__file__)),original=m.key("coil_review"),
           implementation=digest(m.HEADER),observer=digest(Path(m.__file__)),
           input_hashes={name:m.key(name) for name in SOURCES},
           policy=dict(gap=GAP,width=BOX,interval=APART,cap=CAP,drifts=list(RAMP)))


def main(record=False):
    with (EVIDENCE/"coil_review.csv").open() as stream:
        index={(x["suite"],x["case"]):x for x in csv.DictReader(stream)}
    records=[]
    for suite in SOURCES:
        for row,packet in m.previous(suite):
            old=index[suite,row["case"]]
            records.extend(simulate(suite,row,packet,old))
        print(suite,len(records),flush=True)
    need(len(records)==len(index)*len(RAMP),"incomplete drift panel")
    save(EVIDENCE/"coil_drift.csv",tab(records),record)
    save(EVIDENCE/"coil_slow.csv",tab(list(slow())),record)
    save(EVIDENCE/"coil_drift.json",canonical(source()),record)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    main(cli.parse_args().record)
