"""Can existing diagnostics detect and reduce a persistent magnet mismatch?"""
from dataclasses import replace
from itertools import product
from multiprocessing import get_context
import argparse
import numpy as np
from . import voltage_window as e
from .voltage_window import p,s,a,h,check,EVIDENCE
from ..controller import refresh as r
from ..controller.identify import Refusal

INPUTS=[*e.INPUTS,e.__file__,__file__,r.__file__,EVIDENCE/'envelope.json',
        'docs/rev-e/REBASE-TEST.md']
MODES=('nominal','warm','strong','outside','bias','restored')
NAMES=('small','hold','push','brake','release')


def conditions(mode,learning):
    if mode=='restored':return e.STATES['warm' if learning else 'nominal']
    return e.STATES['warm' if mode=='bias' else mode]


def prepare(device,mode,speed,ratio,run):
    spec=p.Load(motor='M83',stage='G',gear=ratio,velocity=speed,clean=False,span=100.,
           early=(.030,.033,.039)[run],fast=(.035,.031,.037)[run],plateau=.05,
           **conditions(mode,run!=0))
    z=h.explicit(spec)
    x=p.configuration(a.ENC,'confirmation',device,z)
    check(x.d.accepted,'original passive calibration')
    sections,inputs=p.command(z)
    inputs[:,3]*=8./ratio
    if mode=='bias':inputs[:,5]*=1.03
    if run:
        noise=p.cohort.rng(x.lot,device,'noise',8846+run)
        x=replace(x,seed=int(noise.integers(1,2**63)),
                     b=replace(x.b,initial=noise.uniform(0.,2.*np.pi)))
        inputs=inputs[:sections['small'][1]]
    return x,z,inputs,sections


def attempt(i,mode):
    notes=[]
    pairs=[]
    message=''
    for run,speed in [(1,18.5),(2,-22.625)]:
        x,z,inputs,sec=prepare(i,mode,speed,8,run)
        fit=x.d.m
        cap=a.boundaries(x,z)['mapped']
        check(abs(speed)*8.<=cap,'learning motion beyond original envelope')
        code,w=p.evaluate(a.DRIVE,x,z,inputs)
        start=sec['small'][0]+40
        ix=slice(start,None)
        note=dict(device=i,mode=mode,run=run,shaft=speed*8.,failure=code,
                  observed=len(w['q']),old=fit.K,actual=x.d.plant.machine.K*z.factor_K,
                  peak_A=max(w['peak']),status='',estimate='',travel='')
        try:
            if code:raise Refusal('Drive fault during low-current recording.')
            data=r.LowLoad(np.arange(start,len(inputs)),w['last_q'][ix].astype(int),
                           *(w[k][ix] for k in ('act_vq','read_q','read_u','command','limited')),True)
            value,move=r.estimate(data,fit.encoder_sign,fit.pairs,h.rated(z)+z.contact)
            note.update(status='usable',estimate=value,travel=move)
            pairs.append((value,move))
        except Refusal as exc:
            message=note['status']=str(exc)
        notes.append(note)
    value=None
    if len(pairs)==2:
        try:value=r.suggest(fit.K,*pairs)
        except Refusal as exc:message=str(exc)
    check(bool(message)==(value is None),'suggestion')
    return value,notes,message


def scored(x,z,inputs,sections,old):
    code,w=p.evaluate(a.DRIVE,x,z,inputs)
    rows={}
    bad=int(code or max(w['peak'])>72.)>0
    for key in NAMES:
        start,end=sections[key]
        rms=''
        if len(w['q'])>=end:
            rms=float(np.sqrt(np.mean((w['q'][start+40:end]-inputs[start+40:end,3])**2)))
            bad=bad or rms>max(1.,.1*abs(inputs[start,3]))
        rows[key]=rms
    return dict(**rows,failed=int(bad),code=code,ticks=len(w['q']),peak=max(w['peak']),
                excess=int(max(w['peak'])>72.),trim=x.d.m.K/old)


def jobs():
    yield 9827,'warm',[(12,-24.),(12,-26.)]
    for j,mode in product(range(9870,9882),MODES):
        yield j,mode,[(g,(-1 if j%2 else 1)*t)for g,t in
                       [(8,22.),(8,30.),(8,34.),(12,21.),(12,24.),(12,26.)]]


def task(job):
    device,mode,tests=job
    new,records,reason=attempt(device,mode)
    outcomes=[]
    for gear,speed in tests:
        x,z,inputs,sections=prepare(device,mode,speed,gear,0)
        motion=abs(gear*speed)
        prior=x.d.m.K
        original=a.boundaries(x,z)['mapped']
        note=dict(device=device,mode=mode,gear=gear,velocity=speed,
             original_limit=original,eligible=int(original>=motion),old=prior,actual=x.d.plant.machine.K*z.factor_K,
             proposal='' if new is None else new,decision=reason or ('keep' if new==prior else 'change'))
        before=scored(x,z,inputs,sections,prior)
        after=None
        revised=0.
        if new is not None:
            proposed=replace(x,d=replace(x.d,m=replace(x.d.m,K=new)))
            # The independent limit may never expand. This is an offline
            # comparison. Retain the behavior of refused speeds separately.
            revised=min(original,a.boundaries(proposed,z)['mapped'])
            after=before if prior==new else scored(proposed,z,inputs,sections,prior)
        outcomes.append(dict(**note,reviewed_limit=revised,allowed=int(revised>=motion),
          **{'first_'+k:v for k,v in before.items()},
          **{'after_'+k:after[k] if after else '' for k in before}))
    return records,outcomes


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    compiler=a.library()
    a.connect()
    sources=[];trials=[]
    with p.j.extended(),get_context('fork').Pool(workers) as pool:
        for i,(u,v) in enumerate(pool.imap(task,jobs()),1):
            sources.extend(u);trials.extend(v)
            if i%5==1:print(i,len(trials),v[0]['decision'],flush=True)
    files=p.cc.write('rebase',[('sources',sources,True),('comparison',trials,True)],record)
    a.receipt('rebase',INPUTS,dict(compiler=compiler,runs=len(sources),comparisons=len(trials)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
