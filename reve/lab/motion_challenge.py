"""Challenge a chosen observer against new motors, voltage and mechanical errors."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import json
from itertools import product

import numpy as np

from . import motion_search as m,emf as e,field_search as f,wire,coast_compare as cc,couple as c
from .records import EVIDENCE,receipt,check

PICK=EVIDENCE/'motion.json'
INPUTS=[*m.INPUTS,m.__file__,__file__,PICK]
LOT='challenge'
IDS=range(2750,2766)
ABUSE=range(2750,2758)
SUBSET=('positive','rest','reverse','collision')
ALTS=('g60','s180','skew','copper','magnet','incremental','saturate','overestimate','gain',
      'alignment','droop','extra','sine','distorted','lag','colored','mixed','light_load')


def config(b,key):
    stage=c.learn.STAGES['S' if key=='s180' else 'G']
    if key in ('g60','s180'):return replace(b,dead_ns=stage.gap*1.e9,diode=stage.clamp)
    if key=='skew':return replace(b,skew_ns=10.)
    if key=='copper':return replace(b,Rgain=1.32)
    if key=='magnet':return replace(b,power=.94)
    if key=='incremental':return replace(b,Lgain=.8)
    if key=='saturate':return replace(b,Lgain=.52)
    if key=='overestimate':return replace(b,Lgain=1.35)
    if key=='gain':return replace(b,gain=(-.008,0.,.009))
    if key=='alignment':return replace(b,stress='thermal')
    if key in ('extra','sine','distorted'):return replace(b,field='sinusoidal' if key=='sine' else key)
    if key in ('lag','colored'):return replace(b,stress=key)
    if key=='mixed':return replace(b,stress='colored',Rgain=1.25,Lgain=.78,power=.96,
            dead_ns=stage.gap*1.e9,diode=stage.clamp,skew_ns=9.,gain=(.003,-.006,.005))
    if key=='light_load':return replace(b,command=.1*b.amp)
    if key in ('plain','droop'):return b
    raise KeyError(key)


def block(arg):
    fn,lib,k,i,use=arg
    head=c.s.USERS[(i-IDS[0]+list(c.DUTY).index(k))%len(c.s.USERS)]
    fits={}
    rows=[]
    direct=c.connect(lib._bench_path)
    for h in (['plain',*ALTS] if i in ABUSE else ['plain']):
        tasks=f.CASES if h=='plain' else [SUBSET[(i-IDS[0]+2*list(c.DUTY).index(k)+(i-IDS[0])//4)%len(SUBSET)]]
        for name in tasks:
            b=config(c.Spec(motor=k,case=name,reader=head),h)
            if b.field not in fits:fits[b.field]=c.s.setup(fn,k,head,LOT,i,b.field)
            x=c.prepare(fn,LOT,i,b,fits[b.field])
            cmd=c.request(b)
            if h=='droop':
                cmd[1000:1500,2]*=.93
                cmd[1001:1501,1]*=.93
            for method in use:
                if method=='ordinary':
                    z,v=c.simulate(direct,x,f.CHOICES['ordinary'],cmd)
                    score=f.run_task(x,method,f.CHOICES['ordinary'],z,v)
                    score.update(dict.fromkeys(('error_V','speed_rms','encoder_rms','max_travel',
                                      'correction_deg','error_deg','trims'),''))
                elif method=='slow':
                    z,v=c.simulate(direct,x,m.POLICIES[method],cmd)
                    score=f.run_task(x,method,m.POLICIES[method],z,v)
                    score.update(dict.fromkeys(('error_V','speed_rms','encoder_rms','max_travel',
                                      'correction_deg','error_deg','trims'),''))
                else:
                    score=m.test(lib,x,method,cmd=cmd)
                rows.append(dict(variation=h,**score))
    return rows


def paired(data,chosen):
    rows=[]
    for key,all_methods in cc.group(data,['variation']):
        cases=0
        acquired=lost=better=speed=emf=0
        for _,sub in cc.group(all_methods,['motor','reader','index','motion']):
            prior=next(r for r in sub if r['mode']=='slow')
            trial=next(r for r in sub if r['mode']==chosen)
            cases+=1
            acquired+=int(trial['good'] and not prior['good'])
            lost+=int(prior['good'] and not trial['good'])
            if trial['fault']==0:
                speed+=1
                emf+=int(trial['speed_rms']<trial['encoder_rms'])
                better+=int(prior['fault']!=0 or trial['torque_rms']<prior['torque_rms'])
        rows.append(dict(**key,attempts=cases,new_good=acquired,new_miss=lost,
                         torque_improved=better,completed=speed,lower_speed_error=emf))
    return rows


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    decision=json.loads(PICK.read_text())['results']
    chosen=decision['overall']['mode']
    check(chosen not in ('unchanged','slow'),'no data for new estimator')
    choices=('ordinary','slow',chosen)
    path,flags=e.library()
    ser,api=wire.library()
    fn=wire.connect(ser)
    lib=e.connect(path)
    lib._bench_path=path
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for data in pool.map(block,product([fn],[lib],c.DUTY,IDS,[choices])):
            rows+=data
            print(data[0]['motor'],data[0]['index'],len(rows),flush=True)
    check(len(rows)==len(c.DUTY)*len(choices)*(len(ALTS)*len(ABUSE)+len(IDS)*len(f.CASES)),'coverage')
    summary=f.compare(rows,['variation','mode'])
    base=[r for r in rows if r['variation']=='plain']
    files=cc.write('motion_holdout',[('trials',rows,True),('conditions',summary,False),
          ('normal',f.compare(base,['motion','mode']),False),
          ('machines',f.compare(base,['motor','mode']),False),
          ('changes',paired(rows,chosen),False)],record)
    receipt('motion_holdout',INPUTS,dict(lot=LOT,ids=list(IDS),abuse=list(ABUSE),
        main=choices,compiler=flags,encoder=api,changes=ALTS),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
