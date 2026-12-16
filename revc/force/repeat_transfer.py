"""Can a stored correction help on the first cycle of a new scheduled grip?"""
from dataclasses import replace
from pathlib import Path
import argparse
import json
import numpy as np

from ..baseline import save,tab
from ..held import need,digest,canonical,data_hash
from . import EVIDENCE,GF,common_command as c,repeat_build as build
from .reference import rounded,rms

h=c.h
f=c.finger
T=c.TASK
COUNT=T.window.stop
DURATION=T.period
SEED=8104573
TRAIN=12
TEST=16


def fit(y,start):
    # The controller can remember its own correction without observing
    # true pressure. Project the last four learned periods onto two terms.
    read=y.adjustment[start:][T.window]
    phase=T.phase(np.arange(T.window.start,T.window.stop))
    design=np.column_stack([np.sin(phase),np.cos(phase)])
    factors,_,rank,_=np.linalg.lstsq(design,read,rcond=None)
    need(rank==2 and np.isfinite(factors).all(),"missing prior correction")
    return limit(factors)


def limit(pair):
    v=np.linalg.norm(pair)
    return np.asarray(pair)*min(1.,.034999/v) if v else np.zeros(2)


def fixture(i,seed,refine=1):
    model=replace(h.LIGHT,refine=refine)
    rig=h.bench(i,T,seed=seed,adjust=model.apply(i,seed,T))
    c.agitation.EXTRA.apply(rig,T)
    x,w,p,z,meta=rig
    policy=p.copy()
    data=x.copy()
    start=meta["first"]
    h.LEARN.law(T)(policy,data,start,T.draw(COUNT))
    return data,w,policy,z,start


def execute(rig,scale,sign,initial=(0.,0.),mode=0,sequence="continue",seed=0):
    data,world,policy,lookup,start=rig
    stimulus=data.copy()
    w=world.copy()
    w.update(seed=(float(world.get("seed",f.WORLD["seed"]))+seed) % 2**32,pad=world["pad"]*scale)
    request=sign*T.draw(COUNT)
    event=12000
    if sequence in ("flat","expire","half","shift","invalid","resume"):
        if sequence=="half":event+=100
        if sequence=="shift":request[event:]*=-1.
        elif sequence=="resume":stimulus[start+event:start+event+100,list(f.INPUT).index("repeat")]=0.
        elif sequence=="invalid":request[event:event+10]+=.00005
        else:request[event:]=0.
    else:need(sequence=="continue","unknown motion")
    stimulus[start:,0]+=request
    expires=event if sequence=="expire" else COUNT
    fn=f.library()[0]
    need(fn.plan(*initial,sign,expires,mode)==0,"invalid stored phase")
    try:
        record=f.run(stimulus,w,policy,lookup)
    finally:
        fn.plan(0.,0.,0,0,0)
    need(np.array_equal(record.request,stimulus[:,0]),"unexpected command")
    return record,start,event


def first_disagreement(request,gate,direction):
    # Rebuild the planned sequence in 40 steps, then repeat the words.
    authorized=4.+direction*.020*np.repeat(np.sin(np.pi*np.arange(40)/20.),10)
    profile=np.tile(authorized,37)
    mismatch=np.flatnonzero(np.abs(profile-request)>1.e-8)
    return min(gate,int(mismatch[0]) if len(mismatch) else COUNT)


def assess(y,start,event,direction,mode,sequence,initial):
    u=y.request[start:]
    error=(y.actual[start:]-u)/GF
    indicated=(y.corrected[start:]-u)/GF
    trim=y.adjustment[start:]
    need(len(u)==COUNT and np.max(np.abs(trim))<=.0350000001 and
         np.max(np.abs(f.balance(y)))<1.e-6,"repeat limit or energy")
    pos=int(first_disagreement(u,event if sequence=="expire" else COUNT,direction))
    if sequence=="resume":pos=event
    if mode==2:
        if pos<COUNT:
            need(not np.any(trim[pos:]),"correction survived invalid plan")
        if pos==COUNT:
            initial_at_start=T.phase(np.arange(400))
            first=initial[0]*np.sin(initial_at_start)+initial[1]*np.cos(initial_at_start)
            if not np.any(y.repeat_block[start:start+400]):
                need(np.max(np.abs(first-trim[:400]))<1.e-10,"initial correction")
    blocked=np.flatnonzero(y.repeat_block[start:])
    bad=int(blocked[0]) if len(blocked) else COUNT
    if mode==2 and pos<COUNT:
        expected=event+100 if sequence=="resume" else pos
        need(bad<=expected,"no scheduled stop")
    travel=max(np.max(np.abs(y[k])) for k in ("x","carrier","finger"))
    reached=bool(travel<.008 and np.min(y.least[start:])>0. and np.max(y.peak)<4.4 and
                 not np.any(y.over) and not np.any(y.digital))
    per=np.sqrt(np.mean(error.reshape(-1,DURATION)**2,axis=1))
    index=np.flatnonzero(per>.25)
    settle=int(index[-1])+1 if len(index) else 0
    late=T.window
    window=slice(event,event+1000)
    return rounded(dict(actual_rms_gf=rms(error[late]),sensed_rms_gf=rms(indicated[late]),
        first_gf=per[0],first_indicated_gf=rms(indicated[:DURATION]),
        first_peak_gf=np.max(abs(error[:DURATION])),largest_gf=np.max(abs(error)),
        cycles_above=int(len(index)),settled_ms=settle*20 if settle<len(per) else None,
        first_pass=int(reached and bad>=DURATION and per[0]<=.25),
        late_pass=int(reached and bad==COUNT and rms(error[late])<=.25),
        entire=int(reached and bad==COUNT and not len(index)),reached=int(reached),
        permitted_correction_gf=np.max(abs(trim))/GF,phase_initial_gf=trim[0]/GF,
        at_event=event,at_difference=pos if pos<COUNT else -1,denied=bad if bad<COUNT else -1,
        tail_gf=rms(error[window]),tail_peak_gf=np.max(abs(error[window])),
        following_gf=rms(error[event+400:event+800]),residual_gf=np.max(abs(trim[event:]))/GF,
        peak_N=max(y.peak),stroke_mm=1000.*travel,heat_mJ=1000.*(y.heat[start+399]-y.heat[start-1]),
        balance_nJ=np.max(abs(f.balance(y)))*1.e9),10)


