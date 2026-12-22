"""Fresh-frame and counter alignment study. Preserve the original monitor separately."""
from itertools import product
import argparse
import ctypes as ct
import numpy as np
from . import neighbors as n
from .neighbors import u,w,p,cc,check,EVIDENCE,receipt
from . import monitor_wire as mon

CPP='reve/lab/fresh.c'
INPUTS=[*n.INPUTS,n.__file__,CPP,'reve/controller/fresh.h',__file__,
        'docs/rev-e/ALIGNMENT-TEST.md',EVIDENCE/'neighbors.json',EVIDENCE/'union_drive.json']
HOLD=range(6200,6264)
RUN=range(6300,6308)


def policy(reader):
    model=p.c.p.SENSORS[reader]
    step=1<<(16-model[1])
    transport=p.c.s.INTERFACES[reader][1]
    offset=(p.c.s.AGE-.5)*50+transport+model[4]+model[5]*.5
    ticks=round((offset-.5*1.e6/60000.-1.2)*.06)
    return step,ticks,4 if reader=='poll' else 3


def library():
    return p.build('fresh',[CPP],c=True,shared=True)


def connect(path):
    fn=ct.CDLL(str(path)).fresh
    x=np.ctypeslib.ndpointer(dtype=np.uint16,flags=('C_CONTIGUOUS','ALIGNED'))
    y=np.ctypeslib.ndpointer(dtype=np.int32,flags=('C_CONTIGUOUS','ALIGNED'))
    a=ct.c_uint
    fn.argtypes=[a,x,a,a,a,y,a,a,a]
    fn.restype=ct.c_int
    return fn


def onset(fn,reader,raw,counts,correct=True,fault=0xffffffff,trap=0):
    step,age,words=policy(reader)
    x=np.column_stack((raw,counts)).astype(np.uint16,order='C')
    check(x.shape==(len(raw),2) and len(x)>0,'monitor layout')
    out=np.empty(2,np.int32)
    check(fn(len(x),x,step,age if correct else 0,words,out,
             65507,fault,trap)==0,'sample phase')
    return tuple(map(int,out))


def optical(fn,lot,i,motor,scene):
    name,reader,angle,opt,at=p.sensor(lot,i,motor,scene)
    bits=p.c.p.SENSORS[reader][1]
    disk=opt.counts
    hdr=dict(index=i,motor=motor,task=name,reader=reader,at=at,
           moving=int(name not in ('still','rest_trigger')),future=len(angle)-at,
           span=int(np.ptp(disk[at:])),invalid=int(opt.rate_hz>100000 or opt.acceleration>250000))
    signals=n.variations(at,bits,angle,disk)
    for mode in (False,True):
        data={k:onset(fn,reader,a,b,mode)[0] for k,(a,b) in signals.items()}
        yield dict(rule=int(mode),**hdr,**data)


def lab(record=False):
    exe,info=library()
    fn=connect(exe)
    old=[]
    for i,k,entry in ((5912,'D63',w.ADDED[3]),(6149,'D50',w.p.SCENES[-3]),(6152,'MJ',w.p.SCENES[-3])):
        check('colored' in entry[0],'incorrect previous case')
        old.extend(optical(fn,'challenge' if i==5912 else 'confirmation',i,k,entry))
    results=[z for i,k,scene in product(HOLD,p.c.DUTY,p.SCENES+w.ADDED)
             for z in optical(fn,'confirmation',i,k,scene)]
    totals=list(w.report(results,['rule']))
    for row in totals:
        row['three_miss']=sum(t['rule']==row['rule'] and t['moving'] and
                             t['three']<t['at'] for t in results)
        print(row,flush=True)
    files=cc.write('align',[('counterexamples',old,False),('readers',results,True),
               ('modes',totals,False),('tasks',list(w.report(results,['rule','task'])),False)],record)
    receipt('align',INPUTS,dict(executable=info,count=len(results),
                 settings={k:policy(k) for k in p.c.s.USERS}),record,files)


TAIL=[(5510,'BW','moving_stale'),(6005,'MAD','low_stale'),
      (6007,'M83','low_stale'),(6007,'MAD','forward')]


