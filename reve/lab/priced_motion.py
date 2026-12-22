"""Move the priced input path and power-device alternatives through the same four-motor job."""
from functools import lru_cache,partial
from unittest.mock import patch
from dataclasses import dataclass
from . import quartet as q,forced as d,installed as price
from .quartet import f,jt,lt,h,p,product,replace,Source,DT,check,np,receipt,EVIDENCE,argparse

INPUTS=[*q.INPUTS,q.__file__,*d.INPUTS,d.__file__,price.__file__,__file__,
          'docs/rev-e/CATALOG-TEST.md',EVIDENCE/'installed.json',EVIDENCE/'forced.json',
          EVIDENCE/'quartet_fresh.json']
STAGES={'G':'full','S':'silicon','I':'integrated'}
TICKS=100


@dataclass(frozen=True)
class Choice:
    name:str
    common:float=.005
    cable:str='base'
    reserve:int=4
    inductance:float=1.
    aged:int=0
    mix:float=.25
    effort:float=38.4
    drift:str='typ'
    slices:int=TICKS
    speed:float=24.
    ratio:int=10
    brake:float=1.
    delay:float=2.e-6


CHANGES=(Choice('base'),Choice('shared',.010),Choice('close',.010,'short'),
        Choice('thin',inductance=.55),Choice('five',.010,reserve=5),
        Choice('used',aged=1),Choice('less',.010,effort=31.5),
        Choice('even',.010,mix=.50))
TRAIN=range(11600,11616,4)


def cases():
    for i in TRAIN:
        yield i,'selection','G',Choice('old',.010)
        for k in STAGES:
            for trial in CHANGES:yield i,'selection',k,trial
            if i==TRAIN[0]:
                for trial in CHANGES[:2]:yield i,'selection',k,replace(trial,slices=400)


@lru_cache(maxsize=96)
def start(stage,factor,lot,i,gear,speed):
    return f.prepare(lot,i,'M83',gear,speed,hold=.005,early=.003,down=.03,end=.003,
                     plateau=.010,fast=.035,stage=stage,factor_L=factor)


def batch(index,lot,stage,v):
    plan=q.Aim(v.speed,v.effort,v.ratio,v.mix)
    source=Source(resistance=v.common,brake=v.brake,delay=v.delay)
    job=q.Group(index,lot,plan,v.name,source,v.cable,v.drift,1.,v.slices,v.reserve)
    with patch.object(q,'start',partial(start,stage,v.inductance)):
        prepared,readings,parts=q.bench(job)
    ports=[]
    for x,z,u,lead,mix in prepared:
        check(z.stage==stage and x.b.Lgain==v.inductance,'stage or winding change lost')
        if v.name!='old':
            c,r=(.7,2.) if v.aged else (1.,1.)
            net=d.s.equipment('ZU'+str(v.reserve),v.cable,v.drift,v.ratio,c,r)
            lead=replace(net,high=76.,low=7.,alarm=0)
        ports.append((x,z,u,lead,mix))
    return job,ports,readings,parts


def trial(entry):
    number,(index,lot,stage,case)=entry
    job,ports,readings,parts=batch(index,lot,stage,case)
    cutoff=d.balanced()['first']
    current=dict(id=number,stage=stage,lot=lot,device=index,**vars(case),
            eligible=int(all(y['admit'] and y['speed_ok']for y in readings)),fits=int(bool(ports)),
            comparison=int(stage!='I'),code='',passed=0,service=0,original=0,
            minimum='',maximum='',speed_limit=min(y['cap_speed']for y in readings))
    for t in readings:t.update(id=number)
    if not ports:return current,readings,[]
    lead=ports[0][3]
    current.update(cap=lead.cap,esr=lead.esr,branch_R=lead.R,branch_L=lead.L)
    record=h.evaluate(job.supply,ports,job.slices)
    keep=index==TRAIN[0] and case.name in ('base','shared')and case.slices==100
    key=jt.Task(job.index,lot,'M','four','bank',job.lead,job.drift,case.common,
                job.slices,case.speed,int(keep))
    result,_,scope=jt.assess(number,key,ports,parts,job.supply,record)
    names=('code','minimum','maximum','branch_amps','source_max','dump_max','phase','wire',
           'physical','service','highest','coupling_J','positive','negative','copper','dump',
           'forward','backward','returned','negative_shaft','local','first_low',
           'first_high','first_limit')
    current.update({k:result[k]for k in names})
    current.update(q.response(record,readings,job.config,parts))
    if not current['code']:
        code,master,log,tape,signal,_=record
        a,b=parts['push']
        view=slice(a+40,b)
        for j,v in enumerate(readings):
            v.update(clip=int(sum(signal['clips'][j])),phase=float(np.max(signal['peak'][j])),
                   lead_rms=np.sqrt(np.mean(tape['line2'][j,view])/DT),
                   link_min=np.min(tape['low'][j]),link_max=np.max(tape['high'][j]))
        consume=max(z['lead_rms']for z in readings)
        good=current['mean_error']<=.05
        base=bool(current['eligible']and current['physical']and current['service']and good)
        low=current['minimum']>=40.4
        line=current['branch_amps']<35.48
        peak=current['phase']<cutoff
        current.update(peak_rms=consume,low=int(low),cable_ok=int(line),phase_ok=int(peak),
            voltage_margin=current['minimum']-40.4,crest_margin=cutoff-current['phase'],
            effort_ok=int(good),original=int(base),passed=int(base and low and line and peak
              and consume<=30.),actual_work=sum(signal['shaft'][:,view].mean(axis=1)),
              source_W=np.mean(log['source'][view])*job.supply.voc)
    return current,readings,scope


def compare(data):
    tested=[]
    for v in data:
        if v['slices']==TICKS:continue
        parent,=[t for t in data if t['slices']==TICKS and
                 all(t[k]==v[k]for k in ('name','device','stage','lot'))]
        cols=('minimum','maximum','source_max','phase','branch_amps')
        delta={name:abs(parent[name]-v[name])if v['fits'] else '' for name in cols}
        agreement=all(parent[k]==v[k]for k in ('passed','original','code','fits'))
        small=all(delta[name]<(.1 if name in cols[:2] else 1.)for name in cols)if v['fits'] else ''
        tested.append(dict(id=v['id'],base=parent['id'],same=int(agreement),
                  stable=int(small)if small!=''else '',**delta))
    return tested


def evaluate(items,record,workers,title,files):
    check(1<=workers<=4,'resources')
    tool=h.library()
    h.connect()
    groups,axes,waves=jt.series(trial,items,workers)
    entries=[('groups',lt.columns(groups),False),('members',lt.columns(axes),True),
             ('repeat',compare(groups),False)]
    if waves:entries.append(('traces',waves,True))
    output=p.cc.write(title,entries,record)
    receipt(title,files,dict(tool=tool,trials=len(groups),motors=len(axes),
            steps=len(waves),bound=d.balanced()),record,output)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--workers',type=int,default=1)
    args=parser.parse_args()
    evaluate(cases(),args.record,args.workers,'priced_motion',INPUTS)
