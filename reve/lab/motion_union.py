"""The narrower code band alone can be defeated by a one-code alternation."""
import argparse
import numpy as np
from . import watch_motion as w,monitor_wire as mon
from .watch_motion import p,cc,receipt,EVIDENCE
from .records import check

PAIRS=[w.rule(),(16,3,18)]
HOLD=range(5900,5932)
RUN=range(6000,6008)
INPUTS=[*w.INPUTS,w.__file__,'docs/rev-e/REPEAT-TEST.md',EVIDENCE/'hold_motion.json',__file__]


def earlier(*args):
    return min((i for i in args if i>=0),default=-1)


def compare(record=False):
    program,info=p.library()
    fn=p.connect(program)
    results=list(w.round_trip(fn,HOLD,PAIRS))
    joined=[]
    for a,b in zip(results[::2],results[1::2],strict=True):
        check(a['rule']==0 and b['rule']==1 and a['index']==b['index'] and
              a['task']==b['task'] and a['motor']==b['motor'],'comparison mismatch')
        r=dict(a,rule=2)
        for k in ('healthy','freeze','both','jitter','disk','edge'):
            r[k]=earlier(a[k],b[k])
        joined.append(r)
    results+=joined
    totals=list(w.report(results,['rule']))
    print(totals)
    files=cc.write('union',[('hold',results,True),('total',totals,False),
               ('bytask',list(w.report(results,['rule','task'])),False)],record)
    receipt('union',INPUTS,dict(rows=len(results),info=info,policies=PAIRS),record,files)


def evaluate(t,fn):
    log=t.log
    start=t.at
    n=log['inputs']
    raw,opt=p.signals(t.row.nominal,n)
    if t.episode=='moved':
        opt=p.d.pos.sense(t.row.nominal,n,'moved')
    frozen=t.episode in ('lost_optical','shared_angle')
    counts=opt.counts.copy()
    if frozen:counts[start:]=counts[start-1]
    else:check(np.array_equal(t.signals.optical,p.d.gate.units(opt.disk)),'modified disk')
    alarms=p.evaluate(fn,PAIRS,raw,counts)
    flags=mon.a.flags(mon.a.features(t.signals,t.row.inputs[:,:,:3]),mon.PROFILE)
    before=p.d.first(flags!=0)
    item=dict(**log,watch=before,first=int(alarms[0]),second=int(alarms[1]))
    torque=t.row.pulses['torque'].ravel()[:n]
    for key,when in [('original',before),('repeat',earlier(before,*alarms[:1])),
                     ('both',earlier(before,*alarms))]:
        stop=p.d.shadow(t,when+1 if when!=-1 else -1)
        end=n if stop['cut']<0 else stop['cut']
        item[key+'_delay_us']=stop['delay_us']
        item[key+'_exposure_us']=(max(end-start,0)*1.e6/60000 if t.event!='-' else '')
        item[key+'_action_mNms']=(np.sum(abs(torque[start:end]))/60 if t.event!='-' else '')
        for k in ('hidden','unsafe','false','seen'):item[key+'_'+k]=stop[k]
    return item


def study(record=False,workers=1):
    program,info=p.library()
    fn=p.connect(program)
    def process(trials):return [evaluate(t,fn) for t in trials]
    out,run=p.d.experiments('confirmation',RUN,process,workers,extra=True)
    groups=[]
    for subject in ('episode','motor'):
        for name,cases in cc.group(out,[subject]):
            if subject=='motor':cases=[t for t in cases if t['event']=='angle']
            row=dict(by=subject,name=name[subject],cases=len(cases),
                hazards=sum(t['event']!='-' and t['first_bad']>=0 for t in cases),
                invalid=sum(t['exceeds_disk'] for t in cases),
                shorter=sum(t['both_exposure_us']<t['original_exposure_us'] for t in cases))
            for variant in ['original','repeat','both']:
                for k in ('hidden','unsafe','false','seen'):
                    row[variant+'_'+k]=sum(t[variant+'_'+k] for t in cases)
                for k in ('exposure_us','action_mNms'):
                    label=variant+'_'+k
                    values=[t[label] for t in cases if t[label]!='']
                    row[label+'_p50']=np.median(values) if values else ''
                    row[label+'_max']=max(values,default='')
            groups.append(row)
    files=cc.write('union',[('current',out,True),('events',groups,False)],record)
    receipt('union_drive',[*INPUTS,*mon.INPUTS,mon.__file__,EVIDENCE/'union.json'],
            dict(tool=info,simulation=run,cases=len(out)),record,files)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--record',action='store_true')
    a.add_argument('--workers',type=int,default=1)
    a.add_argument('--drive',action='store_true')
    opts=a.parse_args()
    if opts.drive:study(opts.record,opts.workers)
    else:compare(opts.record)
