"""Which installed group meets a common effort at both push and return?"""
import argparse
import functools
from dataclasses import dataclass,asdict,astuple
from itertools import product
from . import hub_trials as jt
from .hub_trials import h,check,p,f,np,d,r,DT,receipt,replace,Source,EVIDENCE,lt
from ..controller import effort_profile as plan,grants

INPUTS=[*jt.INPUTS,jt.__file__,__file__,plan.__file__,grants.__file__,'docs/rev-e/QUARTET-TEST.md',
          EVIDENCE/'hub.json']
AIMS=(31.5,38.4)
SPEEDS=(20.,24.)
RATIOS=(8,10,12)
BLENDS=(-1.,.25)
SOURCE=Source(resistance=.005,brake=1.)
FIRST=EVIDENCE/'quartet.json'


@dataclass(frozen=True)
class Aim:
    speed:float
    effort:float
    ratio:int
    mix:float


@dataclass(frozen=True)
class Group:
    index:int
    lot:str
    config:Aim
    case:str='near'
    supply:Source=SOURCE
    lead:str='short'
    drift:str='typ'
    factor:float=1.
    slices:int=100
    count:int=4
    slope:int=8


def jobs():
    for job in product(SPEEDS,AIMS,RATIOS,BLENDS):
        target=Aim(*job)
        for i in (10130,10134):
            yield Group(i,'selection',target)
            yield Group(i,'selection',target,'typical',lead='base')
            yield Group(i,'selection',target,'marginal',lead='base',
                        supply=replace(SOURCE,resistance=.010))


@functools.lru_cache(maxsize=64)
def start(lot,i,gear,speed):
    return f.prepare(lot,i,'M83',gear,speed,hold=.005,early=.003,down=.03,end=.003,
                             plateau=.010,fast=.035)


def bench(job):
    aim=job.config
    group=[];meters=[];bad=False
    for j in range(4):
        speed,effort,gear,mix=astuple(aim)
        x,z,v,parts=start(job.lot,job.index+j,gear,speed)
        cmd=v.copy()
        z=replace(z,shape=7 if mix>=0. else 1)
        # The host uses only the estimated constant and known gearing.
        axis=plan.Joint(gear,float(x.d.m.K),z.shape,60000)
        permission=bool(x.d.accepted)
        bound=d.l.limit(x,z,40.)/gear
        mode=grants.room_mA(60000,z.shape)
        try:
            for name,value in (('hold',19.2),('push',effort),('brake',-19.2)):
                a,b=parts[name]
                cmd[a:b,3]=.001*axis.request(value)
            fits=True
        except ValueError:
            fits=False;bad=True
        meters.append(dict(device=x.index,ratio=gear,K=x.d.m.K,admit=int(permission),
                  cap_speed=bound,speed_ok=int(bound>=speed),fits=int(fits),grant=mode*.001,
                  demand=effort/(gear*x.d.m.K),request=cmd[parts['push'][0],3]if fits else ''))
        if fits:
            lead=h.PART.profile(job.lead,job.drift,z.gear,n=job.count)
            lead=replace(lead,alarm=0,high=76.,low=7.,cap=lead.cap*job.factor)
            group.append((x,z,r.apply(cmd,job.slope),lead,mix))
    return []if bad else group,meters,parts


def response(result,stats,aim,timing):
    stop,master,log,t,v,devices=result
    values=[]
    n=len(log['end'])
    for j,meta in enumerate(stats):
        for name,target in (('push',aim.effort),('brake',-19.2)):
            a,b=timing[name]
            use=slice(a+40,b)
            if n<b:continue
            tm=v['torque'][j,use]*aim.ratio
            amps=v['q'][j,use]
            data=dict(mean=np.mean(tm),variation=np.std(tm)/abs(target),
                   error=abs(np.mean(tm)/target-1.),swing=np.ptp(tm),peak=max(v['peak'][j,use]),
                   q=np.mean(amps),cap=np.sqrt(np.mean(t['ripple2'][j,use])/DT),
                   bus=np.mean(t['source'][j,use])/DT)
            meta.update({name+'_'+k:w for k,w in data.items()})
        if not stop:
            values.append(max(meta['push_error'],meta['brake_error']))
    return {}if stop else dict(mean_error=max(values),
          spread=max(max(t['push_variation'],t['brake_variation'])for t in stats),
          push_error=max(t['push_error']for t in stats),
          push_min=min(t['push_mean']for t in stats),brake_max=max(t['brake_mean']for t in stats),
          torque_swing=max(t['push_swing']for t in stats),
          ac=max(t['push_cap']for t in stats),
          ripple_full=max(np.sqrt(np.sum(t['ripple2'],axis=1)/(n*DT))))


