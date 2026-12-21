"""Hold out new devices, operating temperatures and a bitwise converter."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
import gzip
import json

import numpy as np

from . import fit_search as fs
from . import relative as rf
from . import meter as mt
from . import closed,matched,sar
from .cohort import PLAN,rng
from .records import EVIDENCE,check,compare,csv_text,receipt

CHOSEN=fs.Policy(1200,.25,16,.8)
PRIOR=fs.Policy(original=True)
FAMILIES=('smooth','irregular','successive')
INDICES=range(620,644)
MOTORS={'P':(0.,20.,60.),'H':(0.,20.,106.95212176,305.57749074),
        'M83':(0.,20.,106.95212176,305.57749074)}
LOT='challenge'
METHODS=('prior','fixed','renew','matched')
ADVERSE=('hold','spike','skew','level')
INPUTS=[*fs.INPUTS,*matched.INPUTS,closed.__file__,matched.__file__,sar.__file__,
        EVIDENCE/'sar.json',EVIDENCE/'fit-search.json',__file__]


def source(job,family,index,lot=LOT):
    check(family in FAMILIES,'converter')
    return (sar.draw(job,lot,index) if family=='successive' else
            rf.draw(job,'fast',lot,index,family=='irregular'))


def propose(d,lot,index,plan,T=25.,anchor=True):
    try:
        return fs.estimate(d,fs.recording(d,lot,index,plan,temp=T,run=int(T)),plan,anchor)
    except rf.alg.Refusal:
        return None


def renew(d,lot,index,T):
    try:
        dark=d.quiet(T,rng(lot,index,'calibration',700+int(T)))
        return rf.alg.zero(dark,d.code,inhibited=True,still=True,supported=True,witness=True)
    except rf.alg.Refusal:
        return None


def path(d,front,fit,zero=None):
    if fit is None:return None
    p=fit if zero is None else replace(fit,zero=zero.zero)
    return mt.Path(d,front,p.table(),p.code_A)


def plans(d,lot,index):
    prior=propose(d,lot,index,PRIOR)
    fitted=propose(d,lot,index,CHOSEN)
    for t in (25,0,60):
        new=fitted if t==25 else propose(d,lot,index,CHOSEN,t)
        fresh=renew(d,lot,index,t)
        front=sar.wavefront(d,t)
        def update(p):
            return path(d,front,p,fresh) if fresh is not None else None
        yield t,dict(prior=update(prior),fixed=path(d,front,fitted),
                     renew=update(fitted),matched=update(new))


def study(d,lot,index,model,hz,req,condition='base',run=0):
    t=closed.build_setting(model,index,matched.motion(model,hz),req,condition)
    # Replace the two selection realizations in the template. No event or
    # observer error state may be derived from controller decisions.
    angle=rng(lot,index,'task',4100+run).uniform(-np.pi,np.pi)
    lead=(.1 if model=='P' else 1.)*rng(lot,index,'observer',155).uniform(.35,1.6)
    return sar.capture(replace(t,angle=angle,lead_us=lead),d)


def result(r,job,req):
    spec=PLAN['signed_phase_peak_A'][job]
    drop=bool(r['stop'])
    err=None if drop else r['mean']-req
    miss=drop or abs(err)>spec['absolute_A']+PLAN['current']['relative_error']*abs(req)
    band=drop or r['band']>spec['band_noise_A']
    def take(k):
        if drop:return ''
        val=np.sqrt(max(0,r['sse']**2-err**2)) if k=='variation' else r[k]
        return float(f'{val:.9g}')
    return dict(stop=r['stop'],mean_miss=int(miss),band_miss=int(band),
                wrong='' if drop else int(req!=0 and req*r['mean']<=0),
                error_mA='' if drop else round(err*1e3,6),variation=take('variation'),
                **{k:take(k) for k in mt.HEADER})


def trials(args):
    fn,index,job,family=args
    d=source(job,family,index)
    rows=[]
    for deg,table in plans(d,LOT,index):
        for m,hzs in MOTORS.items():
            if (job=='P')!=(m=='P'):continue
            for i,(hz,label) in enumerate(product(hzs,closed.LEVELS)):
                req=closed.LEVELS[label]*PLAN['signed_phase_peak_A'][job]['change_A']
                seed=int(rng(LOT,index,'noise',4100+i).bit_generator.random_raw())
                modes=('base',*ADVERSE) if deg==25 and hz==20 and label in (
                       'fine','working') else ('base',)
                for condition in modes:
                    cap=study(d,LOT,index,m,hz,req,condition,i)
                    for key in (METHODS if condition=='base' else ('renew',)):
                        r=mt.simulate(fn,cap,table[key],seed)
                        rows.append(dict(index=index,model=m,converter=family,degC=deg,
                           Hz=hz,pose_rad=float(cap.angle),condition=condition,request=label,
                           asked_A=req,method=key,**result(r,job,req)))
    return rows


def run(record=False,workers=1):
    winner=json.loads((EVIDENCE/'fit-search.json').read_text())['results']['chosen']
    check(CHOSEN.key()==winner['name'],'selection mismatch')
    p,meta=mt.compile_meter()
    fn=mt.attach(p)
    rows=[]
    check(1<=workers<=4,'workers')
    jobs=list(product([fn],INDICES,['P','H'],FAMILIES))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for k,batch in enumerate(pool.map(trials,jobs)):
            rows.extend(batch)
            if (k+1)%12==0:
                print(k+1,len(jobs),len(rows),flush=True)
    base=[r for r in rows if r['condition']=='base']
    extra=[r for r in rows if r['Hz']==20 and r['degC']==25 and r['request'] in
           ('fine','working') and r['method']=='renew']
    n=len(INDICES)*len(FAMILIES)
    check(len(base)==n*sum(map(len,MOTORS.values()))*5*3*4 and
          len(extra)==n*3*2*5 and len(rows)==len(base)+4*n*3*2,'missed jobs')
    output=[]
    for key,stats in [('shapes',closed.rollup(base,['converter','degC','method'])),
                      ('shapes-speed',closed.rollup(base,['model','Hz','degC','converter','method'])),
                      ('shapes-stress',closed.rollup(extra,['model','condition','request']))]:
        path_out=EVIDENCE/(key+'.csv')
        compare(path_out,csv_text(stats),record)
        output.append(path_out)
    file=EVIDENCE/'shapes-trials.csv.gz'
    compare(file,gzip.compress(csv_text(rows).encode(),compresslevel=9,mtime=0),record)
    summary=closed.rollup(base,['method'])
    for r in summary:print(r)
    receipt('shapes',INPUTS,dict(build=meta,devices=list(INDICES),lot=LOT,
        scenarios=len(rows),summary=summary),record,[*output,file])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
