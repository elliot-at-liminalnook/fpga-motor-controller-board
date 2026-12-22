"""Select a delayed optical check for an unchanging primary word."""
import argparse
import ctypes as ct
from dataclasses import replace
from itertools import product
from types import SimpleNamespace
import numpy as np
from . import disagree as d,coast_compare as cc
from .disagree import c
from .compile import build
from .records import check,receipt,EVIDENCE

CPP='reve/lab/plausible.c'
INPUTS=[*d.INPUTS,'docs/rev-e/MOTION-WATCH-TEST.md',__file__,CPP,
        'reve/controller/plausible.h',EVIDENCE/'tail.json']
RULES=list(product([0,4,16,32],[1,2,3,4,5,6],[0,6,9,12,15,18,24,31]))
IDS=range(5720,5736)
SCENES=[
 ('fast','positive','plain',None),('back','negative','plain',None),
 ('slow','positive','plain',1.65),('slow_reverse','negative','plain',1.65),
 ('slower','positive','plain',.74),('creeping','creep','plain',None),
 ('very_slow','positive','plain',.08),('still','rest','plain',None),
 ('reverse','reverse','plain',None),('collision','collision','plain',None),
 ('vibration','vibrate','plain',None),('swing','reverse','plain',13.),
 ('vslow','vibrate','plain',2.),('quantized','positive','silent',1.65),
 ('quiet','creep','silent',None),('delay','positive','lag',None),
 ('shock','collision','lag',None),('xover','reverse','lag',None),
 ('delayed','positive','lag',2.6),('repeat','negative','locked',None),
 ('drifting','reverse','drift',None),('colored','positive','colored',2.6),
 ('uncertain','positive','noisy',2.),('start','reverse','trigger',11.)]


def library():
    return build('plausible',[CPP],c=True,shared=True)


def connect(path):
    fn=ct.CDLL(str(path)).first_motion
    x=np.ctypeslib.ndpointer(dtype=np.uint16,flags=('C_CONTIGUOUS','ALIGNED'))
    y=np.ctypeslib.ndpointer(dtype=np.int32,flags=('C_CONTIGUOUS','ALIGNED'))
    fn.argtypes=[ct.c_int,x,ct.c_int,x,y]
    fn.restype=ct.c_int
    return fn


def evaluate(fn,rules,primary,second):
    check(len(primary)==len(second) and len(primary)>0 and len(rules),'measurements')
    s=np.column_stack((primary,second)).astype(np.uint16,order='C')
    rules=np.ascontiguousarray(rules,dtype=np.uint16)
    check(s.shape==(len(primary),2) and rules.shape==(len(rules),3),'witness shape')
    out=np.empty(len(rules),np.int32)
    check(fn(len(s),s,len(rules),rules,out)==0,'motion check')
    return out


def main_angle(name,data):
    p=data['data']
    wide=p.astype(np.uint16)
    if name=='core':return ((wide[:,0]*256+wide[:,1]) & 16383)<<2
    value=wide[:,0]+(wide[:,1]<<8)
    if name=='OA':return (value&4095)<<4
    if name in ('poll','light'):return (value&16383)<<2
    raise ValueError('reader')


def signals(x,length):
    w=x.stream
    word=main_angle(x.b.reader,w[x.b.warm:])
    opt=d.pos.sense(x,length)
    return np.repeat(word,3)[:length],opt


def sensor(lot,i,motor,entry):
    label,case,stress,speed=entry
    reader=c.s.USERS[(i+list(c.DUTY).index(motor))%len(c.s.USERS)]
    dev=c.p.setup(motor,reader,'local',lot,i)
    if stress=='silent':dev=replace(dev,sensor=replace(dev.sensor,sigma=0.))
    spec=c.Spec(motor=motor,reader=reader,n=1440 if case=='collision' else 800,
                v=speed,case=case)
    motion=c.p.rng(lot,i,'mechanics',39179+list(c.DUTY).index(motor))
    b=replace(spec,initial=motion.uniform(-np.pi,np.pi),phase=motion.uniform(-np.pi,np.pi))
    fit=SimpleNamespace(plant=dev)
    r=c.s.observations(fit,lot,i,case,stress,b.angle,b.n+b.warm,b.initial,
                         b.age,.5+(b.age-c.s.AGE),b.phase)
    x=SimpleNamespace(d=fit,lot=lot,index=i,b=b,stream=r.events)
    absolute,opt=signals(x,b.n*3)
    shift=c.p.SENSORS[reader][1]
    check(np.array_equal(absolute[::3],(dev.sensor.raw(r.raw[b.warm:])<<(16-shift))&65535),
          'position code')
    at=3*(882 if case=='collision' else 400)
    return label,reader,absolute,opt,at


def sweep(fn,rules,lot,ids,scenes=SCENES):
    specs=np.array(rules,dtype=np.uint16)
    cases=[]
    scored=[]
    for i,k,scene in product(ids,c.DUTY,scenes):
        label,reader,primary,opt,at=sensor(lot,i,k,scene)
        read=opt.counts
        frozen=primary.copy()
        frozen[at:]=primary[at-1]
        healthy=evaluate(fn,specs,primary,read)
        lost=evaluate(fn,specs,frozen,read)
        after=read[at:]-read[at]
        moving=label!='still'
        cases.append(dict(index=i,motor=k,task=label,reader=reader,start=at,
            moving=int(moving),future=len(read)-at,
            variation=int(np.ptp(after)),invalid=int(opt.rate_hz>100000 or opt.acceleration>250000)))
        scored.append(np.stack([healthy,lost]))
    return cases,np.stack(scored)


def group(cases,results,rules):
    start=np.array([r['start'] for r in cases])
    moving=np.array([r['moving'] for r in cases],bool)
    window=np.array([r['future'] for r in cases])
    rows=[]
    for i,(band,steps,delay) in enumerate(rules):
        clean,stale=results[:,:,i].T
        hit=(stale>=start)
        lag=np.where(hit,stale-start+1,window)[moving]
        rows.append(dict(band=band,steps=steps,wait=delay,clean=len(cases),false=int(sum(clean>=0)),
             injected=int(moving.sum()),miss=int(sum(moving&~hit)),
             p95_us=np.percentile(lag,95)*1.e6/60000,mean_us=lag.mean()*1.e6/60000,
             p50_us=np.median(lag)*1.e6/60000))
    return rows


def run(record=False):
    binary,info=library()
    cases,scored=sweep(connect(binary),RULES,'selection',IDS)
    rows=group(cases,scored,RULES)
    survivors=[r for r in rows if r['false']==0]
    check(survivors,'no usable candidates')
    best=min(survivors,key=lambda r:(r['miss'],r['p95_us'],r['mean_us'],r['band'],r['wait'],r['steps']))
    i=rows.index(best)
    decisions=[dict(**k,clean=int(v[0,i]),freeze=int(v[1,i])) for k,v in zip(cases,scored,strict=True)]
    print(len(survivors),best,flush=True)
    files=cc.write('motion_watch',[('choice',rows,False),('trial',decisions,True)],record)
    receipt('motion_watch',INPUTS,dict(build=info,ids=list(IDS),best=best,clean=len(survivors)),record,files)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    run(**vars(p.parse_args()))
