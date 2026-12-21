"""Fit filters away from full challenge data and screen their feedback."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product

import numpy as np
import scipy

from . import forecast as t,return_path as rp,inverse as inv
from . import motion_challenge as mc,field_search as f,couple as c,coast_compare as cc,wire
from .records import check,receipt,EVIDENCE

LOT='selection'
IDS=range(2800,2808)
CHANGES=('saturate','overestimate','copper','mixed','g60')
INPUTS=[*t.INPUTS,mc.__file__,__file__,'docs/rev-e/FORECAST-TEST.md']
D=inv.Design
FITS={
    'short':D(n=8,hf=.001,band=400,margin=.31),
    'moderate':D(hf=.004,band=420,margin=.24),
    'slope':D(hf=.0002,band=240,margin=.28),
    'focus':D(hf=.0002,band=420,margin=.24),
    'quiet':D(hf=.009,band=250,margin=.45),
    'reserve':D(hf=.004,band=420,margin=.42),
    'damped':D(n=12,hf=.004,band=420,margin=.48,cap=1.5),
    'wide':D(n=20,hf=.003,band=440,margin=.29,light=.47),
}
POLICY=c.Policy(field=7)
REFS=('slow','variable')


def options():
    methods={key:t.design(key) for key in REFS}
    for key,value in FITS.items():methods[key]=t.design('variable',value)
    methods['level']=t.design('steady',FITS['moderate'])
    methods['mild']=t.design('steady',alpha=.32,beta=.12)
    methods['linear']=t.design('steady',alpha=.38,beta=.19,ahead=.68)
    methods['steady']=t.design('steady')
    return methods


def risks(proposal):
    reports=[]
    for n,v in proposal.items():
        if n=='slow':continue
        d=FITS.get(n,D(light=.5))
        damp=[]
        for x in inv.cells(d):
            if v.taps:
                poles=np.linalg.eigvals(inv.matrix(x,v.taps,d.hz))
                snap=[max(np.abs(poles))]
            else:
                snap=[rp.probes(x,v.alpha,v.beta,v.ahead)[0]]
                if v.options&2:snap.append(rp.probes(x,.81,.47,v.ahead)[0])
            damp+=snap
        reports.append(dict(mode=n,examples=len(damp),unstable=sum(int(g>=1.) for g in damp),
                       largest=float(max(damp)),norm=float(np.linalg.norm(v.taps))))
    return reports


def screen(fn,lib,opts,lot,i,k,conditions):
    head=c.s.USERS[(i+list(c.DUTY).index(k))%len(c.s.USERS)]
    fit=c.s.setup(fn,k,head,lot,i)
    rows=[]
    for code,spec in conditions:
        b=replace(spec,reader=head)
        x=c.prepare(fn,lot,i,b,fit)
        for name,obs in opts.items():
            cfg=POLICY if name!='slow' else mc.m.POLICIES['slow']
            info=mc.m.test(lib,x,name,cfg,obs)
            rows.append(dict(variation=code,**info))
    return rows


def block(arg):
    fn,lib,opts,i,k=arg
    cases=[('plain',c.Spec(motor=k,case=h)) for h in f.CASES]
    for j,key in enumerate(CHANGES):
        h=f.CASES[(i+j+list(c.DUTY).index(k))%len(f.CASES)]
        cases.append((key,mc.config(c.Spec(motor=k,case=h),key)))
    return screen(fn,lib,opts,LOT,i,k,cases)


def summary(data,fields):
    totals=f.compare(data,fields)
    for r,(_,g) in zip(totals,cc.group(data,fields),strict=True):
        r['wrong_any']=sum(int(0<=x['first_wrong']) for x in g)
    return totals


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    opts=options()
    bound=risks(opts)
    path,compile_info=t.library()
    src,enc=wire.library()
    fn=wire.connect(src)
    lib=t.connect(path)
    tasks=product([fn],[lib],[opts],IDS,c.DUTY)
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for group in pool.map(block,tasks):
            rows+=group
            print(group[0]['index'],group[0]['motor'],len(rows),flush=True)
    check(len(rows)==len(IDS)*len(c.DUTY)*len(opts)*(len(f.CASES)+len(CHANGES)),'coverage')
    stats=summary(rows,['mode'])
    ok={x['mode'] for x in bound if x['unstable']==0}
    best=min((r for r in stats if r['mode'] in ok and r['mode'] not in REFS and r['eligible']),
              key=lambda r:(-r['eligible'],r['wrong_any'],-r['meets'],r['torque95'],r['torque50'],
                            len(opts[r['mode']].taps),r['mode']))
    print('chosen',best)
    outputs=cc.write('forecast',[('trials',rows,True),('risk',bound,False),
            ('modes',stats,False),('changes',summary(rows,['variation','mode']),False)],record)
    receipt('forecast',INPUTS,dict(lot=LOT,ids=list(IDS),compiler=compile_info,wire=enc,
            scipy=scipy.__version__,numpy=np.__version__,winner=best,
            fits={k:vars(v) for k,v in FITS.items()},detectors={k:vars(v) for k,v in opts.items()}),
            record,outputs)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