def score(t,fn,detail):
    hist=t.log
    start=t.at
    length=hist['inputs']
    sensor=t.row.nominal
    word,disk=p.signals(sensor,length)
    if t.episode=='moved':disk=p.d.pos.sense(sensor,length,'moved')
    counts=disk.counts.copy()
    if t.episode in ('lost_optical','shared_angle'):counts[start:]=counts[start-1]
    when,code=onset(fn,hist['reader'],word,counts)
    plain,why=onset(fn,hist['reader'],word,counts,False)
    features=mon.a.features(t.signals,t.row.inputs[:,:,:3])
    alarms=mon.a.flags(features,mon.PROFILE)
    before=p.d.first(alarms!=0)
    action=t.row.pulses['torque'].ravel()[:length]
    datum=(hist['index'],hist['motor'],hist['episode'])
    if datum in TAIL or 0<=hist['first_bad']<=before or (hist['event']=='-' and when!=-1):
        origin=start if hist['event']!='-' else max(before,0)
        for k in range(max(0,origin-54),min(origin+90,length)):
            detail.append(dict(index=datum[0],motor=datum[1],case=datum[2],k=k,relative=k-origin,
                 raw=word[k],count=counts[k],main=t.signals.angle[k],estimate=t.signals.optical[k],
                 flags=alarms[k],torque=action[k],pulse_peak=t.row.pulses['peak'].ravel()[k],
                 **{key:features[key][k] for key in ['travel12','travel48','absolute','jump','coincidence']}))
    item=dict(**hist,prior=before,cause=int(alarms[before]) if before>=0 else 0,unaligned=plain,
              early_reason=why,aligned=when,aligned_cause=code)
    for key,time in [('base',before),('raw',u.earlier(before,plain)),('aged',u.earlier(before,when))]:
        stop=p.d.shadow(t,time+1 if time!=-1 else -1)
        end=length if stop['cut']<0 else stop['cut']
        item[key+'_exposure_us']=(max(end-start,0)/.06 if t.event!='-' else '')
        item[key+'_action_mNms']=(np.sum(abs(action[start:end]))/60 if t.event!='-' else '')
        for k in ('hidden','unsafe','false','seen'):item[key+'_'+k]=stop[k]
    return item


def drive(workers=1,record=False):
    exe,info=library()
    fn=connect(exe)
    def cases(tests):
        result=[]
        for test in tests:
            lines=[]
            result.append((score(test,fn,lines),lines))
        return result
    def select(tests):
        return cases(t for t in tests if (t.log['index'],t.log['motor'],t.episode) in TAIL)
    prior,old=p.d.experiments('confirmation',[5510,6005,6007],select,workers,
              extra=True,only=('moving_stale','forward','low_stale'))
    check(len(prior)==len(TAIL),'lost old examples')
    data,run=p.d.experiments('confirmation',RUN,cases,workers,extra=True)
    events=[t for t,z in data]
    detail=[t for _,lines in [*prior,*data] for t in lines]
    totals=[]
    for name,group in cc.group(events,['episode']):
        row=dict(**name,cases=len(group),invalid=sum(t['exceeds_disk'] for t in group),
                 hazards=sum(t['event']!='-' and t['first_bad']>=0 for t in group))
        for key in ('base','raw','aged'):
            for item in ('hidden','unsafe','false','seen'):
                row[key+'_'+item]=sum(t[key+'_'+item] for t in group)
            for item in ('exposure_us','action_mNms'):
                col=key+'_'+item
                row[col+'_max']=max(t[col] for t in group)
        totals.append(row)
    print('misses',[(k,sum(t[k+'_unsafe'] for t in events)) for k in ('base','raw','aged')])
    files=cc.write('align',[('drive',events,True),('events',totals,False),
             ('exposed',[v for v,_ in prior],False),('pulses',detail,True)],record)
    receipt('align_drive',[*INPUTS,*mon.INPUTS,mon.__file__,EVIDENCE/'align.json'],
            dict(build=info,count=len(events),original=old,simulation=run),record,files)


if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('--record',action='store_true')
    q.add_argument('--workers',type=int,default=1)
    q.add_argument('--drive',action='store_true')
    opts=q.parse_args()
    if opts.drive:drive(opts.workers,opts.record)
    else:lab(opts.record)
