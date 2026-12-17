"""Independent low-load reading reveals the length of the pad's soft approach."""
from __future__ import annotations
from dataclasses import replace
import argparse
import numpy as np
from . import panel as H,study as T,diagnosis as D,coach as C,assembly as A,installed as I

LIMIT=.000470
GRID=(.90,1.,1.10,1.20,1.30,1.35,1.40,1.45,1.50,1.60,1.70,1.85,2.,2.25)
SEED=831422913


def intercept(low,high):
    # Extrapolate the two points (F,d1) and (3F,d3). The spring's
    # incremental slope above engagement cancels.
    return (3.*low-high)/2.


def require_depth(o,s):
    d=C.decide(o,s,'physics')
    a=d.action
    d.seconds[a==D.READY]+=1.2
    estimate=intercept(o['light'],o['loaded'])
    a[(a==D.READY)&(~np.isfinite(estimate)|~np.isfinite(o['light']))]=D.STOP
    a[(a==D.READY)&((estimate>LIMIT)|(estimate<-.00010))]=D.PAD
    return d


def read(b,z,m,f,s,common=0.,bias_mm=0.):
    o=C.witness(b,z,m,f,s,'physics',common,bias_mm)
    load=D.REFERENCE*(1.+z['jig']+.0005*b.normal(849,renew=True))
    web=104.01444*m['firmness']
    gap=m['face_knee']
    displacement=np.minimum(load/web,gap+(load-web*gap)/(web+m['face_k']))
    o['light']=displacement*(1.+z['tool_error'])+bias_mm*.001+.000040*b.normal(851,renew=True)
    return o


def evaluate(b,z,m,f,s,w,common=0.,bias_mm=0.):
    d=require_depth(read(b,z,m,f,s,common,bias_mm),s)
    return d,C.score(m,f,d,w)


def check(b,s,w,method,**kw):
    values,(z,m,f),(z1,m1,f1)=C.run(b,s,w,method,**kw)
    q=C.R.table(values,b)
    for k,t in (('initial',m),('final',m1)):
        x=values[k]
        q[k].update(reasons={key:int((x['miss']&~t[key]).sum()) for key in A.CHECKS})
    a=values['final']
    o=C.witness(replace(b,episode=b.episode+1),z1,m1,f1,s,'physics')
    d=C.decide(o,s,'physics')
    q['upper_only']=int((values['attempt']&a['false_hold']&(d.action==D.PAD)&
                         (d.scale*o['compress']>18500.)).sum())
    rate=I.Budget(station=method,route=s.name)
    c=I.quote(rate,q)
    stocked=I.quote(replace(rate,coverage=.99),q)
    q.update(cost=c['installed'],minutes=c['minutes'],stocked=stocked['installed'],
             inventory=c['outcomes']['starts'],coverage=c['outcomes']['with_stock'])
    return q


def try_grid(n):
    # Rank by correct releases, explicitly penalizing missed faults.
    # Take a broad usable region to the paired trials, not the highest
    # observed point alone. No paired object data in this calculation.
    b=A.shop.Batch(SEED,n)
    alternatives=dict()
    for label in ('chosen','pivot','rack','remote','default','rounded'):
        s=H.recipe(label).layout
        alternatives[label]=check(b,s,A.World(),'physics')
    for scale in GRID:
        s=replace(H.recipe('rounded').layout,normal_scale=scale)
        for method in ('physics','depth'):
            key=f'{scale:.2f} {method}'
            alternatives[key]=check(b,s,A.World(),method)
    return alternatives


def report(q):
    print('initial, final, misses, false refusals, upper gate, unsafe, system48, time and cost')
    for k,v in q.items():
        a=v['final']
        print(k,v['initial']['good'],a['good'],a['miss'],a['false_hold'],v['upper_only'],a['unsafe'],
              a['system48'],round(v['minutes'],2),v['cost'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    args=p.parse_args()
    stats=try_grid(250)
    T.check_or_save(T.EVIDENCE/'depth.json',T.pack(stats),args.record)
    report(stats)
