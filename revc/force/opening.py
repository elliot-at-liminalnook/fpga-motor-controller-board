"""Can a finger learn the onset separately from its settled periodic command?"""
import argparse
from contextlib import contextmanager
import ctypes as ct
import csv
import json
from pathlib import Path
from unittest.mock import patch
import numpy as np

from . import EVIDENCE,HERE,OUT,GF,repeat_transfer as r
from .reference import rounded,rms
from ..held import need,canonical,digest,data_hash
from ..baseline import save,tab

b=r.build
LAYERS=HERE/"opening.hpp"
SPAN=1600
SEED=32714417
ROUNDS=6
REPLAY=931733
# Keep the first four earlier simulations for exact comparisons. Use
# a different set to score the final algorithm, without choosing cases.
CHECK=(0,6,11,15)
FRESH=12


@contextmanager
def active(cpu):
    # Reuse the original build process in this single-process experiment.
    # The actual source and its on-disk cache stay unchanged.
    inputs=b.inputs
    prepare=b.prepare
    def extra(name):
        return inputs(name)|dict(opening=digest(LAYERS),experiment=digest(Path(__file__)))
    def setup(work,info):
        target=prepare(work,info)
        (target/LAYERS.name).write_bytes(LAYERS.read_bytes())
        b.change(target/"repeat.hpp",
              ('#include "repeat_start.hpp"','#include "repeat_start.hpp"\n#include "opening.hpp"'),
              ('        command+=request*wave;','        applied=add_opening(applied,authorization.arm-1,c.period_bound);\n        command+=request*wave;'))
        return target
    b.library.cache_clear()
    try:
        with patch.object(b,"inputs",extra),patch.object(b,"prepare",setup):
            with b.active(cpu) as (fn,info):
                load=ct.CDLL(str(b.compiled(cpu)[0])).set_opening
                load.argtypes=[ct.POINTER(ct.c_double),ct.c_int]
                load.restype=ct.c_int
                def enter(values):
                    x=np.ascontiguousarray(values,dtype=np.float64)
                    need(x.shape==(SPAN,) and load(x.ctypes.data_as(load.argtypes[0]),len(x))==0,
                         "invalid opening")
                yield enter,info
    finally:
        b.library.cache_clear()


def revise(previous,request,indication,rate=.48,lead=38.9,width=18.,delay=6.5):
    # 325 us of measurement delay. Advance the smoothed error by the
    # 35 degree lead used at 50 Hz (38.89 samples). The second half
    # tapers away so the main learning rule owns the settled motion.
    previous=np.asarray(previous)
    need(previous.shape==(SPAN,) and len(request)==len(indication) and
         len(request)>SPAN+200 and np.isfinite(request).all() and
         np.isfinite(indication).all(),"training histories")
    t=np.arange(len(request))
    aligned=np.interp(t+delay,t,indication)
    observed_error=request-aligned
    a=np.arange(-84,85)
    kernel=np.exp(-.5*(a/width)**2)
    correction=np.convolve(observed_error,kernel/sum(kernel),mode="same")
    indices=np.arange(SPAN)
    fade=.5+.5*np.cos(np.pi*np.maximum(0.,(indices-799.)/800.))
    change=rate*np.interp(indices+lead,t,correction)*fade
    return np.clip(previous+change,-.035,.035)


def witness(sign,mean,profile,added):
    # A separate, read-only copy of the planned correction. Its fixed
    # first 400 outputs are known before the command. No sensor truth.
    angle=(np.arange(400)+.5)*np.pi/200.
    approved=sign*np.clip(mean[0]*np.sin(angle)+mean[1]*np.cos(angle)+profile[:400],-.035,.035)
    error=np.abs(approved-added[:400])
    bad=np.flatnonzero(error>1.e-8)
    return (int(bad[0]) if len(bad) else -1),float(max(error)/GF)


def take(run,enter,mean,sign,scale,profile,noise,key):
    # A corrupted sign at the input of the correction generator still
    # leaves the primary command and its independent schedule untouched.
    applied=-sign if key["method"]=="reversed" else sign
    enter(applied*profile)
    y,n,event=r.execute(run,scale,sign,applied*mean,2,seed=noise)
    observed=y.corrected[n:]
    command=y.request[n:]
    d=y.adjustment[n:]
    need(r.first_disagreement(command,r.COUNT,sign)==r.COUNT,"unintended command")
    phi=r.T.phase(np.arange(400))
    wave=mean[0]*np.sin(phi)+mean[1]*np.cos(phi)
    expected=applied*np.clip(wave+profile[:400],-.035,.035)
    need(np.max(abs(d[:400]-expected))<1.e-10,"onset phase")
    flag,deviation=witness(sign,mean,profile,d)
    scores=r.assess(y,n,event,sign,3,"continue",applied*mean)
    instant=(y.actual[n:]-command)/GF
    row=key|dict(sign=sign,scale=scale,noise=noise,witness_at=flag,witness_peak_gf=deviation,
        trim_gf=max(abs(profile))/GF,
        saturated=int(np.sum(abs(d)>=.03499999)),
        opening_5ms=rms(instant[:100]),through_80ms=rms(instant[:SPAN]),
        after_80ms=rms(instant[SPAN:]),peak_80ms=max(abs(instant[:SPAN])))|scores
    log=dict(history=data_hash(y.tobytes()),before=data_hash(y[:n].tobytes()),
             profile=data_hash(profile.tobytes()))
    return rounded(row,10),log,(command,observed)


