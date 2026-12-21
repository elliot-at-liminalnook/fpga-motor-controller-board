"""Challenge equal-temperature calibration using a single hot shunt."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
import argparse
import numpy as np

from . import trim_check as tc,instrument as inst
from .cohort import rng,PLAN
from .records import EVIDENCE,check,compare,csv_text,receipt
from ..controller import thermal

vc=tc.vc
TEMP=42
LOT='challenge'
DEVICES=range(1750,1762)
DIFF=(0,3.5,7,11,15)
MODES=('board','adjacent','delayed')
INPUTS=[*tc.INPUTS,__file__,thermal.__file__,EVIDENCE/'trim.json']


def bound(job):
    tcr=inst.SHUNT_TCR[job]
    current=tc.inc.SCALE[job]
    band=PLAN['signed_phase_peak_A'][job]['band_noise_A']
    g=band*3*np.sqrt(2)/current
    return dict(full_A=current,ppm_per_K=tcr,allowed_ppm=g*1e6,allowed_K=g*1e6/tcr)


def measure(i):
    # Independent thermometer errors. The delayed case is a stale estimate
    # halfway through a preceding transient, before the present reading.
    gen=rng(LOT,i,'observer',96080)
    return gen.uniform(-2.,2.,3)


def unit(args):
    fn,job,i=args
    family=tc.sh.FAMILIES[(i-DEVICES.start)%3]
    d=tc.sh.source(job,family,i,LOT)
    ppm=inst.SHUNT_TCR[job]
    resistor=np.array([1.,-.70,0.])*ppm*1e-6
    converter=rng(LOT,i,'drift',11092).uniform(-26e-6,26e-6,3)
    d=replace(d,gain_temp=resistor+converter)
    a,b=[vc.attempt(vc.fit,d,i,t,LOT) for t in (0,60)]
    dark=vc.attempt(vc.s.dark,d,LOT,i,TEMP)
    rows=[]
    for diff in DIFF:
        shift=np.array([diff,0.,0.])
        probe=measure(i)
        real=replace(d,gain=d.gain+resistor*shift)
        actual=tc.sar.wavefront(real,TEMP)
        nearby=dict(board=TEMP+0*shift,adjacent=TEMP+shift+probe,delayed=TEMP+shift*.5+probe)
        paths={}
        for mode,observed in nearby.items():
            profile=vc.attempt(thermal.between,a,b,TEMP,observed) if a and b else None
            paths[mode]=vc.attempt(vc.deploy,real,profile,dark,actual)
        gen=rng(LOT,i,'noise',93740)
        for pose,sign in product(tc.POSES,[-1.,1.]):
            req=tc.inc.SCALE[job]*sign
            case=replace(tc.sh.study(real,LOT,i,job,20.,req),angle=tc.inc.angle(i,pose))
            seed=int(gen.bit_generator.random_raw())
            for mode in MODES:
                r=tc.inc.measure(fn,case,paths[mode],seed)
                rows.append(dict(model=job,index=i,converter=family,method=mode,extra_K=diff,
                    indicated_K=float(nearby[mode][0]-TEMP),pose=pose,request_A=req,
                    **{k:r[k] for k in tc.inc.GATES+tc.inc.AGG}))
    return rows


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    program,build=tc.meter.compile_meter()
    f=tc.meter.attach(program)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        jobs=product([f],('P','H'),DEVICES)
        rows=[r for b in pool.map(unit,jobs) for r in b]
    groups=vc.group(rows,['model','extra_K','method'])
    check(len(rows)==2160 and len(groups)==30,'coverage')
    result=dict(devices=list(DEVICES),lot=LOT,assumptions={j:bound(j) for j in ['P','H']},
                build=build,summary=vc.group(rows,['method']))
    paths=[]
    for label,data in [('thermal-trim',groups),('thermal-trim-trials',rows)]:
        path=EVIDENCE/(label+'.csv')
        compare(path,csv_text(data),record)
        paths.append(path)
    print(result['assumptions'])
    receipt('thermal-trim',INPUTS,result,record,paths)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--workers',type=int,default=1)
    run(**vars(p.parse_args()))
