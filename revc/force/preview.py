"""Pay for an earlier control action by counting force before the scheduled wave."""
from contextlib import contextmanager
import argparse
import csv
import ctypes as ct
import json
from pathlib import Path
from unittest.mock import patch
import numpy as np
from . import EVIDENCE,OUT,GF,opening as m
from .reference import rounded,rms
from ..held import need,canonical,digest,data_hash
from ..baseline import save,tab

r=m.r
b=m.b
LEAD=60

# The host explicitly authorizes this extra interval before the 50 Hz plan.
# Use only the existing repeat input. A broken prefix cannot re-arm later.
TABLE="""
static std::array<double,60> early{};
// Separate table supplied by the permission side of the simulation.
static std::array<double,460> expected_add{};
static int checked_sample=0, mismatch=-1;
extern "C" int permit_add(const double* data,int n) {
    mismatch=0;
    if(!data || n!=460)return -1;
    for(int j=0;j<n;j++){
        if(!std::isfinite(data[j]) || std::abs(data[j])>.03500001)return -1;
        expected_add[j]=data[j];
    }
    checked_sample=0;
    mismatch=-1;
    return 0;
}
extern "C" int when_blocked(){return mismatch;}
inline bool same_add(double extra){
    if(mismatch>=0)return false;
    if(checked_sample>=460)return true;
    if(!std::isfinite(extra) || std::abs(extra-expected_add[checked_sample])>1.e-8){
        mismatch=checked_sample;
        return false;
    }
    ++checked_sample;
    return true;
}
extern "C" int set_prefix(const double* data,int n){
    early.fill(0.);
    if(!data || n!=60)return -1;
    for(int j=0;j<n;j++)
        if(!std::isfinite(data[j]) || std::abs(data[j])>.035)return -1;
    for(int j=0;j<n;j++)early[j]=data[j];
    return 0;
}
"""
ARM="""
        if(prefix<60){
            if(authorization.finished || previous_cycle.strategy!=2 ||
                !valid || !std::isfinite(request) || !std::isfinite(sensor) ||
                std::abs(request-4.)>1.e-8 || std::abs(sensor-request)>c.period_guard){
                authorization.finished=true;
                blocked=true;
                return applied=0.;
            }
            const double requested=early[prefix++];
            return applied=requested==0. ? 0. : std::clamp(requested,-c.period_bound,c.period_bound);
        }
"""


@contextmanager
def active():
    inputs=b.inputs
    prepare=b.prepare
    def setup(work,info):
        target=prepare(work,info)
        src=target/"repeat_start.hpp"
        src.write_text(src.read_text()+TABLE)
        b.change(target/"axis.hpp",
            ("        require(!u.fine ||", """        if(u.repeat && !same_add(addition)){
            repeat.authorization.finished=true;
            repeat.blocked=true;
            repeat.applied=0.;
            addition=0.;
        }
        require(!u.fine ||"""))
        b.change(target/"repeat.hpp",
            ("Burst authorization{};","Burst authorization{}; int prefix=0;"),
            ("if(authorization.arm)authorization.finished=true;","if(prefix || authorization.arm)authorization.finished=true;"),
            ("        if(!authorization.valid(request)){",ARM+"        if(!authorization.valid(request)){"))
        return target
    def key(name):
        return inputs(name)|dict(prefix=digest(Path(__file__)))
    with patch.object(b,"inputs",key),patch.object(b,"prepare",setup):
        with m.active("arm") as (late,build):
            dll=ct.CDLL(str(b.compiled("arm")[0]))
            load=dll.set_prefix
            load.argtypes=[ct.POINTER(ct.c_double),ct.c_int]
            load.restype=ct.c_int
            check=dll.permit_add
            check.argtypes=load.argtypes
            check.restype=ct.c_int
            trip=dll.when_blocked
            trip.argtypes=[]
            trip.restype=ct.c_int
            def enter(a,z,planned):
                x=np.ascontiguousarray(a,dtype=np.float64)
                need(x.shape==(LEAD,) and load(x.ctypes.data_as(load.argtypes[0]),len(x))==0,"bad prefix")
                late(z)
                ref=np.ascontiguousarray(planned,dtype=np.float64)
                need(ref.shape==(460,) and check(ref.ctypes.data_as(check.argtypes[0]),len(ref))==0,"bad reference")
            enter.trip=trip
            yield enter,build


