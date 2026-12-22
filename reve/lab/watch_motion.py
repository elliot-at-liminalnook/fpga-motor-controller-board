"""Challenge the frozen-code selection on new, noisy and correlated histories."""
import argparse
import json
import numpy as np
from . import plausible as p,coast_compare as cc
from .records import receipt,EVIDENCE

POLICY=EVIDENCE/'motion_watch.json'
INPUTS=[*p.INPUTS,p.__file__,POLICY,__file__]
HOLD=range(5800,5832)
ADDED=[
 ('xlag','reverse','lag',40.),('rest_trigger','rest','trigger',None),
 ('slow_noisy','positive','noisy',1.65),('slow_colored','positive','colored',1.65),
 ('very_quiet','positive','silent',.74),('drift_slow','creep','drift',None),
 ('vibe_delay','vibrate','lag',31.),('pole','vibrate','plain',6.)]


def rule():
    best=json.loads(POLICY.read_text())['results']['best']
    return tuple(best[k] for k in ['band','steps','wait'])


def round_trip(fn,ids,rules,lot='challenge'):
    table=np.array(rules,dtype=np.uint16)
    for i in ids:
        for motor in p.c.DUTY:
            for scene in p.SCENES+ADDED:
                name,reader,raw,opt,at=p.sensor(lot,i,motor,scene)
                count=opt.counts
                future=len(raw)-at
                active=name not in ('still','rest_trigger')
                metadata=dict(index=i,motor=motor,task=name,reader=reader,at=at,
                   moving=int(active),future=future,span=int(np.ptp(count[at:])),
                   invalid=int(opt.rate_hz>100000 or opt.acceleration>250000))
                frozen=raw.copy()
                frozen[at:]=raw[at-1]
                paired=count.copy()
                paired[at:]=count[at-1]
                adjacent=frozen.copy()
                step=1<<(16-p.c.p.SENSORS[reader][1])
                adjacent[at:]^=((np.arange(future)//3)%2*step).astype(np.uint16)
                false_edge=count.copy()
                false_edge[at:]+=2
                values=dict(healthy=(raw,count),freeze=(frozen,count),both=(frozen,paired),
                       jitter=(adjacent,count),disk=(raw,paired),edge=(raw,false_edge))
                outcomes={k:p.evaluate(fn,table,*v) for k,v in values.items()}
                for j in range(len(rules)):
                    yield dict(rule=j,**metadata,**{k:int(v[j]) for k,v in outcomes.items()})


def report(rows,keys):
    for code,items in cc.group(rows,keys):
        active=[r for r in items if r['moving']]
        stats={}
        for fault in ('freeze','both','jitter','disk','edge'):
            bad=[r for r in active if r[fault]<r['at']]
            delay=[(r[fault]+1-r['at'] if r[fault]>=r['at'] else r['future'])/60 for r in active]
            stats[fault+'_miss']=len(bad)
            stats[fault+'_p50_ms']=float(np.median(delay)) if delay else ''
            stats[fault+'_p95_ms']=float(np.percentile(delay,95)) if delay else ''
        yield dict(**code,all=len(items),active=len(active),false=sum(r['healthy']>=0 for r in items),
            early=sum(0<=r['freeze']<r['at'] for r in items),invalid=sum(r['invalid'] for r in items),
            **stats)


def run(record=False):
    binary,info=p.library()
    rows=list(round_trip(p.connect(binary),HOLD,[rule()]))
    groups=list(report(rows,['rule']))
    print(groups)
    tasks=list(report(rows,['rule','task']))
    files=cc.write('hold_motion',[('trial',rows,True),('groups',groups,False),('tasks',tasks,False)],record)
    receipt('hold_motion',INPUTS,dict(tool=info,count=len(rows),selection=rule()),record,files)


if __name__=='__main__':
    p_args=argparse.ArgumentParser(description=__doc__)
    p_args.add_argument('--record',action='store_true')
    run(**vars(p_args.parse_args()))
