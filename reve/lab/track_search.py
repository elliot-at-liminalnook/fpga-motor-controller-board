"""Choose a causal magnetic observer without future timing or position."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import argparse

import numpy as np

from . import moving as m,coast_compare as cc,wire
from .records import check,receipt

LOT='selection'
IDS=range(2530,2538)
MOTORS=('M83','MJ','GBM','BW')
DECAYS=(.025,.05,.09,.125,.16,.2,.25,.32,.4,.5)
OPTIONS=[(0,.1),*product((1,2),DECAYS)]
IDENT={0:'difference',1:'linear',2:'quadratic'}
INPUTS=[*m.INPUTS,__file__,cc.__file__]


def run_one(lib,device,q,lot,i,condition,stress='plain',options=OPTIONS):
    sample=m.observations(device,lot,i,condition,stress)
    results=[]
    for number,(method,adjust) in enumerate(options):
        cfg=m.definition(device.m,q,method,adjust)
        output=m.decode(lib,cfg,sample.events)
        stats=m.score(device,sample,output)
        results.append(dict(index=i,motor=device.plant.machine.label,reader=q,
              motion=condition,fault=stress,method=IDENT[method],step=adjust,**stats))
    return results


def batch(args):
    fn,lib,i=args
    data=[]
    for k,q in product(MOTORS,m.USERS):
        device=m.setup(fn,k,q,LOT,i)
        for a in m.MOTIONS:data+=run_one(lib,device,q,LOT,i,a)
    return data


def report(rows,names):
    data=[]
    for tags,part in cc.group(rows,names):
        live=[x for x in part if x['usable'] and x['committed']]
        good=[x for x in part if x['within']]
        def q(c,t=.95):return cc.quantile(live,c,t)
        data.append(dict(**tags,runs=len(part),live=len(live),meets=len(good),
             early=q('early_peak'),median=q('upcoming_rms',.5),rms=q('upcoming_rms'),
             peak=q('upcoming_peak'),extreme=q('upcoming_peak',1.),
             velocity=q('speed_rms'),emf_med=q('emf_rms',.5),emf95=q('emf_rms'),
             worst_projection_loss=q('max_loss',1.)))
    return data


def select(rows):
    # Apply the moving angle screen first. Break ties with lower typical
    # phase disturbance, then the worst angle, then lower observer order.
    chosen=[]
    for _,candidates in cc.group(rows,['reader']):
        chosen.append(min(candidates,key=lambda t:(-t['meets'],-t['live'],
                   t['emf_med'] or 1e9,t['peak'] or 1e9,t['method'],t['step'])))
    return chosen


def config(choices,q):
    r=next(a for a in choices if a['reader']==q)
    return next(i for i,s in IDENT.items() if s==r['method']),r['step']


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    path,flags=wire.library()
    so,meta=m.compile_track()
    fn=wire.connect(path)
    lib=m.attach(so)
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for part in pool.map(batch,product([fn],[lib],IDS)):
            rows+=part
            print(part[0]['index'],len(rows),flush=True)
    check(len(rows)==len(m.USERS)*len(IDS)*len(m.MOTIONS)*len(MOTORS)*len(OPTIONS),'count')
    totals=report(rows,['reader','method','step'])
    chosen=select(totals)
    details=report([r for r in rows if r['method']=='difference' or
                    config(chosen,r['reader'])==(next(k for k,v in IDENT.items() if v==r['method']),r['step'])],
                   ['reader','method','step','motion'])
    files=cc.write('tracking',[('table',totals,False),('selected',chosen,False),
               ('cases',details,False),('trials',rows,True)],record)
    receipt('tracking',INPUTS,dict(encoders=flags,tracker=meta,lot=LOT,ids=list(IDS),
            configurations=chosen,options=OPTIONS,motors=MOTORS),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
