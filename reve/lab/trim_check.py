"""Use three corrected, synchronized phase streams to propose a gain check."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
import argparse
import ctypes as ct
import gzip

import numpy as np

from . import voltage_check as vc,shapes as sh,increments as inc,meter,sar
from ..controller import trim,identify
from .cohort import rng,PLAN
from .compile import build
from .records import EVIDENCE,OUT,check,compare,csv_text,receipt

SRC='reve/lab/phase_probe.cpp'
INPUTS=[SRC,__file__,*vc.INPUTS,trim.__file__,EVIDENCE/'voltage-check.json',
        EVIDENCE/'voltage-stress.json','docs/rev-e/TRIM-TEST.md']
TEMP=(0,60,42)
LOT='challenge'
DEVICES=range(1700,1718)
MODES=('station25','working','large','temperature','fresh','polluted')
POSES=(0,4,8)


def compile_probe():
    return build("phase_probe",[SRC],shared=True)


def probe(program=None):
    lib=ct.CDLL(str(program or OUT/'bin/phase_probe.so'))
    fn=lib.three_phase
    measure=meter.attach(program or OUT/'bin/phase_probe.so')
    fn.argtypes=measure.argtypes[:9]
    fn.restype=ct.c_int
    return fn,measure


def record_phases(fn,t,path,seed):
    a=t.args(path.physical,path.code)
    b=path.actual
    q=path.correction
    y=np.full((2000,3),np.nan)
    c=fn(a,a.size,b,b.size,q,q.size,seed,y,y.size)
    check(c>=0,'record configuration')
    if c:raise identify.Refusal('Truncated or limited observation.')
    check(np.isfinite(y).all(),'missing phase reading')
    return y


def interpolate(a,b,T):
    # Endpoints keep their measured slopes and curves. The zero at the
    # requested temperature is independently observed in every method.
    fraction=T/60.
    def mix(x,y):
        return x+(y-x)*fraction
    maps=tuple(replace(x,correction=mix(x.correction,y.correction))
               for x,y in zip(a.maps,b.maps,strict=True))
    return replace(a,maps=maps,slopes=mix(a.slopes,b.slopes))


def record(fn,d,i,lot,T,model,base,top):
    t=sh.study(d,lot,i,model,20.,-.50*inc.SCALE[model] if top else inc.WORK[model],run=781+int(top))
    seed=int(rng(lot,i,'noise',90230+T*2+int(top)).bit_generator.random_raw())
    return record_phases(fn,t,base,seed)


def levels(job):
    return (0.,)+tuple(s*x for x in [PLAN['signed_phase_peak_A'][job]['change_A'],
                        *[a*inc.SCALE[job] for a in (.1,.5,1.)]] for s in [-1.,1.])


def bundle(fn,i,model,lot=LOT):
    family=sh.FAMILIES[(i-DEVICES.start)%3]
    d=sh.source(model,family,i,lot)
    fit={T:vc.attempt(vc.fit,d,i,T,lot) for T in (25,*TEMP)}
    for T in TEMP:
        off=vc.attempt(vc.s.dark,d,lot,i,T)
        current=sar.wavefront(d,T)
        def deploy(fit_result):
            return vc.attempt(vc.deploy,d,fit_result,off,current)
        interpolation=interpolate(fit[0],fit[60],T) if fit[0] and fit[60] else None
        table={'station25':deploy(fit[25]),'fresh':deploy(fit[T]),
               'temperature':deploy(interpolation)}
        phase=table['station25']
        methods={}
        rows=[]
        span=d.code*2048
        for name in ('working','large','polluted'):
            row=dict(model=model,index=i,converter=family,degC=T,method=name,accepted=0,why='',
                     u_ppm='',v_ppm='',w_ppm='',rms_mA='',worst_difference_ppm='',condition='')
            table[name]=None
            try:
                if phase is None:raise identify.Refusal('No station or quiet reading.')
                top=name!='working'
                if top not in methods:methods[top]=record(fn,d,i,lot,T,model,phase,top)
                y=methods[top]
                if name=='polluted':
                    # An identical pickup is invisible in the two-axis
                    # projection. A misleading failure of current balance.
                    y=y+.001*y[:,0,None]
                z=trim.analyze(y,span)
                table[name]=vc.deploy(d,z.propose(fit[25]),off,current)
                row.update(accepted=1,u_ppm=z.correction[0]*1e6,v_ppm=z.correction[1]*1e6,
                           w_ppm=z.correction[2]*1e6,rms_mA=z.rms_A*1e3,
                           worst_difference_ppm=z.disagreement*1e6,condition=z.condition)
            except identify.Refusal as exc:
                row['why']=str(exc)
            rows.append(row)
        yield d,T,family,table,rows


def block(args):
    ((fn,measure),i,model)=args
    rows=[]
    training=[]
    for d,T,family,paths,items in bundle(fn,i,model):
        training+=items
        gen=rng(LOT,i,'noise',35020+T)
        for pose,hz,level in product(POSES,(0,20),levels(model)):
            t=replace(sh.study(d,LOT,i,model,hz,level),angle=inc.angle(i,pose))
            seed=int(gen.bit_generator.random_raw())
            for mode in MODES:
                r=inc.measure(measure,t,paths[mode],seed)
                rows.append(dict(model=model,index=i,converter=family,degC=T,Hz=hz,pose=pose,
                    method=mode,request_A=level,**{n:r[n] for n in inc.GATES+inc.AGG}))
    return training,rows


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    program,meta=compile_probe()
    f=probe(program)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        jobs=product([f],DEVICES,['P','H'])
        fit,rows=[],[]
        for n,(a,b) in enumerate(pool.map(block,jobs)):
            fit+=a
            rows+=b
            if (n+1)%4==0:print(n+1,len(rows),flush=True)
    check(len(rows)==34992 and len(fit)==324,'coverage')
    outputs=[]
    for label,data in [('fit',fit),('summary',vc.group(rows,['model','method','degC'])),
                       ('levels',vc.group(rows,['model','method','request_A']))]:
        path=EVIDENCE/('trim-'+label+'.csv')
        compare(path,csv_text(data),record)
        outputs.append(path)
    path=EVIDENCE/'trim-trials.csv.gz'
    compare(path,gzip.compress(csv_text(rows).encode(),compresslevel=6,mtime=0),record)
    summary=vc.group(rows,['method'])
    for r in summary:print(r)
    receipt('trim',INPUTS,dict(lot=LOT,build=meta,summary=summary,devices=list(DEVICES)),
            record,[*outputs,path])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--workers',type=int,default=1)
    run(**vars(p.parse_args()))
