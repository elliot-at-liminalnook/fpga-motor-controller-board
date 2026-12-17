"""Check creeping contacts against the damping intervention on new objects."""
from __future__ import annotations
from dataclasses import replace
import argparse
import numpy as np
from . import recovery as R,study as T,shear as S,fixture as F
from revc.force.affordable import pairs as P

SEED=801738613
# Same response for every material. The 1 kHz detector sees only delayed
# noisy readings and has no information about friction or the object.
CONFIG=replace(R.FIRST,drag=0.)
SCHEDULE=440.
DESIGN=R.STAGED
SETS=[(n,b) for n in S.LAYERS for b in (1.,4.,1.e5)]+[('linear',2.),('linear',12.)]


def inputs(index,design=DESIGN,seed=SEED):
    return [R.inherited(R.J.sample(seed,j),design)[0] for j in [2*index,2*index+1]]


def options(name,b,policy=CONFIG):
    if name=='linear': return dict(settings=replace(policy,drag=b))
    return dict(settings=policy,layer=S.LAYERS[name],object_ratio=b)


def run(ps,i,name,b,refine,seed=SEED,policy=CONFIG,rate=SCHEDULE):
    o=P.bank(seed)
    target=4.7+1.2*((37*i+11)%101)/100.
    fraction=min(1.,o['m'][i]*9.80665/(target*sum(o['mu'][i])))
    args=options(name,b,policy)
    z=F.grip(ps,i,seed,refine=refine,rate=rate,**args)
    y=F.grip(ps,i,seed,refine=refine,drop=fraction,rate=rate,**args)
    r=P.traction(y,z)
    T.require(max(np.abs(y.balance))<1.e-7 and max(np.abs(z.balance))<1.e-7,
              'vertical energy residual')
    x=float(max(abs(y.padL).max(),abs(y.padR).max()))
    layer=args.get('layer')
    return dict(r,drop=float(fraction),rescue=int(r['moved'] and r['success'] and r['detected']),
        detected_win=int(r['detected'] and r['success']),carry=P.carry(z)['success'],
        hold_mm=float(y.height[P.EVENT-1]*1000),min_mm=float(min(y.height[P.EVENT:])*1000),
        max_mm=x*1000.,strain=x*1000./layer.thick_mm if layer else None,
        heat_mJ=float(y.loss[-1]*1000.),artificial_mJ=float(y.integrator[-1]*1000.),
        speed_mm_s=float(abs(y.speed[P.EVENT+5000:]).max()*1000.))


def trial(item):
    i,config=item
    ps=inputs(i)
    rows=[]
    for name,b,refine in config:
        ident=dict(pair=i,layer=name,value=b,refine=refine)
        try:
            rows.append(ident|run(ps,i,name,b,refine))
        except (ValueError,RuntimeError,FloatingPointError) as e:
            rows.append(ident|dict(exception=str(e)))
    return rows


def summary(rows):
    print('layer ratio bad moved lift detected-win rescued over-stroke trips over-force over-2mm median-strain')
    for name,b in SETS:
        z=[x for x in rows if x['layer']==name and x['value']==b and x['refine']==1]
        a=[x for x in z if 'exception' not in x]
        if not z: continue
        print(name,b,len(z)-len(a),*(sum(x[t] for x in a) for t in ('moved','carry','detected_win','rescue')),
            sum(x['travel_mm']>8 for x in a),sum(x['trip'] for x in a),sum(x['peak_N']>7.5 for x in a),
            sum(x['slide_mm']>2 for x in a),round(float(np.median([x['strain'] or 0 for x in a])),3) if a else None)
    for refine in [4,16]:
        q=[x for x in rows if x['refine']==refine and 'exception' not in x]
        if not q: continue
        base={(x['layer'],x['value'],x['pair']):x for x in rows if x['refine']==1 and 'exception' not in x}
        pairs=[(x,base[id]) for x in q if (id:=(x['layer'],x['value'],x['pair'])) in base]
        print(refine,len(q),len(pairs),sum(x['rescue']!=y['rescue'] for x,y in pairs),
                np.percentile([abs(x['slide_mm']-y['slide_mm']) for x,y in pairs],[50,95,100]))


def configs(i):
    a=[(n,b,1) for n,b in SETS]
    if i<24: a.extend((n,4.,4) for n in S.LAYERS)
    if i<12: a.extend((n,4.,16) for n in ('supported','medium','silicone'))
    return a


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--summary',action='store_true')
    arg=parser.parse_args()
    if arg.summary:
        result=T.data('polymer')
    else:
        F.build()
        R.I.build()
        result=T.collect(trial,[(i,configs(i)) for i in range(96)],every=4)
        T.evidence('polymer',result,arg.record)
    summary(result)