def train(cpu):
    # Recover only digital histories from the previous comparison.
    # Both processors have their own calibration and their own table.
    ref=json.loads((EVIDENCE/"common_command.json").read_text())
    old={row["name"]:row["signals"] for row in ref["series"]}
    panel=[]
    for k in range(TRAIN):
        rig=fixture(k,h.NEW)
        data={}
        for sign in (1,-1):
            y,start,_=execute(rig,1.,sign)
            rec=old[f"{cpu}_calibrated_{k}_1"]
            for column,name,factor in (("delivered","actual",GF),("requested","request",GF),
                  ("sensed","corrected",GF),("motor","q",1.)):
                need(data_hash((y[name][start:]/factor).tobytes())==rec[str(sign)+"_"+column],
                        "prior implementation changed "+column)
            data[sign]=fit(y,start)
        panel.append((data[1]-data[-1])*.5)
    return np.array(panel)


def exercise(cpu,mean,i,refine=1):
    rig=fixture(i,SEED,refine)
    signatures=[]
    learned=[]
    for sign in (1,-1):
        y,begin,_=execute(rig,1.,sign)
        signatures.append(data_hash(y.tobytes()))
        learned.append(sign*fit(y,begin))
    own=limit(np.mean(learned,axis=0))
    # Vary the simulated sensor stream after the practice attempt.
    # Keep actual controller calibration and all hardware parameters.
    error_seed=931733
    for pad in ((1.,) if refine!=1 else (1.,.8,1.25)):
        common=None
        for sign in (1,-1):
            for name,base in (("cold",np.zeros(2)),("group",mean),("own",own)):
                init=sign*base
                mode=0 if name=="cold" else 2
                y,start,event=execute(rig,pad,sign,init,mode,seed=error_seed)
                key=dict(cpu=cpu,i=i,refine=refine,compliance=pad,sign=sign,
                    initial=name,mode=mode,task="continue",sine=init[0],cosine=init[1])
                pre=data_hash(y[:start].tobytes())
                if common is None:common=pre
                need(pre==common,"stored correction changed preload")
                yield rounded(key,10)|assess(y,start,event,sign,mode,"continue",init),dict(
                        practice=signatures,prefix=pre,signals=data_hash(y.tobytes()))
    if refine!=1 or i not in (0,6,11,15):return
    for task in ("flat","half","shift","expire","invalid","resume"):
        original=None
        for mode in (1,2):
            y,start,event=execute(rig,1.,1,own,mode,task,seed=error_seed)
            a=assess(y,start,event,1,mode,task,own)
            boundary=start+a["at_difference"]
            prefix=data_hash(y[:boundary].tobytes())
            if original is None:original=prefix
            need(prefix==original,"plan gate changed a valid earlier command")
            key=dict(cpu=cpu,i=i,refine=refine,compliance=1.,sign=1,
                initial="own",mode=mode,task=task,sine=own[0],cosine=own[1])
            yield rounded(key,10)|a,dict(practice=signatures,prefix=prefix,signals=data_hash(y.tobytes()))


def source():
    return dict(method=digest(Path(__file__)),baseline=digest(EVIDENCE/"common_command.json"),
        header=digest(build.HEADER),builder=digest(Path(build.__file__)),
        reference={m.__name__:digest(Path(m.__file__)) for m in (c,h,c.agitation)},
        seed=SEED,held_out=TEST,previous=TRAIN)


def main(record=False):
    build_info={}
    logs=[]
    table=[]
    for cpu in c.JOINTS:
        with build.active(cpu) as (_,info):
            panel=train(cpu)
            mean=limit(np.mean(panel,axis=0))
            build_info[cpu]=dict(bench=info,training=panel.tolist(),mean=mean.tolist())
            for i in range(TEST):
                pairs=list(exercise(cpu,mean,i))
                if i in (0,6,11,15):pairs.extend(exercise(cpu,mean,i,4))
                for row,entry in pairs:
                    table.append(row)
                    logs.append(entry)
                print(cpu,i,len(table),flush=True)
    need(len(table)==2*(TEST*18+4*12+4*6),"missing transfer cases")
    save(EVIDENCE/"repeat_transfer.csv",tab(table),record)
    save(EVIDENCE/"repeat_transfer.json",canonical(source()|dict(build=build_info,signals=logs)),record)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    main(cli.parse_args().record)
