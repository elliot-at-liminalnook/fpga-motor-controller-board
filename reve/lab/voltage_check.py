"""Cross-check three current setup strategies on new winding experiments."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
import gzip
import json
import argparse
import numpy as np

from ..controller import station,identify
from . import voltage_search as s
from . import increments as inc
from . import voltage as v
from . import shapes as sh
from . import sar,meter
from .cohort import rng,PLAN
from .records import check,csv_text,EVIDENCE,compare,receipt

WITNESS=EVIDENCE/'voltage-search.json'
INPUTS=[*s.INPUTS,*inc.COMMON,inc.__file__,s.__file__,WITNESS,__file__]
RECIPE=s.Recipe(16,2.,'common',1)
LOT='challenge'
DEVICES=range(1600,1618)
MODES=('current','initial','retake','repeat')
ADVERSE=('hold','skew','spike','level')


def family(i):
    return sh.FAMILIES[(i-DEVICES.start)%3]


def environment(index):
    return v.Errors(voltage=.002 if index%2 else -.002)


def fit(d,index,T,lot=LOT,e=None,bank=v.Bank(),recipe=RECIPE,err=None,variation=.00002):
    maps,res=s.curves(d,lot,index,recipe,T=T,e=e or environment(index),parts=bank)
    amp=s.amp(d,lot,index,T,recipe.amplitudes,err=err,variation=variation)
    return station.scale(maps,amp,d.code,res)


def attempt(fn,*args,**kwargs):
    try:return fn(*args,**kwargs)
    except identify.Refusal:return None


def deploy(d,lut,off,actual):
    if lut is None or off is None:return None
    return meter.Path(d,actual,lut.table(off),d.code)


def setups(d,index,warm,temps=(25,0,60)):
    current=sh.propose(d,LOT,index,sh.CHOSEN)
    for T in temps:
        measured=attempt(s.dark,d,LOT,index,T)
        front=sar.wavefront(d,T)
        old=sh.renew(d,LOT,index,T)
        new=warm if T==25 else attempt(fit,d,index,T)
        # This comparison needs the new voltage map but no anchor at the
        # test temperature. Do not use new anchor availability as a condition.
        if T==25:
            retake=warm
        else:
            updated=attempt(s.curves,d,LOT,index,RECIPE,T=T,e=environment(index))
            retake=(replace(warm,maps=updated[0],residual=updated[1])
                    if warm and updated else None)
        yield T,dict(current=sh.path(d,front,current,old) if old is not None else None,
             initial=attempt(deploy,d,warm,measured,front),
             retake=attempt(deploy,d,retake,measured,front),
             repeat=attempt(deploy,d,new,measured,front))


def block(args):
    fn,index,model=args
    job='P' if model=='P' else 'H'
    d=sh.source(job,family(index),index,LOT)
    fit25=attempt(fit,d,index,25)
    rows=[]
    for T,choices in setups(d,index,fit25,(25,) if model=='M83' else (25,0,60)):
        # Current and voltage measurements on each path are co-located
        # but the fit parameters never cross into the winding oracle.
        if model!='M83':
            for hz in [0,20]:
                for pose in inc.POSES:
                    case=replace(sh.study(d,LOT,index,model,hz,0.),angle=inc.angle(index,pose))
                    gen=rng(LOT,index,'noise',6000+int(hz)*1000+T*12+pose)
                    for f in inc.FRACTIONS:
                        request=f*inc.SCALE[model]
                        seed=int(gen.bit_generator.random_raw())
                        t=replace(case,target=request)
                        for k in MODES:
                            r=inc.measure(fn,t,choices[k],seed)
                            rows.append(dict(model=model,index=index,converter=family(index),
                              degC=T,Hz=hz,pose=pose,level=f,method=k,condition='base',
                              request_A=request,**{n:r[n] for n in inc.GATES+inc.AGG}))
        if T!=25:continue
        # Additional faults. Test at same 20 Hz and also at high shaft speed.
        high=dict(P=20*7/(2*np.pi),H=96*7/(2*np.pi),M83=96*20/(2*np.pi))[model]
        for k,(f,hz,condition) in enumerate(product([-1.,1.],[20.,high],['control',*ADVERSE])):
            request=f*PLAN['signed_phase_peak_A'][job]['change_A']
            # Pair observations within each disturbance group.
            pair=k//(1+len(ADVERSE))
            t=sh.study(d,LOT,index,model,hz,request,'base' if condition=='control' else condition,
                       run=3200+pair)
            seed=int(rng(LOT,index,'noise',43016+pair).bit_generator.random_raw())
            sample=meter.simulate(fn,t,choices['initial'],seed)
            r=sh.result(sample,job,request)
            r.update(bias='' if r['stop'] else sample['mean']-request,
                     ripple='' if r['stop'] else inc.ripple(sample))
            rows.append(dict(model=model,index=index,converter=family(index),
                     degC=T,Hz=hz,pose=-1,level=f,method='initial',condition=condition,
                     request_A=request,**{n:r[n] for n in inc.GATES+inc.AGG}))
    return rows


def group(rows,keys):
    groups={}
    for r in rows:
        groups.setdefault(tuple(r[k] for k in keys),[]).append(r)
    output=[]
    for k,b in groups.items():
        finished=[r for r in b if not r['stop']]
        index={r['index'] for r in b}
        failed=[r for r in b if r['mean_miss'] or r['band_miss']]
        def peak(item):
            return round(1000*max(abs(r[item]) for r in finished),7) if finished else ''
        output.append(dict(**dict(zip(keys,k)),trials=len(b),stopped=len(b)-len(finished),
                      limited=sum(r['limited']!=0 for r in finished),
                      miss_mean=sum(r['mean_miss'] for r in b),
                      miss_band=sum(r['band_miss'] for r in b),miss_either=len(failed),
                      wrong=sum(r['wrong'] for r in finished),all_ids=len(index),
                      missed_ids=len({r['index'] for r in failed}),
                      worst_mean_mA=peak('bias'),worst_band_mA=peak('band'),
                      worst_ms_mA=peak('worst'),peak_ripple_mA=peak('ripple')))
    return output


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    check(RECIPE.key()==json.loads(WITNESS.read_text())['results']['prioritized']['key'],
          'selection mismatch')
    program,meta=meter.compile_meter()
    fn=meter.attach(program)
    rows=[]
    jobs=list(product([fn],DEVICES,['P','H','M83']))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for n,r in enumerate(pool.map(block,jobs)):
            rows.extend(r)
            if (n+1)%3==0:print(n+1,len(jobs),len(rows),flush=True)
    base=[r for r in rows if r['condition']=='base']
    adverse=[r for r in rows if r['condition']!='base']
    check(len(base)==93312 and len(adverse)==1080,'coverage')
    overall=group(base,['method'])
    for r in overall:print(r)
    record_files=[]
    for key,b,by in [('voltage-check',base,['model','method','degC']),
                     ('voltage-check-level',base,['model','method','Hz','level']),
                     ('voltage-check-family',base,['converter','method','degC']),
                     ('voltage-noise',adverse,['model','Hz','condition'])]:
        path=EVIDENCE/(key+'.csv')
        compare(path,csv_text(group(b,by)),record)
        record_files.append(path)
    path=EVIDENCE/'voltage-check-trials.csv.gz'
    compare(path,gzip.compress(csv_text(rows).encode(),compresslevel=6,mtime=0),record)
    receipt('voltage-check',INPUTS,dict(build=meta,devices=list(DEVICES),lot=LOT,
            summary=overall,adverse=group(adverse,['condition'])),record,[*record_files,path])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
