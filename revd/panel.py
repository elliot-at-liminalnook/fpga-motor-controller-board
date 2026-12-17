"""Matched task panels. No design search uses these pages."""
from __future__ import annotations
import argparse
from dataclasses import asdict
from functools import lru_cache
import json
import numpy as np
from . import study as T,lifecycle as L,profile as M,coupled as C
from revc.force.affordable import pairs as P

NORMAL=tuple(range(8))
RARE=tuple(range(8,56))
BATCH=120
PAIRS=12
AXIS=(*M.J.PRESS,8)
JOINT=(6,7,9,71)
NUM=tuple(range(1,11))
BASE=844701321
PLANS=T.HERE/'nominees.json'


def seed(page):
    T.require(page in NORMAL+RARE,'outside frozen study')
    return BASE+page*61813


@lru_cache
def recipe(label):
    if label in ('reference','C'):return label
    r=json.loads(PLANS.read_text())[label]
    T.require(r['label']==label and r['state'] in L.CONDITIONS,'nomination')
    return L.Recipe(**(r|dict(control=C.Control(**r['control']),
                               layout=L.A.Layout(**r['layout']),world=L.A.World(**r['world']))))


def serialize(x):
    if isinstance(x,dict):return {k:serialize(v) for k,v in x.items()}
    if isinstance(x,list):return [serialize(v) for v in x]
    if isinstance(x,(np.integer,np.bool_)): return int(x)
    if isinstance(x,(float,np.floating)):return round(float(x),10)
    return x


def paired(ps,i,draw,only=False,*,runner=None):
    o=P.bank(draw)
    def run(drop=1.,delay=-1.):
        if runner is not None:return runner(ps,i,draw,delay=delay,drop=drop)
        return P.grip(ps,i,draw,delay=delay,drop=drop,rate=240.)
    control=run()
    def traction(drop):
        y=run(drop)
        a=P.traction(y,control)
        loss=drop*sum(o['mu'][i])
        mass_N=9.80665*o['m'][i]
        # Preserve original success and motion as separate bits.
        return dict(a,success=int(a['success'] and a['detected']),original=a['success'],
                    held_min_mm=1000.*np.min(y.height[P.EVENT:]),
                    speed_end_mm_s=1000.*np.max(abs(y.speed[-7000:])),
                    feasible=int(7.5*loss>=mass_N),kinetic=int(7.5*loss*o['kin'][i]>=mass_N))
    q={'7':traction(.55)}
    if only:return q
    q['71']=traction(min(1.,o['m'][i]*9.80665/(5.5*sum(o['mu'][i]))))
    z=run(delay=0.)
    a,b=P.place(z),P.place(run(delay=.16))
    q['6']=P.carry(z)
    q['9']=dict(success=a['success']*b['success'],trip=max(a['trip'],b['trip']),
             travel_mm=max(a['travel_mm'],b['travel_mm']),peak_N=max(a['peak_N'],b['peak_N']),
             early=max(a['early'],b['early']),ordinary=a,delayed=b)
    return q


def denied(keys):
    return {str(k):dict(success=0,trip=0,refused=1) for k in keys}


def case(label,r,i,draw,page=-1,only=False,*,runner=None):
    row=dict(design=label,page=page,pair=i,robot=i//PAIRS,seed=draw,
             mass_g=P.bank(draw)['m'][i]*1000.)
    devices=[]
    axes=[]
    for j in (2*i,2*i+1):
        p,meta=L.hardware(draw,j,r)
        devices.append(p)
        single={} if only else (denied(AXIS) if p is None else
                      {str(k):v for k,v in C.jobs(p,j,draw).items()})
        axes.append(dict(axis=j,station=meta,jobs=single))
    if any(p is None for p in devices):
        coupled=denied([7] if only else JOINT)
    else:
        coupled=paired(devices,i,draw,only,runner=runner)
    return serialize(dict(row,axes=axes,jobs=coupled))


def trial(item):
    label,page,i=item
    draw=seed(page)
    try:
        q=case(label,recipe(label),i,draw,page,page in RARE)
        T.pack(q)
        return [q]
    except (RuntimeError,ValueError,FloatingPointError) as e:
        return [dict(design=label,page=page,pair=i,seed=draw,exception=str(e))]


def places(page_set):
    return [(p,i) for p in page_set for i in range(BATCH)]


def keys(rows):
    return [(r['page'],r['pair']) for r in rows]


def path(label,rare):
    return ('rare_' if rare else 'panel_')+label


def read(label,rare=False):
    return T.data(path(label,rare))


def rare_keys():
    ref=read('reference',True)
    T.require(keys(ref)==places(RARE) and all('exception' not in r for r in ref),'missing rare reference')
    return keys([x for x in ref if x['jobs']['7']['success']])


def check(rows,label,rare):
    expected=rare_keys() if rare and label!='reference' else places(RARE if rare else NORMAL)
    T.require(keys(rows)==expected,'wrong sample membership or order')
    for r in rows:
        p,i=r['page'],r['pair']
        T.require(r['design']==label and r['seed']==seed(p) and 'exception' not in r,
               f'incomplete {label} page {p} pair {i} {r.get("exception","")}')
        T.require(i//PAIRS==r['robot'] and len(r['axes'])==2,'unit assignment')
        for j,a in enumerate(r['axes']):
            T.require(a['axis']==2*i+j,'axis order')
            validate(a['jobs'],() if rare else AXIS,'refusal' in a['station'])
        closed=any('refusal' in a['station'] for a in r['axes'])
        validate(r['jobs'],(7,) if rare else JOINT,closed)


def validate(data,expected,closed):
    T.require(set(data)=={str(k) for k in expected},'job omission')
    for k,d in data.items():
        s,t=d['success'],d['trip']
        T.require(s in (0,1) and t in (0,1) and not(s and t),'job flags')
        T.require(bool(d.get('refused'))==closed and not (s and closed),'veto bypass')
        if closed:continue
        T.require(not s or d.get('travel_mm',0.)<=8.,'travel win')
        if k in ('7','71'):
            T.require(s==d['original']*d['detected'],'unobserved response')
            T.require(not s or (not d['false'] and d['recovered'] and d['peak_N']<=7.5 and
                 d['slide_mm']<=2. and d['held_min_mm']>=18.),'invalid recovery')


def notices(label,rows):
    print(label,'pairs',len(rows),'errors',sum('exception' in r for r in rows),
        'refused axes',sum('refusal' in a['station'] for r in rows for a in r.get('axes',[])),
        'detected successes',sum(r['jobs']['7']['success'] for r in rows if 'jobs' in r),flush=True)


def experiment(label,rare=False,record=False,summary=False):
    recipe(label)
    where=path(label,rare)
    if summary:
        rows=read(label,rare)
    else:
        M.I.build()
        ids=rare_keys() if rare and label!='reference' else places(RARE if rare else NORMAL)
        rows=T.collect(trial,[(label,p,i) for p,i in ids],every=120 if len(ids)>1000 else 30)
        T.evidence(where,rows,record)
    notices(where,rows)
    check(rows,label,rare)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('labels',nargs='+')
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--summary',action='store_true')
    ap.add_argument('--rare',action='store_true')
    a=ap.parse_args()
    for k in a.labels: experiment(k,a.rare,a.record,a.summary)
