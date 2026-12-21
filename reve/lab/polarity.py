"""Synthetic independent line and direction challenges including shared faults."""
import argparse
from dataclasses import replace
from itertools import product
from concurrent.futures import ThreadPoolExecutor
import json

import numpy as np

from revd.market.refresh import parse

from ..controller import consistency as cs,coast,identify,registration
from . import coordinate as cd,gate_check as gc,wire,coast_compare as cc,openrotor as p
from .sources import verify,CACHED
from .records import check,EVIDENCE,receipt,canonical,compare

LOT='challenge'
IDS=range(2490,2498)
CASES=('plain','invert','scale','wrong_mark','mirror','throughput','stale','loose',
       'shared','bypass','shared_scale','common_orientation','after','changed_path','silent_cross')
PRICE=EVIDENCE/'polarity-stock.json'
INPUTS=[*cd.INPUTS,__file__,cd.__file__,cs.__file__,EVIDENCE/'coordinate.json',
        EVIDENCE/'polarity-sources.json','revd/market/refresh.py']
FRAME='phase-meter'
SERIAL=1703


def stock(local,record):
    refs=verify('polarity',local=local or record)['sources']
    if local or record:
        parts={}
        for k,mpn,code in [('ej3025e','REF3025EAIDBZR','C53222239'),('ej3025','REF3025AIDBZT','C96625')]:
            q=dict(code=code,mpn=mpn,maker='Texas Instruments')
            x=parse((CACHED/(k+'.html')).read_bytes(),q)
            parts[k]=dict(**q,**x)
        compare(PRICE,canonical(parts),record)
    data=json.loads(PRICE.read_text())
    for k,r in data.items():check(r['sha256']==refs[k]['sha256'],'invalid sourcing')
    return data


def fixture(dev,i,j,kind,lot=LOT):
    # Generate actual potential patterns. No energized winding is connected.
    g=p.rng(lot,i,'electronics',14220)
    z=p.rng(lot,i,'noise',14200+j)
    token=SERIAL+j
    order=list(map(int,p.rng(lot,i,'calibration',14200+j).permutation(8)))
    sources=g.uniform(.999,.999+2.e-3)*2.50
    if kind=='shared_scale':sources/=.87
    high=np.asarray([[a%2,a//2%2,a//4] for a in order],float)
    base=high*sources+g.uniform(-.001,.001,(8,3))
    if kind=='shared':base=sources-base
    if kind=='loose':base[:,1]=0.
    if kind=='throughput':base[:,0]*=.95
    physical=base-np.roll(base,-1,axis=1)
    scale=dev.scale
    if kind=='bypass':scale=-scale
    if kind=='changed_path' and j==1:scale=scale[[2,0,1]]*-1.
    readings=p.digitize(np.repeat(physical[:,None,:],32,axis=1),dev.interface,scale,
                    dev.offset,z)
    if kind=='stale' and j==1:token-=1
    return cs.Voucher(FRAME,token,tuple(order),readings,True)


def simulate(fn,i,key,reader,kind,lot=LOT):
    defect={'shared':'invert','bypass':'invert','shared_scale':'scale',
            'common_orientation':'wrong_mark'}.get(kind,kind)
    d,t,_=cd.assembly(fn,lot,i,key,reader,defect)
    n,gap,h=cd.GEOMETRY
    poses=[]
    for j,pos in enumerate((gap,gc.B)):
        a=gc.sample(fn,lot,i,reader,n,pos,h,'plain',sensor=d.sensor,pose=j)
        if kind in ('mirror','common_orientation'):
            a=(*a[:2],[replace(t,first=t.second,second=t.first) for t in a[2]],*a[3:])
        poses.append((cs.repeat.check_interval(a[2],a[4]),a[2],a[4]))
    original=registration.register(t,d.case,poses[0][0],poses[1][0])
    model=original.model
    witness=[fixture(d,i,j,kind,lot) for j in range(2)]
    first=original.warning(d.case)
    try:
        cs.verify(*witness,SERIAL,FRAME,model,poses)
    except identify.Refusal as exc:
        reason=str(exc)
    else:reason=''
    # Independent absolute witness position at setup. Never supply this
    # stored ground-truth motor angle to the proposal.
    origin=d.sensor.zero
    # Two faults after station approval explicitly evade a valid setup.
    if kind=='after':d=replace(d,sensor=replace(d.sensor,zero=d.sensor.zero+.9))
    if kind=='silent_cross':d=replace(d,machine=replace(d.machine,order=-d.machine.order))
    real=p.score(d,model)
    effect=cd.reciprocity.physical(d,model,'magnitude',0)
    proposed=int(not first and not reason)
    good=real['credible']
    joint=abs(p.delta(d.sensor.zero,origin))/p.RAD
    return dict(index=i,motor=key,reader=reader,condition=kind,model=int(not first),
       proposed=proposed,reason=first or reason,good=proposed*good,wrong=proposed*(1-good),
       moved_zero=joint,stale_zero=int(proposed and joint>.15),
       denied_usable=int(good and not proposed),peak_deg=real['angle_peak_deg'],
       scale_pct=real['actual_scale_error_pct'],delivered_pct=100+effect['bias_pct'])


def batch(arg):
    fn,i=arg
    return [simulate(fn,i,*port,kind) for port,kind in product(cd.PORTS,CASES)]


def report(data):
    rows=[]
    for key,g in cc.group(data,['condition']):
        total=lambda n:sum(d[n] for d in g)
        base=[d for d in g if d['proposed']]
        rows.append(dict(**key,attempts=len(g),prior=total('model'),issued=total('proposed'),
                         moved_reference=total('stale_zero'),
                         correct=total('good'),bad=total('wrong'),withheld_fit=total('denied_usable'),
                         torque_med=cc.quantile(base,'delivered_pct',.5,False),
                         scale95=cc.quantile(base,'scale_pct'),angle95=cc.quantile(base,'peak_deg')))
    return rows


def run(record=False,local=False,workers=1):
    check(1<=workers<=4,'workers')
    data=stock(local,record)
    lib,meta=wire.library()
    fn=wire.connect(lib)
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for segment in pool.map(batch,product([fn],IDS)):
            rows+=segment
            print(segment[0]['index'],len(rows),flush=True)
    check(len(rows)==len(IDS)*len(CASES)*len(cd.PORTS),'case coverage')
    paths=cc.write('polarity',[('tests',report(rows),False),('trials',rows,True)],record)
    receipt('polarity',INPUTS,dict(build=meta,lot=LOT,devices=list(IDS),cases=CASES,ports=cd.PORTS),
            record,[PRICE,*paths])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--local',action='store_true')
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
