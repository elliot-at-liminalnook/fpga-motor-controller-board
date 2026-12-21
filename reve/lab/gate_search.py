"""Select an optical geometry on matched but unknown printed and sensed marks."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import argparse

import numpy as np

from ..controller import marks
from . import optical as o,coast_compare as cc,wire
from .records import EVIDENCE,check,receipt

INPUTS=[*o.INPUTS,__file__,cc.__file__]
LOT='selection'
IDS=range(2310,2334)
SLOTS=(24,48,96)
LAYOUTS=(30.,60.,90.)
ORDERS=(2,4,6)


def spacing(order,tol=1.5):
    data=[]
    for gap in np.arange(200,1701)*.1:
        # The worst gain over a bounded interval occurs at an endpoint
        # or a zero of one of the angular modes.
        low=(gap-tol)*o.A
        high=(gap+tol)*o.A
        k=np.arange(1,order+1)
        zero=np.any(np.ceil(k*low/o.TURN)<=np.floor(k*high/o.TURN))
        value=0. if zero else min(marks.quality(low,order),marks.quality(high,order))
        data.append(dict(orders=order,angle_deg=round(gap,2),tolerance_deg=tol,
            nominal=marks.quality(gap*o.A,order),worst=float(value)))
    best=max(data,key=lambda r:(r['worst'],-r['angle_deg']))
    return best['angle_deg'],data


def assemble(fn,i,head,slots,angle,lot=LOT,fault='plain',build=o.Build(),
             orders=ORDERS,primary=True,rate=o.RATE):
    d=o.turnset(fn,lot,i,head,slots,angle*o.A,build,fault=fault,rate=rate)
    rows=[]
    for n in orders:
        setup=(*d[:-1],replace(d[-1],order=n))
        for method in (('pitch','pair') if primary else ('pair',)):
            out,_=o.evaluate(setup,lot,i,method)
            rows.append(dict(index=i,encoder=head,marks=slots,target=angle,order=n,
                      condition=fault,**out))
    return rows


def batch(args):
    fn,i,best=args
    # Rotate the reader for each new assembly. A repeated layout is not
    # a new device. All 24 are covered for every candidate and model.
    head=o.READERS[(i-IDS[0])%len(o.READERS)]
    return [r for n in SLOTS for gap in (best,*LAYOUTS)
            for r in assemble(fn,i,head,n,gap) if gap==best or r['method']=='pair']


def stats(data,names):
    ans=[]
    for params,group in cc.group(data,names):
        deliberate=[q for q in group if q['issued']]
        estimated=[q for q in group if q['fitted']]
        base=lambda s,q=.95:cc.quantile(estimated,s,q)
        chosen=lambda s,q=.95:cc.quantile(deliberate,s,q)
        ans.append(dict(**params,attempts=len(group),fits=len(estimated),issued=len(deliberate),
                accepted_good=sum(r['accepted_good'] for r in group),
                accepted_bad=sum(r['accepted_bad'] for r in group),
                refused_known_good=sum(r['refused_good'] for r in group),
                not_identified=sum(not r['fitted'] for r in group),
                bad_pair=sum(bool(r['mismatch']) for r in group),
                geometry_failed=sum(r['available_um']<250 or r['air_um']<=0 for r in group),
                raw_med=base('raw',.5),after_med=base('rms',.5),rms95=base('rms'),
                admitted_rms95=chosen('rms'),max_admitted=chosen('worst',1.),
                noise_rms95=chosen('noise_rms'),validation95=chosen('held')))
    return ans


def select(table):
    eligible=[r for r in table if r['issued']>=.8*r['attempts']]
    check(len(eligible)>0,'all refused')
    return min(eligible,key=lambda r:(r['accepted_bad'],-r['accepted_good'],r['max_admitted'],
                                    r['marks'],r['order']))


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    best,envelope=spacing(6)
    physics=[]
    for order in range(1,11):
        x,row=spacing(order)
        physics.append(max(row,key=lambda r:r['worst']))
    path,flags=wire.library()
    fn=wire.connect(path)
    data=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for part in pool.map(batch,[(fn,i,best) for i in IDS]):
            data+=part
            print(part[0]['index'],len(data),flush=True)
    check(len(data)==len(IDS)*len(ORDERS)*len(SLOTS)*(len(LAYOUTS)+2),'attempts')
    table=stats(data,['method','marks','target','order'])
    selected=select(table)
    files=cc.write('optical',[('search',table,False),('gain',envelope,False),
             ('placement',physics,False),('trials',data,True)],record)
    print(selected)
    receipt('optical',INPUTS,dict(ids=list(IDS),lot=LOT,build=flags,selected=selected,
               modeled_gap=best,positions=len(envelope)),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
