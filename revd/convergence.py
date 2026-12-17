"""Preserve the bad case, test for a discontinuity, and vary the law and step."""
from __future__ import annotations
import argparse
import numpy as np
from . import polymer as R, study as T,fixture as F
from revc.force.affordable import pairs as P
from .profile import I

LAWS={'jump':None,'fixed':None,'short':(5e-6,.03),'smooth':(35e-6,.03),
      'reluctant':(150e-6,.1),'rapid':(35e-6,.001)}
NAMES=['silicone','medium','supported']
STEPS=(1,4,16,64)


def one(ps,i,name,b,law,refine):
    o=P.bank(R.SEED)
    if law=='fixed': o=o|{'kin':np.ones_like(o['kin'])}
    goal=4.7+1.2*((37*i+11)%101)/100.
    fraction=min(1.,o['m'][i]*9.80665/(goal*sum(o['mu'][i])))
    args=R.options(name,b)|dict(weakening=LAWS[law],objects=o,refine=refine,rate=R.SCHEDULE)
    z=F.grip(ps,i,R.SEED,**args)
    y=F.grip(ps,i,R.SEED,drop=fraction,**args)
    r=P.traction(y,z)
    T.require(np.max(abs(y.balance))<1.e-7 and np.max(abs(z.balance))<1.e-7,'energy residual')
    return r|dict(control_switch=int(z.switches[-1]),response_switch=int(y.switches[-1]),
            rescue=int(r['moved'] and r['detected'] and r['success']),
            min_mm=float(1e3*min(y.height[P.EVENT:])),artificial_mJ=float(1e3*y.integrator[-1]),
            dissipated_mJ=float(1e3*y.loss[-1]),speed_mm_s=float(1e3*max(abs(y.speed[P.EVENT+5000:]))))


def job(item):
    i,name,law,steps,b=item
    ps=R.inputs(i)
    result=[]
    for n in steps:
        r=dict(pair=i,layer=name,law=law,step=n,object_ratio=b)
        try:
            r.update(one(ps,i,name,b,law,n))
        except (ValueError,RuntimeError,FloatingPointError) as ex:
            r.update(exception=str(ex))
        result.append(r)
    return result


def jobs():
    # Preserve controls and allocate high resolution first to the failures.
    for i in range(12):
        for k in NAMES:
            for law in LAWS:
                yield (i,k,law,STEPS,4.)
    for i in range(96):
        for k in NAMES:
            for law in ('smooth','short','reluctant','rapid'):
                for b in (1.,4.):
                    if b!=4. or i>=12:
                        yield (i,k,law,(1,4),b)


def compare(rows,lower,upper,law,b=4.,limit=12):
    q=[x for x in rows if x['pair']<limit and x['object_ratio']==b and x['law']==law]
    pool={(x['pair'],x['layer'],x['step']):x for x in q}
    pairs=[(x,pool[x['pair'],x['layer'],upper]) for x in q if x['step']==lower]
    valid=[(x,y) for x,y in pairs if 'exception' not in x and 'exception' not in y]
    if not valid:return {'errors':len(pairs)}
    diff=np.array([abs(x['slide_mm']-y['slide_mm']) for x,y in valid])
    return dict(count=len(pairs),errors=len(pairs)-len(valid),
         flips=sum(x['rescue']!=y['rescue'] for x,y in valid),
         p95_mm=round(float(np.percentile(diff,95)),6),worst_mm=round(float(diff.max()),6),
         upper_rescues=sum(y['rescue'] for x,y in valid))


def summary(rows):
    print('cases',len(rows),'exceptions',sum('exception' in r for r in rows))
    for law in LAWS:
        print(law,compare(rows,1,64,law),compare(rows,16,64,law))
    for law in ('smooth','short','reluctant','rapid'):
        for b in (1.,4.):
            print(law,b,compare(rows,1,4,law,b,96),*[sum(x.get('rescue',0) for x in rows if
                 x['law']==law and x['layer']==s and x['step']==4 and x['object_ratio']==b) for s in NAMES])


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--summary',action='store_true')
    opts=cli.parse_args()
    if opts.summary:
        samples=T.data('convergence')
    else:
        F.build()
        I.build()
        samples=T.collect(job,list(jobs()),every=40)
        T.evidence('convergence',samples,opts.record)
    summary(samples)
