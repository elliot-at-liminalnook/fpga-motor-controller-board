"""Check the selected common shift at rest and during unexpected motion."""
import argparse
import json
from itertools import product
from unittest.mock import patch
from multiprocessing import get_context
from . import sharing as s
from .sharing import h,p,T,ROOT,OUT,EVIDENCE,check,receipt,a,build,ct,np

CHOICE=EVIDENCE/'sharing.json'
HOLD='reve/controller/park.h'
INPUTS=[*s.INPUTS,s.__file__,CHOICE,HOLD,__file__,'docs/rev-e/PARK-TEST.md']
ORDER=(0,5,8)
ARGS=s.CHOICES+((720,64,81),) # sentinel, never a control rate


def library():
    proof=s.library()
    check(json.loads(CHOICE.read_text())['results']['winner']==5,'selected shift')
    origin=OUT/'sharing'
    folder=OUT/'park'
    folder.mkdir(exist_ok=True)
    for file in ('terminal.cpp','terminal.hpp','slots.cpp','driver.hpp','carrier.h','short_case.h'):
        text=(origin/file).read_text()
        if file=='short_case.h':
            check(s.digest(origin/file)==proof['changed'][file],'generated API changed')
            text=a.changed(text,('common.h','park.h'),
                ('shift=eb_offset(&strategy,shift,s->sent.stat,s->h.command);',
                 '''shift=strategy.change==81?eb_park(&s->h,&s->sent,shift):
                         eb_offset(&strategy,shift,s->sent.stat,s->h.command);'''))
        (folder/file).write_text(text)
    lib,meta=build('park',[folder/'slots.cpp'],shared=True)
    s.LAB=s.m.connect(lib)
    s.OPTIONS=ct.CDLL(str(lib)).common_profile
    s.OPTIONS.argtypes=[ct.c_int]*3+[ct.c_void_p,ct.c_int]
    s.OPTIONS.restype=ct.c_int
    return dict(reference=proof,compiler=meta,change=s.digest(folder/'short_case.h'))


def scenarios():
    for i in range(9950,9958):
        for gear,velocity in product((8,12),(0.,12.,24.)):
            yield i,'H',gear,velocity,'steady'
        for vel in (-24.,24.):
            yield i,'H',8,vel,'forced'
        for speed,condition in product((0.,24.,32.),('warm','nominal','strong')):
            yield i,'M83',8,speed if i%2 else -speed,condition


def bench(i,motor,gear,velocity,mode):
    r,k,l={'warm':(1.3,.95,.55),'strong':(1.3,1.05,1.15),'nominal':(1.,1.,1.)}.get(mode,(1.,1.,.55))
    z=p.Load(stage='G',motor=motor,gear=gear,velocity=velocity,plateau=.24 if mode=='forced' else .1,
        clean=motor=='H',span=80. if motor=='H' else 100.,factor_R=r,factor_K=k,factor_L=l)
    x,work,inputs,schedule=s.fixture(i,z,'confirmation')
    if mode=='forced':
        # Keep the initial high effort for 70 ms before the imposed ramp.
        rise=schedule['push'][0]+1400
        inputs[rise:,:3]=inputs[:-rise,:3].copy()
        inputs[:rise,:3]=0.
    return x,work,inputs,schedule


def assess(job):
    idx,(i,motor,gear,velocity,mode)=job
    x,z,inputs,times=bench(i,motor,gear,velocity,mode)
    limit=a.boundaries(x,z)['mapped']
    admitted=int(abs(velocity)*gear<=limit)
    tag=dict(id=idx,device=i,motor=motor,gear=gear,rpm=velocity*gear*30./np.pi,
        speed=velocity,mode=mode,at=x.b.initial,admit=admitted,cap=limit)
    data=[]
    with patch.object(s,'CHOICES',ARGS):
        for policy in ORDER:
            row=s.metrics(policy,x,z,inputs,times,verify=policy==0)
            data.append(dict(**tag,**row))
    return data


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    meta=library()
    data=[]
    with p.j.extended(),get_context('fork').Pool(workers) as pool:
        for i,trials in enumerate(pool.imap(assess,enumerate(scenarios())),1):
            data.extend(trials)
            if i%10==0:print(i,len(data),flush=True)
    results=p.cc.write('park',[('trials',h.land.columns(data),True)],record)
    receipt('park',INPUTS,dict(compiler=meta,devices=sorted(set(r['device']for r in data)),
               comparisons=len(data)//3),record,results)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
