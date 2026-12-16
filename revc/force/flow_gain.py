"""Calibrate relative displacement from the earlier light inspection in the same grasp."""
from contextlib import contextmanager
from dataclasses import asdict,replace
from pathlib import Path
import argparse
import ctypes as ct
import csv
import json
import sys
import numpy as np

from . import level_study as s, HERE, EVIDENCE, OUT
from .finger import FS,DT
from .reference import rounded
from ..held import need,digest,canonical,data_hash
from ..baseline import save,tab

a=s.stage
f=s.f
t=a.t
pilot=s.pilot
HEADER=HERE/"flow_gain.hpp"
UNSEEN=8165467


def identity():
    return dict(algorithm=digest(HEADER),simulation=digest(Path(__file__)),
                basis=a.identity(),level=s.sources())


def install(path):
    a.install(path)
    (path/HEADER.name).write_bytes(HEADER.read_bytes())
    t.change(path/"leveling.hpp",
        ("struct Target {",'#include "flow_gain.hpp"\nstruct Target {'),
        ("convert(p.gain_b*(height+gap)+d.b)",
         "convert(p.gain_b*(j>=recipe.end+320 ? recipe.right : 1.)*(height+gap)+d.b)"),
        ("struct LevelLoop {","struct LevelLoop {\n    OpticalScale scale;"),
        ("        angle=p.estimate+std::asin(clamp((image.b-image.a+",
         "        scale.visit(j,image);\n        angle=p.estimate+std::asin(clamp((scale.span(image)+"))


def bind(fn,lib):
    a.bind(fn,lib)
    fn.schedule=lib.schedule_flow
    fn.schedule.argtypes=[ct.c_int,ct.c_double,ct.c_int,ct.c_int]
    fn.schedule.restype=None


def factors(time,words,end,adjust,zero):
    # Independent readback of one weight per unique acquisition.
    if not adjust:return np.ones(2),np.zeros(2)
    centers=end-np.arange(2,-1,-1)*7600
    window=[words[:,(time>=j-1000)&(time<j)] for j in centers]
    need(min(c.shape[1] for c in window)>=5,"insufficient calibration exposures")
    left,mid,right=(c.mean(axis=1) for c in window)
    avg=(left+right)*.5
    diff=avg-mid
    need(np.all((.00225<diff)&(diff<.00375)),"bad travel reading")
    return .003/diff,avg if zero else np.zeros(2)


def optical(protocol,memo,v,y,r,d):
    """Recompute the raw camera words, corrected sight line and new travel."""
    end,late,act,zero=protocol
    p=v.spec
    times=np.arange(len(d))
    ticks=times[::p["sample"]]
    ticks=ticks[ticks+p["lag"]<len(d)]
    gap=.5*p["distance"]*np.sin(f.before(r.theta)[ticks])-f.before(d.travel)[ticks]
    height=f.before(y.block.height-y.block.lift)[ticks]
    gain=p["gain_b"]*np.where(ticks>=end+320,late,1.)
    ideal=np.stack([p["gain_a"]*(height-gap),gain*(height+gap)])
    raw=np.rint((ideal+v.noise[ticks,:2].T)/p["pitch"])*p["pitch"]
    delivery=ticks+p["lag"]
    last=np.searchsorted(delivery,times,side="right")-1
    valid=last>=0
    words=np.stack([d.reading_a,d.reading_b])
    need(np.all(d.valid==valid) and np.all(d.age[~valid]==-1) and
         np.array_equal(times[valid]-ticks[last[valid]],d.age[valid]) and
         np.array_equal(words[:,valid],raw[:,last[valid]]) and np.all(words[:,~valid]==0.),
         "optical path disagrees")
    scale,base=factors(ticks,raw,end,act,zero)
    need(end+320<p["start"] and p["lag"]<320,"calibration crosses release")
    memo.append(np.r_[scale,base])
    delta=words[1]-words[0]
    at=slice(end+320,None)
    delta[at]=scale[1]*(words[1,at]-base[1])-scale[0]*(words[0,at]-base[0])
    pos=np.zeros(len(times))
    pos[valid]=d.index[ticks[last[valid]]]
    angle=p["estimate"]+np.arcsin(np.clip((delta+2.*pos)/.060,-.5,.5))
    need(np.max(np.abs(angle-d.seen))<1.e-12,"calibrated angle disagrees")
    # Rebuild the first-order reference filter without simulator state.
    from scipy.signal import lfilter
    start=p["start"]
    goal=np.clip(.030*p["rate"]*(d.ideal[start:]-angle[start:]),-.0055,.0055)
    gain=DT/(p["smooth"]+DT)
    rate=lfilter([gain],[1.,gain-1.],goal)
    auto=(d.cut[start:]<0.)*p["enabled"]
    check=np.clip(f.before(d.ref)[start:]+DT*auto*rate,-.001,.001)
    need(np.max(np.abs(check-d.ref[start:]))<1.e-12 and not d.ref[:start].any(),"reference mismatch")


@contextmanager
def tracker(protocol,measurements):
    # The private build has a different optical readback. Scope the two
    # hooks to this serial job. Restore the default even on failed checks.
    previous=a.ADDON,pilot.optic
    try:
        a.ADDON=sys.modules[__name__]
        t.binary(a.ADDON)[0].schedule(*protocol)
        pilot.optic=lambda *x:optical(protocol,measurements,*x)
        yield
    finally:
        a.ADDON,pilot.optic=previous


