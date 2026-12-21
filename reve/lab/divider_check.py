"""Measure the value of extra timer and converter resolution in a matched trial."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
import numpy as np

from . import excitation_check as xc,substep as sub,regulation as g,couple as c,terminal as t
from . import edge_search as es,coast_compare as cc,wire,field_search as fs
from .records import EVIDENCE,receipt,check

INPUTS=[*sub.INPUTS,*xc.INPUTS,xc.__file__,EVIDENCE/'excite.json',__file__]
LOT='challenge'
IDS=range(3532,3538)
# Count noise per code. Compare extra nominal bits at equal absolute input
# noise, reduced noise and an unrealistically quiet corner separately.
CHOICES=[(k,12,.45,'timer') for k in sub.SCALES]
CHOICES+=[(k,b,beta,label) for k in (1,4,16) for b,beta,label in
          ((14,1.8,'same'),(14,.45,'quiet'),(16,0.,'limit'))]
CHOICES.extend((k,12,w,tag) for k in (1,4,16) for w,tag in
              ((0.,'no_noise'),(.45,'no_edges'),(.45,'no_motion')))


def scenario(x,h,tag):
    method=t.Method(4,shape=1)
    if tag=='no_motion':
        a=x.stream.copy()
        a['data'][:]=a['data'][0]
        x=replace(x,stream=a)
    if tag=='no_edges':
        h=replace(h,gap=0.,skew=0.,ramp=0.,delay=0.)
        method=t.Method()
    return x,h,method


def block(arg):
    fn,lib,old,settings,i,motor=arg
    j=list(c.DUTY).index(motor)
    reader=c.s.USERS[(i+j)%4]
    fit=c.s.setup(fn,motor,reader,LOT,i)
    r=c.p.rng(LOT,i,'mechanics',345)
    h=t.power(es.STAGES[(i+j)%3],LOT,i)
    d=t.capture(LOT,i)
    b=c.Spec(motor=motor,case='rest',reader=reader,
             phase=r.uniform(0.,2.*np.pi),initial=r.uniform(0.,2.*np.pi))
    x=c.prepare(fn,LOT,i,b,fit)
    size=min(1.,.35*b.amp)
    first,_=xc.e.step(old,x,h,settings,d,t.Method(4,shape=1),size)
    base=dict(index=i,motor=motor,reader=reader,stage=h.stage)
    out=[]
    for k,bits,noise,tag in CHOICES:
        strategy=f'{tag}-{k}'
        env,stage,model=scenario(replace(x,b=replace(b,white=noise)),h,tag)
        for fraction in ((1.,.25) if motor=='BW' else (1.,)):
            report,trace=xc.e.step(lib(k,bits),env,stage,settings,d,model,size*fraction)
            if strategy=='timer-1' and fraction==1.:
                check(first==report,'timer baseline changed')
            record=xc.pulse_info(report,'base',env)
            out.append(dict(**base,mode=strategy,div=k,bits=bits,white=noise,variation=tag,
                                 fraction=fraction,**record))
    more=[]
    for motion in ('vibrate','collision','positive'):
        z=c.prepare(fn,LOT,i,replace(b,case=motion),fit)
        for k,bits,noise,tag in CHOICES:
            if tag not in ('timer','quiet') or k not in (1,4,16):continue
            library=lib(k,bits)
            # The original evaluation includes only software charge correction.
            u=replace(z,b=replace(z.b,white=noise))
            end,w,_=g.run(library,u,h,settings,t.Method(4,shape=1),d)
            stats=fs.run_task(u,f'{tag}-{k}',t.oc.os.fs.POLICY,end,w)
            more.append(dict(div=k,bits=bits,stage=h.stage,**stats))
    return out,more


def score(rows):
    out=[]
    for tag,group in cc.group(rows,['fraction','mode']):
        live=[x for x in group if x['clean']==1]
        out.append(dict(**tag,attempts=len(group),clean=len(live),
                 passed=sum(x['passes'] for x in group),
                 mean=sum(x['mean_settle_ms']>=0. for x in live),
                 end=sum(x['end_settle_ms']>=0. for x in live),
                 filtered=sum(x['smoothed'] for x in group),
                 mean_mA=1000.*cc.quantile(live,'mean_std') if live else '',
                 end_mA=1000.*cc.quantile(live,'end_std') if live else '',
                 worst=max((x['mean_max_last'] for x in live),default='')))
    return out


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    path,info=sub.library()
    ref,old=g.library()
    reader,api=wire.library()
    profile=xc.rc.code_to_set(xc.rc.chosen())
    tasks=product([wire.connect(reader)],[sub.connect(path)],[g.connect(ref)],[profile],IDS,c.DUTY)
    rows=[]
    moving=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for j,(batch,z) in enumerate(pool.map(block,tasks)):
            rows+=batch
            moving+=z
            if j%4==0:print(batch[0]['index'],batch[0]['motor'],len(rows),len(moving),flush=True)
    check(len(rows)==len(IDS)*(len(c.DUTY)+1)*len(CHOICES),'stationary count')
    check(len(moving)==len(IDS)*len(c.DUTY)*18,'motion count')
    for k in sub.SCALES:
        count=sum(r['passes'] for r in rows if r['mode']==f'timer-{k}' and r['fraction']==1.)
        print(k,count)
    name='divider'
    files=cc.write(name,[('steps',rows,True),('changes',score(rows),False),
                   ('runs',moving,True),('moving',es.fs.summary(moving,['mode']),False)],record)
    receipt(name,INPUTS,dict(lot=LOT,ids=list(IDS),compiler=info,old=old,api=api,
               selected=xc.rc.chosen(),cases=CHOICES,paired=len(IDS)*len(c.DUTY)),record,files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
