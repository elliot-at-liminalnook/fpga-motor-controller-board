"""Estimate carriage motion from terminal voltage and current before trusting the ruler."""
import argparse
from pathlib import Path
import json
import numpy as np
from . import extension as ex,EVIDENCE,HERE,GF
from .reference import rounded
from ..held import need,canonical,digest
from ..baseline import tab,save

HEADER=HERE/"coil_motion.hpp"
CODE=1<<26
STEP=.00005
BOUND=4.7625  # micrometres
BLUR=14
SPAN=140


def voltage(v,noise=.0008660254,scale=1.007,offset=.003,pitch=.0005,drift=0.):
    i=np.arange(len(v),dtype=np.uint32)
    u=(i+94621)*2654435761
    u^=u>>16
    u*=2246822519
    u^=u>>13
    delta=noise*((u&65535).astype(float)/65535.-.5)
    x=(v*scale+offset+delta+drift*i*STEP)/pitch
    return pitch*ex.s.nearest(x)


def estimate(y,*,width=BLUR,span=SPAN,bound=BOUND,**noise):
    # Work from completed intervals only and establish the measurement
    # delay by matching digital samples before the arm finishes moving.
    p,i,r,u,demand=[y[k] for k in ("position","wire_A","measured","voltage","target")]
    need(len(i)>7580 and all(len(t)==len(i) for t in (p,r,u,demand)),"coil monitor length")
    on=np.flatnonzero(demand>0.)
    need(len(on)>=width and np.all(np.diff(on)==1),"one probe request")
    failure=dict(first=int(on[0]),calibrated=0,lag=-1,fit_Vs_m=None,fit_ohm=None,
               fit_uH=None,offset_mV=None,maximum_um=None)
    delays=[k for k in range(4) if np.array_equal(i[4-k:640-k],r[4:640])]
    if len(delays)!=1 or on[0]<7580:return failure
    lag,=delays
    # The extra term in absolute time accounts for voltage offset
    # and a current offset multiplied by terminal resistance.
    voltage_time=np.r_[0.,np.cumsum(voltage(u[:-1],**noise))*STEP]
    charge=np.r_[0.,np.cumsum((i[1:]+i[:-1])*.5)*STEP]
    inputs=np.array([voltage_time,charge,i,np.arange(len(i))*STEP]).T
    a=np.arange(1000,7400,4)
    def blocks(column):
        return np.concatenate([column[a+n]-column[a] for n in (20,50,100,175)])
    design=blocks(inputs)
    result,_,rank,_=np.linalg.lstsq(design,blocks(p[lag:]),rcond=None)
    v,t,c,b=result
    if rank!=4 or not (.2<v<.8 and t<0 and c<0):return failure
    error=(inputs[on-lag]@result-p[on])*1.e6
    avg=np.convolve(error,np.ones(width)/width,"valid")
    # First reading is the initial reference. Include whatever recent
    # history is available while the window fills.
    start=np.pad(avg,(span,0),mode="edge")
    least=np.lib.stride_tricks.sliding_window_view(start,span+1).min(axis=1)
    jump=avg-least
    flags=np.flatnonzero(jump>bound)
    return rounded(dict(first=int(on[width-1+flags[0]]) if len(flags) else -1,
        calibrated=1,lag=lag,fit_Vs_m=1./v,fit_ohm=-t/v,fit_uH=-1.e6*c/v,
        offset_mV=1000.*b/v,maximum_um=max(jump)),9)


def install(wd):
    ex.install(wd)
    (wd/"force/wrist"/HEADER.name).write_bytes(HEADER.read_bytes())
    ex.s.g.q.p.arm_bench.patch(wd,"../force/wrist/stylus.hpp",
        ("struct Tool {",'#include "coil_motion.hpp"\nstruct Tool {\n    CoilMotion faraday{};'),
        ("        reason|=extent.inspect(reading.position,reading.force,command.target);",
         """        reason|=extent.inspect(reading.position,reading.force,command.target);
        reason|=faraday.check(j,applied,i,reading.amps,reading.position,command.target);"""))


def extra(wd):
    return ex.extra(wd)|dict(motion=digest(Path(__file__)),implementation=digest(HEADER))


def score(t,d,z,row):
    values=ex.score(t,d,z,row)
    independent=estimate(z)
    tick=independent["first"]
    prior=row["trip"]
    need((tick<0 or (prior>=0 and prior<=tick)) and
         (not row["mask"]&CODE or prior==tick>=0),"online and replayed electrical vote")
    need(tick!=prior or tick<0 or row["mask"]&CODE,"missing electrical trip")
    return values|{"coil_"+k:v for k,v in independent.items()}