def recipes(novel):
    # In all impaired scans the right reader starts 10% low. In late,
    # the same surface changes again by 3% after the measuring stroke.
    standard={"nominal":("live",1.,0,0),"low":("dim10",1.,0,0),
        "restored":("dim10",1.,1,1),"changed":("dim10",.97,1,1)}
    if novel:return standard|{"locked":("locked",1.,0,0),"marked":("search",1.,0,0)}
    return standard|{"gain_only":("dim10",1.,1,0),"trim":("live",1.,1,1)}

def conditions(part,novel,shift,prior=None):
    d,origin,report,_=f.base.prepare(part,part.angles)
    angle=f.base.measure(d,origin,part)
    if prior is not None:
        need(abs(angle-prior)<1.e-6,"lateral reading changed")
        angle=prior
    end=int(d.moves[0]["at"])
    stage=f.p.shift(f.p.permission(d,4.5),f.p.GLIDE)
    scan=bool(report["visit_ok"])
    initial=.5*np.subtract(*part.angles)
    body=replace(f.BODY,shift=shift)
    opts=s.options()
    first=None
    for case,(name,late,enabled,zero) in recipes(novel).items():
        spec=a.generate(part,stage,opts[name],angle)
        readings=[]
        if name in ("locked","search"):
            row,start,signal=pilot.read_pair(part,"same",initial,scan,body,stage,spec)
            data=[1.,1.,0.,0.]
        else:
            with tracker((end,late,enabled,zero),readings):
                row,start,signal=pilot.read_pair(part,"same",initial,scan,body,stage,spec)
            need(len(readings)==2 and np.array_equal(*readings),"second calibration changed")
            data=readings[0]
        if first is None:first=start
        need(first==start,"earlier physical motion changed")
        fields=dict(policy=case,law=name,unseen=int(novel),shift_mm=shift*1.e3,scan_deg=angle,
            finish=end,ratio_l=data[0],ratio_r=data[1],origin_l_um=data[2]*1.e6,
            origin_r_um=data[3]*1.e6,relative=late,enabled=enabled,zero=zero,
            gain_l=spec.spec["gain_a"],gain_r=spec.spec["gain_b"])
        yield rounded(fields,10)|row,dict(before=start,signals=signal,scatter=data_hash(spec.noise.tobytes()),
                                    sweep=end,plan=asdict(opts[name]))


def articles():
    for seed in (f.p.FRESH,f.base.FRESH,UNSEEN):
        for part in f.base.panel(seed):
            if part.level!=4.5:continue
            offset=np.random.default_rng([seed,part.i,833]).uniform(-.001,.001) if seed==UNSEEN else 0.
            yield part,seed==UNSEEN,offset


def bases():
    with (EVIDENCE/"level.csv").open() as fp:rows=list(csv.DictReader(fp))
    proof=json.loads((EVIDENCE/"level.json").read_text())
    logs=proof.pop("items")
    need(proof==s.sources(),"repeat carriage trials first")
    table={(int(r["seed"]),int(r["index"]),r["law"]):(r,summary)
        for r,summary in zip(rows,logs,strict=True)
        if r["body"]=="centre" and r["strategy"]=="same" and r["refine"]=="1"}
    return table


def main(record=False,resume=False,only=None):
    controls=bases()
    trial=identity()|dict(script=digest(Path(__file__)),unseen=UNSEEN,
         controls=[digest(EVIDENCE/n) for n in ("level.json","level.csv")])
    directory=OUT/"optical"/data_hash(canonical(trial).encode())[:20]
    directory.mkdir(parents=True,exist_ok=True)
    numbers=[]
    records=[]
    for j,(part,novel,offset) in enumerate(articles()):
        if only is not None and only!=j:continue
        k=part.seed,part.i
        path=directory/f"{part.seed}-{part.i}.json"
        if resume and path.exists():
            data=json.loads(path.read_text())
            need(data["hash"]==data_hash(json.dumps(data["items"],allow_nan=False).encode()),"incomplete trial")
            result=data["items"]
        else:
            prior=None
            if not novel:
                # Use the exact estimate from the scan table so the reference
                # controller sees the identical starting word as level_study.
                prior=pilot.prior(f.anchor()[(*k,"same")][0])
            result=list(conditions(part,novel,offset,prior))
            path.write_text(json.dumps(dict(items=result,hash=data_hash(json.dumps(result,allow_nan=False).encode())),allow_nan=False))
        for (row,proof),label in zip(result,recipes(novel),strict=True):
            need((row["seed"],row["index"],row["policy"])==(*k,label),"unexpected calibration")
            if not novel and label in ("nominal","low"):
                anchor,old=controls[(*k,row["law"])]
                need(proof["before"]==old["prefix"] and proof["signals"]==old["signals"]
                     and row["individual_gf"]==float(anchor["individual_gf"]),"unmatched raw optics")
            print(j,*k,label,row["held"],row["complete"],row["individual_gf"],
                  row["ratio_r"],row["mismatch_deg"],flush=True)
            numbers.append(row)
            records.append(proof)
    if only is None:
        need(len(numbers)==216,"incomplete held-out cohort")
        save(EVIDENCE/"flow_gain.csv",tab(numbers),record)
        save(EVIDENCE/"flow_gain.json",canonical(trial|dict(items=records)),record)


if __name__=="__main__":
    opts=argparse.ArgumentParser(description=__doc__)
    opts.add_argument("--only",type=int)
    opts.add_argument("--resume",action="store_true")
    opts.add_argument("--record",action="store_true")
    main(**vars(opts.parse_args()))
