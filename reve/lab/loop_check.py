"""Track both voltage loop breaks, current tracking and time-domain stability."""
from dataclasses import asdict,replace
from itertools import product
import argparse
import json

import numpy as np
import scipy

from . import return_limits as fb,return_path as rp,terminal as t,coast_compare as cc
from .records import receipt,check,EVIDENCE

NAME='returns'
INPUTS=[*t.o.INPUTS,t.oc.__file__,t.o.__file__,__file__,fb.__file__,'docs/rev-e/GAIN-TEST.md',
        EVIDENCE/'direction.json']
D=fb.Design
FITS={
    'soft':D(925,24,.7,1.25,1.24,500,.022),
    'main':D(1000,24,.72,1.25,1.25,500,.024),
    'rapid':D(1050,24,.72,1.25,1.28,380,.015),
    'guard':D(900,24,.68,1.28,1.27,400,.01),
    'mixed':D(1000,16,.70,1.25,1.26,550,.018,.72),
    'short':D(1000,10,.72,1.25,1.26,500,.02,.42),
    'weak':D(1025,5,.69,1.25,1.26,420,.03,.24),
    'light':D(900,16,.78,1.25,1.24,500,.004),
}


def options():
    old=fb.Regulator(1100.,False,False)
    base=tuple(t.oc.guided().taps)
    out={
        'before':fb.Profile(old,base),'plain':fb.Profile(old,(0.,)),
        'pi':fb.Profile(fb.Regulator(925.),(0.,)),
        'separate':fb.Profile(fb.Regulator(1000.),base),
        'quarter':fb.Profile(fb.Regulator(1000.),(.25,)),
        'quarter_slow':fb.Profile(fb.Regulator(925.),(.25,)),
    }
    misses={}
    for name,d in FITS.items():
        try:coeff=fb.fit(d)
        except ValueError as e:
            misses[name]=str(e)
            continue
        out[name]=fb.Profile(fb.Regulator(d.hz),coeff)
    return out,misses


def locked():
    data=json.loads((EVIDENCE/f'{NAME}.json').read_text())['results']
    return {name:fb.Profile(fb.Regulator(**r['regulator']),tuple(r['weights']))
            for name,r in data['profiles'].items()}


def situations():
    for k,axis in product(rp.c.DUTY,('q','u')):
        yield 'nominal',rp.Cell(k,axis=axis)
        for L,R,read,drift in product((.72,1.25),(.78,1.35),(.99,1.01),(-.008,.008)):
            yield 'corner',rp.Cell(k,L,R,read,rp.PRE+drift,axis)
        for L,R in product((.52,1.4),(.78,1.35)):
            yield 'outside',rp.Cell(k,L,R,1.,rp.PRE,axis)


def grid(m):
    return np.unique(np.r_[np.geomspace(.2,200.,45*m),np.arange(4./m,1.e4,4./m),1.e4])


def crossing(f,w,at=1.):
    # Interpolate complex values only over bracketed crossings. Repeat a
    # second mesh for close decisions. Never unwrap the critical angle alone.
    d=abs(w)-at
    k=np.flatnonzero(np.diff(d>=0.))
    s=(d[k]/(d[k]-d[k+1]))
    t=f[k]+s*(f[k+1]-f[k])
    margin=180.-abs(np.angle(w[k]+s*(w[k+1]-w[k]),deg=True))
    return t,margin


def metrics(f,A,B,M,E,gain):
    row={}
    least=180.
    for title,z in [('issue',A),('stage',B)]:
        t,phase=crossing(f,z)
        pm=min(phase,default=-1.)
        row.update({title+'_cross':' '.join(f'{v:.4f}' for v in t),
            title+'_angles':' '.join(f'{v:.4f}' for v in phase),
            title+'_minimum':min(abs(1.+z)),title+'_complement':max(abs(z/(1.+z))),
            title+'_margin':pm})
        least=min(least,pm)
    band=[]
    for title,v in [('mean',M),('end',E)]:
        t,_=crossing(f,v*gain,10.**(-3./20.))
        band.append(t[0] if len(t) and abs(v[0])*gain>.99 else -1.)
        row.update({title+'_band':band[-1],title+'_gain':max(abs(v))*gain})
    return dict(**row,band=min(band),margin=least)


def evaluate(name,x,c,label='nominal',mult=1):
    profile=c if x.axis=='q' else replace(c,weights=(0.,))
    f=grid(mult)
    A,B,M,E,*_=fb.freq(x,profile,f)
    info=metrics(f,A,B,M,E,x.read)
    values,poles=fb.moves(x,profile,300)
    pole=max(abs(poles))
    roots=np.roots(np.r_[1.,-np.convolve(profile.weights,rp.weight())])
    signal=values[:,:2]*x.read-1.
    outside=np.flatnonzero(np.max(abs(signal),axis=1)>.02)
    settle=float(outside[-1]+2 if len(outside) else 1)*rp.T
    height=max(0.,signal.max())
    good=int(pole<1. and height<=.15 and info['band']>=1000. and info['margin']>=45.
              and settle<=len(values)*rp.T)
    return dict(method=name,kind=label,**asdict(x),**info,pole=pole,memory_pole=max(abs(roots)),
               end_high=max(0.,signal[:,1].max()),mean_high=max(0.,signal[:,0].max()),
               overshoot=height,settle_ms=settle*1.e3 if settle<=len(values)*rp.T else -1.,good=good)


def summarize(rows):
    stats=[]
    for key,g in cc.group(rows,['method','kind']):
        corner=[r for r in g if r['axis']=='q']
        axis=[r for r in g if r['axis']=='u']
        stats.append(dict(**key,trials=len(g),passed=sum(r['good'] for r in g),
                    pass_q=sum(r['good'] for r in corner),pass_u=sum(r['good'] for r in axis),
                    unstable=sum(r['pole']>=1. for r in g),
                    **{k:min(r[k] for r in g) for k in ('issue_margin','stage_margin','band')},
                    **{k:max(r[k] for r in g) for k in ('overshoot','settle_ms','pole','memory_pole')}))
    return stats


def run(record=False):
    profiles,skipped=options()
    rows=[]
    fine=[]
    for name,c in profiles.items():
        for label,x in situations():
            r=evaluate(name,x,c,label)
            rows.append(r)
            if label=='nominal' or abs(r['margin']-45.)<.7 or abs(r['band']-1000.)<15.:
                other=evaluate(name,x,c,label,5)
                fine.append(dict(method=name,kind=label,**asdict(x),
                      margin_shift=other['margin']-r['margin'],band_shift=other['band']-r['band'],
                      good=r['good'],refined=other['good']))
        print(name,len(rows),flush=True)
    summary=summarize(rows)
    selected=[n for n in profiles if all(r['good'] for r in rows
                            if r['method']==n and r['kind']!='outside')]
    check(len(rows)==336*len(profiles) and len(profiles)>7,'response coverage')
    print('eligible',selected,'not fit',list(skipped),flush=True)
    outputs=cc.write(NAME,[('cases',rows,True),('checks',summary,False),('refine',fine,False)],record)
    receipt(NAME,INPUTS,dict(scipy=scipy.__version__,numpy=np.__version__,
            designs={k:asdict(v) for k,v in FITS.items()},incomplete=skipped,
            profiles={k:asdict(v) for k,v in profiles.items()},selected=selected),record,outputs)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