def cases():
    # The first ten are paired with prior full traces. Add new arms and
    # vary the fault type without changing the operating envelope.
    for i in (0,1,16,19,24):
        for label,params in (("reference",{}),("paired",dict(fault=16))):
            yield label,i,ex.s.g.job(i,interval=i>=16,**params)
    for i in range(30,38):
        for label,params in (("fresh",{}),("attack",dict(fault=16))):
            yield label,i,ex.s.g.job(i,interval=True,**params)
    for i in (0,24):
        for label,params in (("fine",dict(fault=16,steps=2)),("lost",dict(fault=10,at=8200)),
            ("loss",dict(shift=-1)),("partial",dict(fault=15,at=8200)),
            ("gain",dict(fault=13)),("joint",dict(fault=14))):
            yield label,i,ex.s.g.job(i,interval=i>=16,**params)


def key(suite):
    p=EVIDENCE/(suite+".json")
    return [digest(p),digest(p.with_suffix(".csv"))]


def previous(suite):
    source=json.loads((EVIDENCE/(suite+".json")).read_text())["cases"]
    return zip(ex.r.read(suite),source,strict=True)


def compare(record):
    before={("reference" if name in ("normal","new") else "paired",q["device"]):(q,run)
           for q,run in previous("extension") if (name:=q["group"]) in
           {"normal","new","paired","new_paired"}}
    rows=[]
    for q,run in previous("coil_motion"):
        if q["group"] not in ("reference","paired"):continue
        u,ref=before[q["group"],q["device"]]
        y=ex.r.evidence("coil_motion",run)
        original=ex.r.evidence("extension",ref)
        need(ref["stimulus"]==run["stimulus"] and original.keys()==y.keys(),"unmatched mechanism")
        at=int(q["trip"])
        n=at if at>=0 else len(y["j"])
        for k in original:
            need(np.array_equal(y[k][:n],original[k][:n]),"motion contrast "+k)
        high=np.flatnonzero(original["peak"]>1.5*float(q["target_gf"])*GF)
        need(estimate(original)["first"]==int(q["coil_first"]),"first vote changed")
        margin=(high[0]-at)*.05 if at>=0 and len(high) else None
        rows.append(rounded(dict(device=q["device"],case=q["case"],group=q["group"],
          old=u["case"],matched=n,channels=len(y),old_peak_gf=u["peak_gf"],peak_gf=q["peak_gf"],
          earlier_ms=margin,accepted=q["accepted"],trip=q["trip"],first_limit=int(high[0]) if len(high) else -1,
          fired_gf=max(y["peak"][:at])/GF if at>0 else None,late_gf=max(y["peak"][at:])/GF if at>=0 else None)))
    need(len(rows)==10,"missing comparison")
    save(EVIDENCE/"coil_comparison.csv",tab(rows),record)


def review(record):
    # Read-only screen of earlier visits. Include stopped records in
    # the audit. A second warning after a latch has no protection value.
    records=[]
    identity=dict(program=digest(Path(__file__)),veto=digest(HEADER))
    for suite in ("mounted_count","glide","timed_hold","surface_watch","extension"):
        identity[suite]=key(suite)
        for row,run in previous(suite):
            y=ex.r.evidence(suite,run)
            x=estimate(y)
            old=int(row["trip"])
            def earlier(i):
                return int(i>=0 and (old<0 or i<old))
            additional={}
            for k,kwargs in (("noisy",dict(noise=.001732,pitch=.001)),
                          ("offset",dict(drift=.002)),("coarse",dict(noise=.003464,pitch=.002))):
                other=estimate(y,**kwargs)
                additional[k]=earlier(other["first"])
            records.append(dict(suite=suite,case=row["case"],device=row["device"],group=row["group"],
                    accepted=row["accepted"],old=old,earlier=earlier(x["first"]),**x,**additional))
        print(suite,len(records),flush=True)
    save(EVIDENCE/"coil_review.csv",tab(records),record)
    save(EVIDENCE/"coil_review.json",canonical(identity),record)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    cli.add_argument("--review",action="store_true")
    cli.add_argument("--resume",action="store_true")
    cli.add_argument("--readback",action="store_true")
    args=cli.parse_args()
    if args.review:review(args.record)
    else:
        if not args.readback:ex.s.g.f.run("coil_motion",cases,install,args.record,extra,score,args.resume)
        compare(args.record)