def controls():
    doc=json.loads((EVIDENCE/"opening.json").read_text())
    entries=doc.pop("episodes")
    doc.pop("build")
    need(doc==m.source(),"stale start")
    logs=[sig for e in entries for sig in e["signals"]]
    with (EVIDENCE/"opening.csv").open() as stream:
        return {(int(z["i"]),int(z["sign"]),int(z["refine"]),float(z["scale"])):(z,d)
          for z,d in zip(csv.DictReader(stream),logs,strict=True)
          if int(z["seed"])==m.SEED and z["cpu"]=="arm" and z["method"]=="wave"}


def setup(i,grid):
    x,w,p,z,n=r.fixture(i,m.SEED,grid)
    use=list(r.f.INPUT).index("repeat")
    need(np.all(x[n-LEAD:n,0]==4.) and np.all(x[n-LEAD:n,use]==0.),"unsuitable preload")
    x[n-LEAD:n,use]=1.
    return x,w,p,z,n


def permission(prefix,tail,mean):
    # Render a separate reference before the simulated motion begins.
    a=(np.arange(400)+.5)*np.pi/200.
    mod=mean[0]*np.sin(a)+mean[1]*np.cos(a)
    return np.r_[prefix,np.clip(mod+tail[:400],-.035,.035)]


def series(i,grid,enter,mean,prior):
    bench=setup(i,grid)
    prefix=np.zeros(LEAD)
    tail=np.zeros(m.SPAN)
    record=[]
    def pair(k,noise,scale=1.,compare=False):
        responses=[]
        conditions=[]
        for sign in (1,-1):
            enter(sign*prefix,sign*tail,sign*permission(prefix,tail,mean))
            y,n,event=r.execute(bench,scale,sign,sign*mean,2,seed=noise)
            need(enter.trip()<0,"unexpected intervention")
            start=n-LEAD
            need(np.array_equal(y.adjustment[start:n],sign*prefix) and not np.any(y.adjustment[:start]),
                 "wrong preparation interval")
            need(m.witness(sign,mean,tail,y.adjustment[n:])[0]<0,"opening guard")
            prior_hash=data_hash(y[:start].tobytes())
            history=data_hash(y.tobytes())
            channels=dict(series=history,before=prior_hash,early=data_hash(prefix.tobytes()),
                          regular=data_hash(tail.tobytes()))
            if compare:need(history==prior[i,sign,grid,scale][1]["history"],"uncorrected wave differs")
            # The object still expects the original 4 N in the extra interval.
            pre=(y.actual[start:n]-4.)/GF
            err=(y.actual[start:n+400]-y.request[start:n+400])/GF
            signed=r.assess(y,n,event,sign,3,"continue",sign*mean)
            active=(signed["first_pass"] and max(abs(pre))<=.25 and rms(err)<=.25)
            row=dict(i=i,refine=grid,seed=m.SEED,sign=sign,round=k,scale=scale,
                     before_peak_gf=max(abs(pre)),before_rms_gf=rms(pre),combined_gf=rms(err),
                     prefix_gf=max(abs(prefix))/GF,prepared=int(active),
                     first_gf=signed["first_gf"],first_pass=signed["first_pass"],
                     first_peak_gf=signed["first_peak_gf"],late_gf=signed["actual_rms_gf"],
                     reached=signed["reached"],entire=signed["entire"],balance_nJ=signed["balance_nJ"])
            record.append([rounded(row,10),channels])
            conditions.append(prior_hash)
            responses.append((y.request[start:],y.corrected[start:]))
        need(conditions[0]==conditions[1],"changed approach")
        return tuple(.5*(a-z) for a,z in zip(*responses,strict=True))
    factors=(1.,) if grid!=1 else (1.,.8,1.25)
    approach={}
    for factor in factors:
        pair(-1,m.REPLAY,factor,compare=True)
        approach[factor]=record[-1][1]["before"]
    for k in range(m.ROUNDS):
        u,v=pair(k,328903+k*1379)
        a=m.revise(np.r_[prefix,np.zeros(m.SPAN-LEAD)],u,v)
        prefix=a[:LEAD]
        tail=m.revise(tail,u[LEAD:],v[LEAD:])
    for scale in factors:
        pair(m.ROUNDS,m.REPLAY,scale)
        need(record[-1][1]["before"]==approach[scale],"preview changed earlier force at "+str(scale))
    # Deliberately damage the plan during the permitted prefix.
    signal=bench[0].copy()
    index=bench[-1]-LEAD+25
    signal[index,0]+=.00005
    enter(prefix,tail,permission(prefix,tail,mean))
    z,n,_=r.execute((signal,*bench[1:]),1.,1,mean,2,seed=m.REPLAY)
    need(z.repeat_block[index] and not np.any(z.adjustment[index:]),"preview survived mismatch")
    # Corrupt the stored sign after the preview. If the observer has
    # a good reference, it vetoes the addition before control.apply.
    attacks=[]
    histories=[]
    for shared in (True,False):
        sign=-1 if shared else 1
        enter(prefix,-tail,permission(prefix,sign*tail,sign*mean))
        bad,j,_=r.execute(bench,1.,1,-mean,2,seed=m.REPLAY)
        trip=enter.trip()
        histories.append(data_hash(bad[:j].tobytes()))
        err=(bad.actual[j:j+400]-bad.request[j:j+400])/GF
        need(max(abs(r.f.balance(bad)))<1.e-6,"bad energy in challenge")
        if shared:need(trip==-1 and not np.any(bad.repeat_block[j:]),"unexpected agreement trip")
        else:need(trip==LEAD and not np.any(bad.adjustment[j:]) and bad.repeat_block[j],"late veto")
        attacks.append(dict(shared=shared,trip=trip,rms_gf=rms(err),peak_gf=float(max(abs(err))),
                    addition_gf=float(max(abs(bad.adjustment[j:]))/GF),series=data_hash(bad.tobytes())))
    need(len(set(histories))==1,"sign fault changed earlier motion")
    return dict(i=i,grid=grid,items=record,denied=int(index-n),invalid=data_hash(z.tobytes()),
                attacks=attacks,approach=histories[0])


