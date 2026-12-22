"""Separate permitted task voltage from the response to forced motion and supply loss."""
from dataclasses import replace
from itertools import product
from multiprocessing import get_context
import argparse
import numpy as np
from . import overspeed as s
from .overspeed import a,plan,check,DT,p,h,EVIDENCE

INPUTS=[*s.INPUTS,s.__file__,EVIDENCE/'overrun.json','docs/rev-e/ENVELOPE-TEST.md',__file__]
STATES={'nominal':{},'warm':dict(factor_R=1.3,factor_K=.95,factor_L=.55),
        'strong':dict(factor_R=1.3,factor_K=1.05,factor_L=1.15),
        'outside':dict(factor_R=.9,factor_K=1.2,factor_L=.55),
        'dip':dict(factor_R=1.15,factor_K=1.,factor_L=.55,sag=16.8)}


def jobs():
    # Select target speeds before using the calibration or test results.
    for i in range(9820,9828):
        for gear,speed,name in product((8,12),(22.,24.,26.,28.,30.,34.,38.),STATES):
            z=p.Load(motor='M83',stage='G',gear=gear,velocity=(-1 if i%2 else 1)*speed,
                     span=100.,clean=False,plateau=.05)
            yield i,name,replace(z,**STATES[name])
        for motor,name in product(('D50','D63','H'),('nominal','strong','dip')):
            z=p.Load(motor=motor,stage='G',gear=12,velocity=32. if i%2 else -32.,
                     span=100.,clean=motor=='H',plateau=.05)
            yield i,name,replace(z,**STATES[name])


def compute(item):
    id,(device,mode,spec)=item
    x,z,schedule,inputs,code,w=a.trial('confirmation',device,spec)
    check(x.d.accepted,'precalibration')
    limits=a.boundaries(x,z)
    n=len(w['peak'])
    check(n>7,'short run')
    high=s.first(w['peak']>72.)
    problem=False
    errors=[]
    for word,(start,end) in schedule.items():
        if word=='accelerate' or n<end:continue
        err=float(np.sqrt(np.mean(np.square(w['q'][start+40:end]-inputs[start+40:end,3]))))
        errors.append(err)
        problem=problem or err>max(1.,.1*abs(inputs[start,3]))
    bad=problem or high!=-1 or code!=0
    data=dict(id=id,device=device,mode=mode,motor=z.motor,gear=z.gear,speed=z.velocity,
        w=z.velocity*z.gear,calibrated=x.d.m.K,peak_A=max(w['peak']),cap_tick=high,
        problem=int(problem),bad=int(bad),early=int(code!=0),reason=code,
        max_error=max(errors,default=''),n=n,**limits)
    for k in s.CHECKS:data[k+'_ok']=int(abs(data['w'])<=limits[k])
    words=w['word']
    stops=[]
    # Evaluate the existing speed windows, and compare a rail fall with
    # one-tick or six-tick observation time. The veto then takes one
    # more drive tick. No knowledge of the requested sag event is used.
    bus=s.first(inputs[:n,5]<(z.bus-.25))
    triggers={mode_key:a.check_word(words,plan.travel_counts(limits[mode_key]),require=3)
                  for mode_key in ('mapped','light')}
    freeze=a.check_word(words,plan.travel_counts(limits['light']),frozen=1,require=3)
    check(freeze==-1,'shared freeze behavior')
    for key,tick in [('mapped',triggers['mapped']),('light',triggers['light']),
                 ('joint',min((j for j in [triggers['light'],bus]if j>=0),default=-1)),
                 ('late',min((j for j in [triggers['light'],bus+5 if bus>=0 else -1]
                                    if j>=0),default=-1))]:
        if tick>=n:tick=-1
        count=tick+1 if tick>=0 else n
        stop_peak=max(w['peak'][:count])
        tag=dict(id=id,policy=key,device=device,mode=mode,trigger=tick,source=bus,
                 peak_A=stop_peak,over=int(stop_peak>72.),recovery=0)
        if key in ('joint','late') and tick!=-1 and (key!='late' or bus>=0):
            for nf in (47.,470.):
                v=a.outside(x,z,inputs,w,count,nf)
                tag.update({k+str(int(nf)):v[k]for k in ('phase_A','terminal_V','cap_J','residual_J')})
        stops.append(tag)
    return data,stops


def tabulate(runs,stops):
    # One row for every task, under each gate. Preserve failures in
    # the uninterrupted reference even if a veto prevents the peak.
    for key,cases in p.cc.group(runs,['mode']):
        for rule in ('sine','plain','bound','mapped','sum','light'):
            for policy in ('mapped','light','joint','late'):
                selected=[k for k in cases if k[rule+'_ok']]
                relevant=[stops[y['id']*4+('mapped','light','joint','late').index(policy)]for y in selected]
                check(all(x['id']==y['id'] and x['policy']==policy for x,y in
                        zip(relevant,selected,strict=True)),'link')
                yield dict(**key,rule=rule,policy=policy,count=len(cases),
                   usable=sum(1-c['bad']for c in cases),offered=len(selected),
                   rejected_ok=sum(not c['bad'] and not c[rule+'_ok']for c in cases),
                   accepted_bad=sum(c['bad']for c in selected),
                   accepted_over=sum(c['cap_tick']!=-1 for c in selected),
                   cuts=sum(x['trigger']!=-1 for x in relevant),
                   unwanted=sum(a['trigger']!=-1 and not b['bad']for a,b in zip(relevant,selected)),
                   delivered=sum(a['trigger']==-1 and not b['bad']for a,b in zip(relevant,selected)),
                   above=sum(x['over']for x in relevant),peak=max((a['peak_A']for a in relevant),default=0.))


def run(record=False,workers=1):
    check(1<=workers<=4,'worker count')
    proof=a.library()
    a.connect()
    tasks=list(enumerate(jobs()))
    runs=[];stops=[]
    with p.j.extended(),get_context('fork').Pool(workers) as pool:
        for j,(r,y) in enumerate(pool.imap(compute,tasks),1):
            runs.append(r);stops.extend(y)
            if not j%50:print(j,len(tasks),flush=True)
    groups=list(tabulate(runs,stops))
    files=p.cc.write('envelope',[('units',runs,True),('stops',h.land.columns(stops),True),
                                 ('groups',groups,False)],record)
    a.receipt('envelope',INPUTS,dict(compiler=proof,episodes=len(runs),vetoes=len(stops)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