def run_one(enter,cpu,mean,i,seed,refine=1,steps=ROUNDS):
    fixture=r.fixture(i,seed,refine)
    results=[]
    signals=[]
    key=dict(cpu=cpu,i=i,seed=seed,refine=refine)
    def pair(name,j,curve,noise,scale=1.):
        observed=[]
        pre=None
        for sign in (1,-1):
            value,record,history=take(fixture,enter,mean,sign,scale,curve,noise,
                                        key|dict(method=name,round=j))
            results.append(value)
            signals.append(record)
            if pre is None:pre=record["before"]
            need(pre==record["before"],"signed preload")
            observed.append(history)
        return tuple((a-z)*.5 for a,z in zip(*observed,strict=True))
    empty=np.zeros(SPAN)
    current=empty.copy()
    for k in range(steps):
        demand,feedback=pair("practice",k,current,328903+1379*k)
        current=revise(current,demand,feedback)
    for factor in ((1.,) if refine!=1 else (1.,.8,1.25)):
        for mode,curve in (("wave",empty),("onset",current)):
            pair(mode,steps,curve,REPLAY,factor)
        need(len({x["before"] for x in signals[-4:]})==1,"different restart")
    pair("reversed",steps,current,REPLAY)
    need(signals[-1]["before"]==signals[steps*2+2]["before"],"changed approach in inverted trial")
    # Corrupt the request early, while the table is still active.
    if refine==1:
        enter(current)
        y,n,_=r.execute(fixture,1.,1,mean,2,seed=REPLAY)
        need(data_hash(y.tobytes())==signals[steps*2+2]["history"],"unrepeatable learned start")
        interrupted=fixture[0].copy()
        interrupted[n+247:,0]+=.00005
        z,j,_=r.execute((interrupted,*fixture[1:]),1.,1,mean,2,seed=REPLAY)
        need(j==n and np.array_equal(y[:n+247],z[:j+247]) and
             z.repeat_block[j+247] and not np.any(z.adjustment[j+247:]),"early override")
        denial=dict(frame=247,normal=data_hash(y.tobytes()),corrupt=data_hash(z.tobytes()),
                    before=data_hash(y[:n+247].tobytes()),
                    leftover=abs(y.adjustment[n+247])/GF)
    else:denial={}
    return dict(rows=results,signals=signals,denial=denial)


def originals():
    previous=json.loads((EVIDENCE/"repeat_transfer.json").read_text())
    with (EVIDENCE/"repeat_transfer.csv").open() as stream:
        old={(r0["cpu"],int(r0["i"]),int(r0["refine"]),float(r0["compliance"]),int(r0["sign"])):s["signals"]
             for r0,s in zip(csv.DictReader(stream),previous["signals"],strict=True)
             if r0["task"]=="continue" and r0["initial"]=="group"}
    return old,{c:np.array(v["mean"]) for c,v in previous["build"].items()}


def cases():
    for cpu in ("arm","fpga"):
        for i in CHECK:yield cpu,i,r.SEED,1
        for i in range(FRESH if cpu=="arm" else 4):yield cpu,i,SEED,1
        for i in (0,2):yield cpu,i,SEED,4


def source():
    return dict(implementation=digest(Path(__file__)),extension=digest(LAYERS),
        prior=r.source(),transfer=digest(EVIDENCE/"repeat_transfer.json"),rounds=ROUNDS,
        seed=SEED,fresh=FRESH,span=SPAN)


def main(record=False,resume=False,only=None,explore=False):
    previous,means=originals()
    table=[]
    proofs=[]
    builds={}
    expect=source()
    root=OUT/"opening"/data_hash(canonical(expect).encode())[:20]
    root.mkdir(exist_ok=True,parents=True)
    for cpu in ("arm","fpga"):
        jobs=[v for v in cases() if v[0]==cpu and (only is None or (v[2]==r.SEED and v[1]==only))]
        if explore and cpu=="fpga":continue
        with active(cpu) as (enter,info):
            builds[cpu]=info
            for _,i,seed,refine in jobs:
                path=root/f"{cpu}_{i}_{seed}_{refine}.json"
                if resume and path.is_file():
                    item=json.loads(path.read_text())
                    value=item["value"]
                    need(data_hash(canonical(value).encode())==item["hash"],"cached opening")
                else:
                    value=run_one(enter,cpu,means[cpu],i,seed,refine)
                    path.write_text(json.dumps(dict(value=value,hash=data_hash(canonical(value).encode())),
                                                allow_nan=False))
                for row,item in zip(value["rows"],value["signals"],strict=True):
                    if row["method"]=="wave" and seed==r.SEED:
                        need(previous[cpu,i,refine,row["scale"],row["sign"]]==item["history"],
                             "earlier run changed")
                    table.append(row)
                proofs.append(dict(cpu=cpu,i=i,seed=seed,refine=refine,
                             denial=value["denial"],signals=value["signals"]))
                subset=[t for t in value["rows"] if t["method"]!="practice" and t["scale"]==1.]
                print(cpu,i,seed,refine,*[round(v["first_gf"],4) for v in subset],
                      *[v["entire"] for v in subset],flush=True)
    if only is None and not explore:
        need(len(proofs)==len(list(cases())) and source()==expect,"incomplete evidence")
        save(EVIDENCE/"opening.csv",tab(table),record)
        save(EVIDENCE/"opening.json",canonical(expect|dict(build=builds,episodes=proofs)),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--resume",action="store_true")
    p.add_argument("--only",type=int,choices=CHECK)
    p.add_argument("--explore",action="store_true")
    main(**vars(p.parse_args()))