def one(pair):
    i,job=pair
    ports,stats,parts=bench(job)
    for r0 in stats:r0.update(id=i)
    eligible=int(all(t['admit']and t['speed_ok']for t in stats))
    cfg=job.config
    row=dict(id=i,device=job.index,lot=job.lot,**asdict(cfg),route=job.case,
        lead=job.lead,drift=job.drift,factor=job.factor,slices=job.slices,tins=job.count,
        change=job.slope,**{'src_'+k:v for k,v in asdict(job.supply).items()},
        eligible=eligible,fits=int(bool(ports)),physical=0,service=0,effort_ok=0,passed=0)
    if not ports:return dict(row,code='',minimum='',maximum=''),stats,[]
    record=h.evaluate(job.supply,ports,job.slices)
    key=jt.Task(job.index,job.lot,'M','four','bank',job.lead,job.drift,
              job.supply.resistance,job.slices,cfg.speed)
    result,_,samples=jt.assess(i,key,ports,parts,job.supply,record)
    names=('code','minimum','maximum','branch_amps','source_max','dump_max','phase','wire',
           'physical','service','highest','coupling_J','positive','negative',
           'copper','dump','forward','backward','returned','negative_shaft','local','first_low',
           'first_high','first_limit')
    row.update({k:result[k] for k in names})
    row.update(response(record,stats,cfg,parts))
    if not row['code']:row.update(effort_ok=int(row['mean_error']<=.05))
    row.update(passed=int(eligible and row['physical']and row['service']and row['effort_ok']))
    return row,stats,samples


def rank(data):
    results=[]
    selected={}
    for speed,effort in product(SPEEDS,AIMS):
        candidates=[]
        for ratio,blend in product(RATIOS,BLENDS):
            items=[q for q in data if (q['speed'],q['effort'],q['ratio'],q['mix'])==
                     (speed,effort,ratio,blend)]
            check(len(items)==6,'selection group')
            complete=[q for q in items if q['fits']and not q['code']]
            def worst(key,fn=max):
                return float(fn(t[key]for t in complete))if complete else ''
            total=sum(t['passed']for t in items)
            score=dict(speed=speed,effort=effort,ratio=ratio,mix=blend,
                       passed=total,eligible=sum(i['eligible']for i in items),
                       fits=sum(i['fits']for i in items),completed=len(complete),
                       physical=sum(i['physical']for i in items),
                       service=sum(i['service']for i in items),error=worst('mean_error'),
                       variation=worst('spread'),low=worst('minimum',min),high=worst('maximum'),
                       peak=worst('phase'),input=worst('source_max'),sink=worst('dump_max'),
                       rate=worst('highest'),cable=worst('branch_amps'))
            candidates.append(score)
        def order(row):
            spread=row['variation']if row['variation']!='' else 1.e6
            return -row['passed'],row['ratio'],spread,row['mix']
        choice=min(candidates,key=order)
        selected[str(speed)+'/'+str(effort)]=dict(**choice,diagnostic=choice['passed']<6)
        for q in candidates:results.append(dict(**q,picked=int(q is choice)))
    return results,selected


def run(workers=1,record=False):
    check(1<=workers<=4,'processes')
    compiler=h.library()
    h.connect()
    data,details,_=jt.series(one,jobs(),workers)
    groups,best=rank(data)
    print(best)
    files=p.cc.write('quartet',[('groups',lt.columns(data),False),('drives',lt.columns(details),True),
                        ('rank',groups,False)],record)
    receipt('quartet',INPUTS,dict(compiler=compiler,choices=best),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
