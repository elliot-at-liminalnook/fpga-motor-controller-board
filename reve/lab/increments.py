"""V6 simulation expansion. Electrical increments, bias and switching ripple."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from functools import lru_cache
from itertools import product
import gzip
import hashlib
import io

import numpy as np
import scipy
from scipy.special import ndtr
from scipy.stats import t as student

from . import shapes as sh
from . import meter as mt
from . import sar,closed,relative
from .cohort import PLAN,rng
from .records import EVIDENCE,check,receipt,compare,csv_text

LOTS='challenge'
DEVICES=range(800,824)
SCALE={'P':5.,'H':60.}
WORK={'P':1.,'H':10.}
C=PLAN['current']
POSES=range(C['angles'])
N=C['paired_repeats']
QUANTILE=float(student.ppf(.5+.5*C['coverage'],N-1))
FRACTIONS=(0.,)+tuple(s*f for f,s in product(C['request_fraction'][1:],[-1,1]))
COMMON=[__file__,*sh.INPUTS,sh.__file__,EVIDENCE/'shapes.json','docs/rev-e/INCREMENT-TEST.md']
GATES=('stop','limited','mean_miss','band_miss','wrong')
AGG=('mean','band','peak','worst','ripple','sse','extreme','bias')


def family(index):
    return sh.FAMILIES[(index-DEVICES.start)%len(sh.FAMILIES)]


@lru_cache(maxsize=192)
def setup(model,index,temperature):
    d=sh.source(model,family(index),index,LOTS)
    fitted=sh.propose(d,LOTS,index,sh.CHOSEN)
    quiet=sh.renew(d,LOTS,index,temperature)
    actual=sar.wavefront(d,temperature)
    table=sh.path(d,actual,fitted,quiet) if quiet is not None else None
    return d,table,fitted


def angle(index,pose):
    return float((pose+rng(LOTS,index,'task',2800).random())*2*np.pi/len(POSES))


def quiet_stats(d,table,T,amps):
    """Raw static codes with Gaussian tails, without clock jitter or PWM.

    Sum all 4096 possible readings, including forbidden extremes. A Gaussian
    below-flow or overflow probability beyond machine precision reports zero.
    """
    if isinstance(d,sar.Digitizer):
        g,b=d.spec(T)
        center=amps/d.code*g+b
        edges=np.stack([sar.ladder(w) for w in d.weights(T)])
    else:
        center=d.analog(amps.reshape(1,3),T)[0]
        edges=np.arange(-2047.5,2047.)[None,:]
    prob=ndtr((edges-center[:,None])/d.short)
    mass=np.diff(prob,axis=1,prepend=0.,append=1.)
    word=table.correction
    refuse=(word==-32768)
    invalid=mass[refuse].sum()
    a=(np.arange(-2048,2048)[None,:]+word/32.)*table.code
    mu=(a*mass).sum(axis=1)
    variance=(((a-mu[:,None])**2)*mass).sum(axis=1)
    return mu,variance,float(invalid)


def ripple(sample):
    """RMS vector distance from the mean, including within-pulse variation."""
    v=2*sample['i2']/3-sample['mean']**2-sample['mean_u']**2
    check(v>=-1e-7,'impossible ripple energy')
    return np.sqrt(max(v,0.))


def measure(fn,s,path,seed):
    r=mt.simulate(fn,s,path,seed)
    out=sh.result(r,s.model,s.target)
    if r['stop']:
        out.update(bias='',ripple='')
    else:
        out.update(bias=r['mean']-s.target,ripple=ripple(r))
    return out


def grid_sample(fn,index,model,T,hz):
    d,path,fit=setup(model,index,T)
    spec=PLAN['signed_phase_peak_A'][model]
    for pose in POSES:
        a=angle(index,pose)
        vec=relative.vectors(a)
        state=replace(sh.study(d,LOTS,index,model,hz,0.),angle=a)
        gen=rng(LOTS,index,'noise',6000+int(hz)*1000+T*12+pose)
        for j,f in enumerate(FRACTIONS):
            request=SCALE[model]*f
            case=replace(state,target=request)
            seed=int(gen.bit_generator.random_raw())
            result=measure(fn,case,path,seed)
            v=dict(model=model,index=index,family=family(index),degC=T,Hz=hz,pose=pose,
                   rad=a,level=f,requested_A=request)
            v.update({k:result[k] for k in GATES+AGG+('mean_u','observed','i2','power','balance')})
            v.update(quiet_error_mA='',quiet_white_100Hz_mA='',quiet_bad='',outside_fit='')
            if path and hz==0:
                q,var,bad=quiet_stats(d,path,T,request*vec)
                err=float(q@(vec*2/3))-request
                sd=float(np.sqrt(var@(vec*2/3)**2 * (2*C['band_Hz']/1.5e6)))
                v.update(quiet_error_mA=round(err*1000,7),quiet_white_100Hz_mA=round(sd*1000,7),
                         quiet_bad=int(bad>1e-15 or abs(err)>
                           spec['absolute_A']+C['relative_error']*abs(request) or sd>spec['band_noise_A']),
                         outside_fit=int(np.max(np.abs(request*vec))>fit.span[1].min()*fit.code_A))
            yield v


def pair_summary(change,desired):
    check(desired and len(change)==N,'lost pair attempts')
    missing=sum(c is None for c in change)
    ok=sum(c is not None and c*desired>0 for c in change)
    values=dict(incomplete=missing,signs=ok,desired_mA=desired*1e3,
                change_mA='',low_mA='',high_mA='',relative='',pair_pass=0)
    if missing:return values
    mean=float(np.mean(change))
    half=float(np.std(change,ddof=1)*QUANTILE/np.sqrt(N))
    delta=abs((mean-desired)/desired)
    good=int(mean*desired>0 and abs(mean)>half and delta<=C['relative_step_error']
             and ok>=C['min_correct_signs'])
    values.update(change_mA=round(1e3*mean,6),low_mA=round(1e3*(mean-half),6),
                  high_mA=round(1e3*(mean+half),6),relative=round(delta,8),pair_pass=good)
    return values


def paired_sample(fn,index,model,T,hz,pose,bias,sign):
    d,path,_=setup(model,index,T)
    start=WORK[model]*bias
    delta=PLAN['signed_phase_peak_A'][model]['change_A']*sign
    v=dict(model=model,index=index,family=family(index),degC=T,Hz=hz,pose=pose,
           rad=angle(index,pose),bias_A=start,sign=sign)
    case=replace(sh.study(d,LOTS,index,model,hz,start),angle=v['rad'])
    run=100000+((int(hz)*100+T)*len(POSES)+pose)*8+(bias+1)*2+int(sign>0)
    gen=rng(LOTS,index,'noise',run)
    order=gen.permutation(np.tile([0,1],N//2))
    episodes=[]
    changes=[]
    raw=[]
    for j,which in enumerate(order):
        values=[None,None]
        for k in (int(which),1-int(which)):
            s=replace(case,approach=start+(1-k)*delta,target=start+k*delta)
            r=measure(fn,s,path,int(gen.bit_generator.random_raw()))
            episodes.append(r)
            if not r['stop']:values[k]=r['mean']
            raw.append(dict(repeat=j,changed=k,**{key:r[key] for key in
                            GATES+('mean','band','peak','worst','ripple','sse','bias')}))
        changes.append(None if None in values else values[1]-values[0])
    v.update(pair_summary(changes,delta))
    completed=[r for r in episodes if not r['stop']]
    for name in GATES:v['n_'+name]=sum(int(bool(r[name])) for r in episodes)
    for name in AGG:
        v['peak_'+name]=round(float(max(abs(r[name]) for r in completed)),10) if completed else ''
    # Hash all recorded episode fields on each condition. Preserve changes
    # and failure counts separately from the individual episodes.
    v['episodes_sha256']=hashlib.sha256(csv_text(raw).encode()).hexdigest()
    return v,raw


def summarize(batch,keys,step):
    groups={}
    for r in batch:
        groups.setdefault(tuple(r[k] for k in keys),[]).append(r)
    table=[]
    for group,rows in groups.items():
        def highest(name):
            valid=[abs(r[name]) for r in rows if r[name]!='']
            return round(max(valid),9) if valid else ''
        count=lambda name:sum(int(bool(r[name])) for r in rows)
        v=dict(zip(keys,group))
        if step:
            v.update(conditions=len(rows),missed=sum(1-r['pair_pass'] for r in rows),
               missing=sum(r['incomplete'] for r in rows),fewest_signs=min(r['signs'] for r in rows),
               worst_error_pct=round(100*highest('relative'),6) if highest('relative')!='' else '',
               mean_misses=sum(r['n_mean_miss'] for r in rows),
               band_misses=sum(r['n_band_miss'] for r in rows),
               max_bias_A=highest('peak_bias'),max_band_A=highest('peak_band'),
               max_ripple_A=highest('peak_ripple'))
        else:
            v.update(trials=len(rows),**{name:count(name) for name in GATES},
                     missed=sum(r['mean_miss']|r['band_miss'] for r in rows),
                     max_bias_A=highest('bias'),max_band_A=highest('band'),max_ripple_A=highest('ripple'),
                     max_ms_A=highest('worst'),peak_A=highest('peak'),
                     quiet=sum(r['quiet_bad']!='' for r in rows),quiet_misses=count('quiet_bad'),
                     outside=count('outside_fit'),max_quiet_mA=highest('quiet_error_mA'))
        table.append(v)
    return table


def run(part,record=False,workers=1):
    p,meta=mt.compile_meter()
    fn=mt.attach(p)
    step=part=='increment'
    keys=['model','Hz','degC','family']
    check(1<=workers<=4,'worker cap')
    episodes=0
    devices=list(DEVICES[:3] if step else DEVICES)
    jobs=list(product([fn],devices,SCALE,C['temperature_C'],[0,20],
                *([POSES,[0,1,-1],[-1,1]] if step else [])))
    results=[]
    detail=io.StringIO()
    def evaluate(a):
        if step:return paired_sample(*a)
        return list(grid_sample(*a))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for j,b in enumerate(pool.map(evaluate,jobs)):
            if step:
                pattern,samples=b
                results.append(pattern)
                episodes+=len(samples)
                text=csv_text(samples).splitlines()
                if j==0:detail.write('condition,'+text[0]+'\n')
                for row in text[1:]:detail.write(str(j)+','+row+'\n')
            else:
                episodes+=len(b)
                results.extend(b)
            if (j+1)%(72 if step else 24)==0:
                print(j+1,'/',len(jobs),episodes,flush=True)
    check(episodes==(155520 if step else 31104),'wrong episode count')
    paths=[]
    for key,rows in [(part,summarize(results,keys,step)),(part+'-levels',
              summarize(results,['model','Hz','bias_A' if step else 'level'],step))]:
        target=EVIDENCE/(key+'.csv')
        compare(target,csv_text(rows),record)
        paths.append(target)
    materials=[(part+'-trials',csv_text(results))]
    if step:materials.append(('increment-pairs',detail.getvalue()))
    for name,body in materials:
        target=EVIDENCE/(name+'.csv.gz')
        compare(target,gzip.compress(body.encode(),mtime=0,compresslevel=6),record)
        paths.append(target)
    summary=summarize(results,['model'],step)
    for row in summary:print(row)
    receipt(part,COMMON,dict(build=meta,scipy=scipy.__version__,numpy=np.__version__,
              devices=devices,lot=LOTS,quantile=QUANTILE if step else None,episodes=episodes,
              summary=summary),record,paths)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('part',choices=['increment','grid'])
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
