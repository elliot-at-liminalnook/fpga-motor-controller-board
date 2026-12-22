"""Compare configuration advice, raw local motion checks and an externally forced stop."""
from dataclasses import replace
from itertools import product
from multiprocessing import get_context
import argparse
import numpy as np
from . import overrun as a
from .overrun import check,DT,p,plan,fl,h,EVIDENCE

INPUTS=[*a.INPUTS,a.__file__,__file__]
CHECKS=('sine','sum','plain','bound','mapped','light','zero')
LAWS=(('mapped',1),('mapped',3),('mapped',5),('light',3))


def scenarios():
    for j,lot,index,name,z in fl.jobs():
        if name=='saturation':yield j,lot,index,z
    tag=2000
    for i in range(9800,9806):
        for ratio,speed,volts in product((8,12),(18.,24.,28.,30.,32.,36.,42.,50.),(33.6,42.)):
            for direction in (1.,-1.):
                yield tag,'confirmation',i,p.Load(motor='M83',stage='G',gear=ratio,bus=volts,velocity=direction*speed,
                    clean=False,span=100.,factor_L=.55,plateau=.05)
                tag+=1
        for motor,speed in product(('D63','D50','H'),(24.,32.,42.,50.)):
            yield tag,'confirmation',i,p.Load(stage='G',gear=12,motor=motor,velocity=speed,clean=motor=='H',
                          span=100.,factor_L=.55,plateau=.05)
            tag+=1


def first(flag):
    a=np.flatnonzero(flag)
    return int(a[0])if len(a)else -1


def analysis(y):
    id,lot,i,profile=y
    x,z,schedule,inputs,code,w=run=a.trial(lot,i,profile)
    check(x.d.accepted,'missing calibration')
    n=len(w['q'])
    tag=dict(id=id,lot=lot,device=i,motor=z.motor,gear=z.gear,speed=z.velocity,shaft=z.gear*z.velocity,
             voltage=z.bus,applied=n,refused=code)
    if id in a.REPEAT:
        prev=a.REPEAT[id]
        check(n==int(prev['ticks']) and code==int(prev['reason'])
              and max(w['peak'])==float(prev['peak_A']) and sum(w['limited'])==int(prev['clipped']),
              'feedback changed by observation')
    bounds=a.boundaries(x,z)
    peak=np.max(w['peak'])
    limits=first(w['peak']>72.)
    initial=first(w['limited'])
    # Large loss of authority: after the first 2 ms of each constant
    # segment, tolerate 10% of demand or 1 A, whichever is larger.
    untracked=-1
    max_error=0.
    for name,(begin,end) in schedule.items():
        if name=='accelerate' or n<end:continue
        last=slice(begin+40,end)
        delta=abs(w['q'][last]-inputs[last,3])
        error=float(np.sqrt(np.mean(delta**2)))
        max_error=max(max_error,error)
        if error>max(1.,.10*abs(inputs[begin,3])) and untracked==-1:untracked=begin
    blocked=bool(code or limits!=-1 or untracked!=-1)
    comparison=dict(**tag,peak=peak,current=limits,first_clip=initial,clip_count=int(sum(w['limited'])),
           track_error=max_error,first_loss=untracked,bad=int(blocked),fit_K=x.d.m.K,
           harmonics=float(sum(abs(t) for t in x.d.m.terms[1:])),**bounds)
    for key in CHECKS:
        comparison[key+'_okay']=int(abs(tag['shaft'])<=bounds[key])
    decisions=[]
    interrupt={}
    for mode,consecutive in LAWS:
        maximum=plan.travel_counts(bounds[mode])
        hit=a.check_word(w['word'],maximum,require=consecutive)
        frozen=a.check_word(w['word'],maximum,frozen=1,require=consecutive)
        missing=a.check_word(w['word'],maximum,missing=7,require=consecutive)
        check(missing==7 and frozen==-1,'guard observable')
        prior=np.max(w['peak'][:hit+1]) if hit!=-1 else peak
        exceed=abs(tag['shaft'])>bounds[mode]
        item=dict(id=id,setting=mode,copies=consecutive,limit=maximum,at=hit,
          word_loss=missing,freeze=frozen,peak_through_cut=prior,shaft_at=inputs[hit,1] if hit!=-1 else '',
          before=int(hit!=-1 and limits!=-1 and hit<limits),called=int(hit!=-1),
          unnecessary=int(hit!=-1 and not exceed),missed=int(hit==-1 and exceed),
          timed=int(hit!=-1 and abs(inputs[hit,1])>bounds[mode]),
          lead_us=50.*(limits-hit) if min(hit,limits)>=0 else '')
        decisions.append(item)
        if hit!=-1 and consecutive==3:interrupt[mode]=hit+1
    if limits!=-1:interrupt['late']=limits+1
    tails=[];cache={}
    for kind,stop in interrupt.items():
        for cap in (470.,47.):
            key=(stop,cap)
            if key not in cache:cache[key]=a.outside(x,z,inputs,w,stop,cap)
            outcome=cache[key]
            tail=dict(id=id,setting=kind,cut=stop,**outcome)
            tails.append(tail)
            if id in (1005,1023,1041,2007,2030,2031,2063,2138):
                fine=a.outside(x,z,inputs,w,stop,cap,step_ns=62.5)
                tails.append(dict(id=id,setting=kind,cut=stop,**fine))
    samples=[]
    if id in (1003,1004,1005,1023,1041,2007,2030,2031,2063,2138):
        for tick in range(0,n,2):
            samples.append(dict(id=id,sample=tick,speed=inputs[tick,1],desired=inputs[tick,3],
                   **{k:w[k][tick]for k in ('word','reported_speed','peak','q','u','torque','net_W','limited')}))
    return comparison,decisions,tails,samples


def run(record=False,workers=1):
    check(1<=workers<=4,'worker count')
    metadata=a.library()
    a.connect()
    tasks=list(scenarios())
    results=[];decisions=[];tails=[];waves=[]
    with p.j.extended(),get_context('fork').Pool(workers) as jobs:
        for ix,(trial,d,t,s) in enumerate(jobs.imap(analysis,tasks),1):
            results.append(trial);decisions.extend(d);tails.extend(t);waves.extend(s)
            if ix%10==0:print(ix,len(tasks),trial['peak'],flush=True)
    files=p.cc.write('overrun',[('runs',results,True),('veto',decisions,True),
                  ('stop',tails,True),('signals',waves,True)],record)
    a.receipt('overrun',INPUTS,dict(compiler=metadata,episodes=len(results),
              repeats=len(a.REPEAT),votes=len(decisions),passive=len(tails)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
