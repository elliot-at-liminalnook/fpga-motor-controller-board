"""Exercise individual sensor curves on moving and stationary windings."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
import argparse
import gzip

import numpy as np

from . import meter as mt
from .cohort import PLAN,rng
from .records import EVIDENCE,OUT,compare,check,csv_text,receipt

METHODS=('zero','curve+ref','fresh','relative','recheck')
MOTORS=('P','H','M83')
LEVELS={'reverse':-1,'zero':0,'fine':1,'working':200,'return':-200}
LOT='selection'
INDICES=range(200,216)
CONDITIONS=('base','hold','correlated','timing','spike','level','skew','angle')
TRIALS=[*mt.INPUTS,__file__]


def build_setting(model,index,travel,request,condition):
    job='P' if model=='P' else 'H'
    small=job=='P'
    scale=.1 if small else 1.
    # Same device, observation noise and initial pose across methods.
    g=rng(LOT,index,'task')
    h=rng(LOT,index,'observer')
    angle=g.uniform(-np.pi,np.pi)
    lead=scale*h.uniform(.35,1.6)
    study=mt.Capture(model=model,motion=travel,angle=angle,lead_us=lead,filter_us=scale,
                     target=request,mode=2)
    # Actual high terminal signal sensitivity has unknown sign and dynamics.
    if condition=='hold':
        return replace(study,hold_us=1.)
    if condition=='correlated':
        return replace(study,correlation=.80)
    if condition=='timing':
        return replace(study,skew_us=1/42)
    if condition=='spike':
        return replace(study,odd_A=1.6*scale,even_A=.4*scale)
    if condition=='level':
        return replace(study,injection_A_V=-.00647*scale)
    if condition=='skew':
        return replace(study,common_ns=80.,difference_ns=10.)
    if condition=='angle':
        return replace(study,counts=4096,angle_rad=.02)
    check(condition=='base',condition)
    return study


def run_set(args):
    fn,index,model,deg,cond=args
    job='P' if model=='P' else 'H'
    spec=PLAN['signed_phase_peak_A'][job]
    choices=mt.calibrate(job,'fast',LOT,index,deg,True)
    batch=[]
    for motion,label in product((0,12),LEVELS):
        req=LEVELS[label]*spec['change_A']
        if cond!='base' and (label not in ('fine','reverse') or not motion):
            continue
        setting=build_setting(model,index,motion,req,cond)
        seed=int(rng(LOT,index,'noise',motion*100+list(LEVELS).index(label)).bit_generator.random_raw())
        for key in (METHODS if cond=='base' else ('recheck',)):
            res=mt.simulate(fn,setting,choices[key],seed)
            drop=bool(res['stop'])
            err=None if drop else res['mean']-req
            miss=drop or abs(err)>spec['absolute_A']+.005*abs(req)
            noise=drop or res['band']>spec['band_noise_A']
            sign='' if drop else int(req!=0 and req*res['mean']<=0)
            def st(k):
                return '' if drop else float(f'{res[k]:.9g}')
            batch.append(dict(index=index,motor=model,degC=deg,condition=cond,motion=motion,
                     request=label,asked_A=req,calibration=key,stop=res['stop'],
                     mean_miss=int(miss),band_miss=int(noise),wrong=sign,
                     error_mA='' if drop else round(err*1e3,6),**{k:st(k) for k in mt.HEADER}))
    return batch


def rollup(rows,names):
    grouped=defaultdict(list)
    for r in rows:
        grouped[tuple(r[k] for k in names)].append(r)
    result=[]
    for key,s in grouped.items():
        valid=[r for r in s if not r['stop']]
        def peak(k,scale=1.):
            return round(max(abs(r[k]) for r in valid)*scale,6) if valid else ''
        result.append(dict(**dict(zip(names,key)),attempts=len(s),refused=len(s)-len(valid),
            mean_failed=sum(r['mean_miss'] for r in s),band_failed=sum(r['band_miss'] for r in s),
            missed_any=sum(r['mean_miss'] | r['band_miss'] for r in s),
            wrong=sum(r['wrong'] for r in valid),worst_mean_mA=peak('error_mA'),
            worst_band_mA=peak('band',1000.),worst_ms_mA=peak('worst',1e3),phase_A=peak('peak')))
    return result


def verify_waves(fn):
    # An independent reduction checks the native DFT and ring average.
    results=[]
    for i,m in enumerate(MOTORS):
        job='P' if m=='P' else 'H'
        cap=build_setting(m,200+i,12,.005 if job=='P' else .05,'skew')
        path=mt.calibrate(job,'fast',LOT,200+i,60,True)['recheck']
        r=mt.simulate(fn,cap,path,47,trace=True)
        s=r['series']
        x=s['actual_q'][-2000:]
        delta=x-cap.target
        comparisons={'mean':x.mean(),'observed':s['estimate_q'][-2000:].mean(),
            'worst':np.abs(np.convolve(delta,np.ones(20)/20,mode='valid')).max(),
            'band':np.linalg.norm(np.fft.rfft(x)[1:11])*np.sqrt(2)/len(x),
            'abs95':np.quantile(abs(delta),.95,method='inverted_cdf'),
            'sse':np.sqrt(np.mean(delta**2))}
        values={k:float(abs(r[k]-v)) for k,v in comparisons.items()}
        check(max(values.values())<1e-10,'spectrum and tracking error disagree')
        results.append(dict(motor=m,errors=values))
    return results


def run(record=False,workers=1,raw=False):
    program,meta=mt.compile_meter()
    fn=mt.attach(program)
    check(1<=workers<=4,'worker count')
    metrics=verify_waves(fn)
    jobs=[(fn,i,m,t,c) for i,m,t,c in product(INDICES,MOTORS,(0,25,60),CONDITIONS)
           if c=='base' or t==25]
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for j,r in enumerate(pool.map(run_set,jobs)):
            rows.extend(r)
            if j%80==79:
                print(j+1,len(jobs),len(rows),'cases',flush=True)
    check(len(rows)==7872,'trial count')
    base=[r for r in rows if r['condition']=='base']
    challenges=[r for r in rows if r['calibration']=='recheck' and
                 r['motion']==12 and r['request'] in ('fine','reverse') and r['degC']==25]
    outputs=[]
    for key,stats in [('closed',rollup(base,['motor','degC','calibration'])),
                      ('closed-speed',rollup(base,['motor','motion','calibration'])),
                      ('closed-sensitivity',rollup(challenges,['motor','condition']))]:
        path=EVIDENCE/(key+'.csv')
        compare(path,csv_text(stats),record)
        outputs.append(path)
    if raw:(OUT/'closed-raw.csv').write_text(csv_text(rows))
    file=EVIDENCE/'closed-trials.csv.gz'
    compare(file,gzip.compress(csv_text(rows).encode(),compresslevel=9,mtime=0),record)
    summary=rollup(base,['calibration'])
    for r in summary:print(r)
    receipt('closed',TRIALS,dict(lot=LOT,devices=list(INDICES),build=meta,
                summary=summary,independent=metrics),record,[*outputs,file])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--raw',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
