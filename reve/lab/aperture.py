"""Compare current sensing in feedback. Development cases only."""
from collections import defaultdict
from dataclasses import replace
from itertools import product
import argparse
import subprocess as sp

from . import feedback as f
from .cohort import rng
from .compile import build
from .records import EVIDENCE,receipt,compare,csv_text,check,OUT

# E1 probes and adversarial examples. None of these examples are unseen lots.
MACHINES=('M83','M83-low','H','H-low','P','D63')
MOTION=(0,12,-12,24)
OBS=('pair','end','average','moment')
FACES=('exact','settled','lead','lag','hold','held lag','mistuned','noise','edges','pickup')
PHASE=6/42 # scheduled instant, us after each group starts
INPUTS=[*f.INPUTS,__file__,'reve/lab/cohort.py','revb/profiles.json',
        'reve/tests/physics_unit.cpp','reve/tests/current_unit.c']


def machine(model,speed):
    if model=='P':
        return f.Trial(R=.365,L=.0009,K=.02,pairs=7,speed=speed*10/6,V=24,
                       limit=5,span=9.6)
    if model.startswith('H'):
        return f.Trial(R=.044,L=(8.8 if model=='H-low' else 16)*1.e-6,
                       K=.08,pairs=7,speed=8*speed,V=42.)
    if model=='M83-low':
        t=f.load('M83',10,speed,V=50.4)
        return replace(t,L=t.L*.55,R=(t.R-.005)*1.30+.005,K=t.K*.9)
    if model=='M83':
        return f.load('M83',8,speed)
    if model=='D63':
        return f.load('D63',12,speed)
    raise ValueError(model)


def stress(a,face):
    # A matched delay is specified for every estimator. Only the plant changes.
    if face=='exact':
        return a
    scale=a.span/96
    t=replace(a,amp=.15,lead=1.,lp=1.,offset=PHASE,plan=PHASE,comp=PHASE,
              bits=12,noise=.6)
    if face=='settled':
        return t
    if face=='lead':
        return replace(t,lp=.8)
    if face=='lag':
        return replace(t,lp=1.2)
    if face in ('hold','held lag'):
        return replace(t,hold=1.,lp=1.2 if face=='held lag' else 1.)
    if face=='mistuned':
        return replace(t,R_error=-.20,L_error=.1,K_error=.025,bus_error=-.02)
    if face=='noise':
        return replace(t,noise=2.4,curve=1.7)
    if face=='edges':
        return replace(t,rise=(80,110,120),fall=(100,80,105))
    if face=='pickup':
        return replace(t,odd=scale*1.6,even=scale*.4,decay=.2)
    raise ValueError(face)


def scenarios():
    for idx,(motor,speed,c,face,q) in enumerate(product(
            MACHINES,MOTION,(1,2,3,5),FACES,(-1,0,1))):
        a=machine(motor,speed)
        a=replace(a,request=q*(.005 if motor=='P' else .05),mode=15,
                  seed=int(rng('development',idx,'noise').bit_generator.random_raw()))
        for obs in OBS:
            if c==1 and obs=='end':
                continue
            t=stress(f.fixture(a,obs,c),face)
            # At 40 kHz the last endpoint is 50 us old. Controller only
            # advances each pulse when the measured age is within one tick.
            yield dict(motor=motor,speed=t.speed,carrier_kHz=20*c,condition=face,method=obs,
                       request_A=t.request),t


def ablate():
    for model,c,speed,mode,command in product(['M83','H-low','P'],[1,3,5],[0,12,24],
                                               range(16),[0.,.05,30.]):
        a=machine(model,speed)
        a=replace(a,request=command/(10 if model=='P' else 1),mode=mode)
        yield dict(motor=model,speed=a.speed,carrier_kHz=20*c,mode=mode,
                   request_A=a.request),stress(f.fixture(a,'moment',c),'lag')


def format_value(x):
    return float(f'{x:.9g}') if type(x) is float else x


def table(sets,program,workers):
    info,trials=zip(*sets)
    raw=f.run(trials,program=program,workers=workers)
    rows=[]
    for meta,trial,row in zip(info,trials,raw,strict=True):
        failed=bool(row['fault'])
        drop=0 if not failed else 1
        if failed:
            vals={k:'' for k in f.OUTPUT}
            err=''
            wrong=''
            row.update(vals)
        else:
            err=row['mean_A']-trial.request
            drop=int(abs(err)>(.002 if meta['motor']=='P' else .020)+.005*abs(trial.request))
            wrong=int(bool(trial.request) and trial.request*row['mean_A']<=0)
        out={**meta,'miss':drop,'wrong_sign':wrong,'mean_error_A':err,**row}
        rows.append({k:format_value(v) for k,v in out.items()})
    return rows


def summary(rows,keys):
    grouped=defaultdict(list)
    for r in rows:
        grouped[tuple(r[k] for k in keys)].append(r)
    result=[]
    for key,subset in grouped.items():
        valid=[r for r in subset if not r['fault']]
        def extreme(k):
            return max((abs(r[k]) for r in valid),default='')
        result.append(dict(**dict(zip(keys,key)), attempted=len(subset),
                refused=len(subset)-len(valid), misses=sum(r['miss'] for r in subset),
                wrong_sign=sum(r['wrong_sign'] for r in valid),
                limited=sum(bool(r['limited']) for r in valid),
                max_error_A=extreme('mean_error_A'),max_rolling_A=extreme('worst_ms_A'),
                max_phase_A=extreme('peak_A'),max_hold_fraction=extreme('hold_fraction')))
    return result


def core_tests():
    tests={}
    for key,file,c in [('current','reve/tests/current_unit.c',True),
                       ('physics','reve/tests/physics_unit.cpp',False)]:
        program,meta=build(key+'-unit',[file],c=c)
        tests[key]=dict(build=meta,text=sp.check_output([program],text=True).strip())
    return tests


def run(workers=1,record=False,raw=False):
    tests=core_tests()
    print(*[r['text'] for r in tests.values()],sep='\n',flush=True)
    program,meta=f.compile_sim()
    print('Running first comparison',flush=True)
    main=table(list(scenarios()),program,workers)
    ablation=table(list(ablate()),program,workers)
    report=summary(main,['condition','method'])
    outputs=[]
    for file,rows in [('aperture',report),('window',summary(main,['condition','carrier_kHz','method'])),
                      ('spin',summary(ablation,['motor','mode']))]:
        path=EVIDENCE/(file+'.csv')
        compare(path,csv_text(rows),record)
        outputs.append(path)
    # Keep every individual trial as a compressed text fixture. Uncompressed
    # scratch is optional. A stable line order makes comparisons reproducible.
    import gzip
    for file,rows in [('aperture',main),('spin',ablation)]:
        body=csv_text(rows)
        if raw:
            (OUT/(file+'-raw.csv')).write_text(body)
        path=EVIDENCE/(file+'-trials.csv.gz')
        compare(path,gzip.compress(body.encode(),compresslevel=9,mtime=0),record)
        outputs.append(path)
    check(len(main)==10800 and len(ablation)==1296,'grid changed')
    print(len(main),len(ablation),'rows',flush=True)
    totals=summary(main,['method'])
    for r in totals:
        print(r)
    receipt('aperture',INPUTS,dict(tests=tests,build=meta,methods=totals,
           main=len(main),ablation=len(ablation),lot='development'),record,outputs)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--raw',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