def source():
    return dict(method=digest(Path(__file__)),base=m.source(),original=digest(EVIDENCE/"opening.json"),
                lead=LEAD,seed=m.SEED)


def main(record=False,resume=False,only=None):
    controls0=controls()
    _,mean=m.originals()
    spec=source()
    root=OUT/"preview_motion"/data_hash(canonical(spec).encode())[:20]
    root.mkdir(exist_ok=True,parents=True)
    rows=[]
    notes=[]
    with active() as (enter,build):
        for i,grid in [(k,1) for k in range(m.FRESH)]+[(0,4),(2,4)]:
            if only is not None and (only!=i or grid!=1):continue
            cache=root/f"{i}_{grid}.json"
            if resume and cache.exists():
                memo=json.loads(cache.read_text())
                result=memo["data"]
                need(memo["sha"]==data_hash(canonical(result).encode()),"invalid saved simulation")
            else:
                result=series(i,grid,enter,mean["arm"],controls0)
                cache.write_text(json.dumps(dict(data=result,sha=data_hash(canonical(result).encode())),
                                             allow_nan=False))
            items=result.pop("items")
            for row,log in items:rows.append(row)
            notes.append(result|dict(history=[log for row,log in items]))
            print(i,grid,*[(round(row["before_peak_gf"],3),round(row["first_gf"],3),
                   row["prepared"]) for row,_ in items if row["round"]==m.ROUNDS and row["scale"]==1.],flush=True)
    if only is None:
        need(len(notes)==14 and spec==source(),"incomplete test")
        save(EVIDENCE/"preview.csv",tab(rows),record)
        save(EVIDENCE/"preview.json",canonical(spec|dict(build=build,results=notes)),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--resume",action="store_true")
    p.add_argument("--only",type=int)
    main(**vars(p.parse_args()))
