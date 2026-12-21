"""At equal electrical frequency, how much of the moving error follows the ADC?"""
import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product

import numpy as np

from . import closed
from .meter import Capture,attach,compile_meter,simulate,calibrate,INPUTS
from .records import EVIDENCE,check,compare,receipt,csv_text
from .cohort import rng

FREQ=(0,10,20,30,40,50,60,80,90,100,106.95212176,120,150,200,305.57749074)
MOTORS=('P','H','M83')
MODES=('factory','no curve','perfect ADC','no noise','no map error','phase rotation')
CASES=[(m,f,k) for m,f,k in product(MOTORS,FREQ,MODES) if m!='P' or f<=60]


def motion(model,hz):
    # job speed × motor reduction × pole pairs = electrical radians/second
    return hz*2*np.pi/{'H':56,'M83':160,'P':70/6}[model]


def one(args):
    fn,model,hz,mode,index=args
    job='P' if model=='P' else 'H'
    unit=1 if job=='P' else 10
    setup=closed.build_setting(model,index,motion(model,hz),unit,'base')
    modes=calibrate(job,'fast','selection',index,25,True)
    path=modes['fresh' if mode=='no curve' else 'recheck']
    if mode=='no noise':
        path=replace(path,physical=replace(path.physical,short=0.))
    if mode in ('perfect ADC','no map error'):
        tab=np.zeros_like(path.correction)
        tab[:,:3]=-32768
        tab[:,-2:]=-32768
        path=replace(path,actual=np.zeros_like(path.actual),correction=tab,code=path.physical.code)
        if mode=='perfect ADC':
            path=replace(path,physical=replace(path.physical,short=0.))
    if mode=='phase rotation':
        setup=replace(setup,mode=7)
    noise=int(rng('selection',index,'noise',1203).bit_generator.random_raw())
    r=simulate(fn,setup,path,noise)
    check(r['stop']==0,'refusal or saturation')
    return (model,hz,mode),dict(band=r['band']*1000,
                mean=abs(r['mean']-unit)*1000,
                variation=1000*np.sqrt(max(0,r['sse']**2-(r['mean']-unit)**2)),
                limited=r['limited'],worst=1000*r['worst'])


def run(record=False,workers=1):
    path,meta=compile_meter()
    fn=attach(path)
    rows=defaultdict(list)
    check(1<=workers<=4,'threads')
    with ThreadPoolExecutor(max_workers=workers) as pool:
        jobs=[(fn,*c,i) for c in CASES for i in closed.INDICES]
        for key,sample in pool.map(one,jobs):
            rows[key].append(sample)
    table=[]
    check(len(rows)==len(CASES),'cases')
    for (m,hz,mode),arr in rows.items():
        check(len(arr)==16,'device count')
        bound=1 if m=='P' else 10
        item={'drive':m,'electrical_Hz':hz,'study':mode,'limited':sum(bool(x['limited']) for x in arr),
              'band_failed':sum(x['band']>bound for x in arr)}
        for k in ['mean','band','variation','worst']:
            x=np.array([r[k] for r in arr])
            item['median_'+k+'_mA']=round(float(np.median(x)),6)
            item['max_'+k+'_mA']=round(float(x.max()),6)
        table.append(item)
        if mode=='factory':
            print(m,hz,item['band_failed'],item['median_band_mA'],item['median_variation_mA'])
    output=EVIDENCE/'matched.csv'
    compare(output,csv_text(table),record)
    receipt('matched',[*INPUTS,closed.__file__,__file__,EVIDENCE/'closed.json'],
        dict(cases=len(jobs),build=meta,lot='selection',devices=list(closed.INDICES)),
        record,[output])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
