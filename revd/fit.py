"""Compare dimensional and function screens. No claim of automatic acceptance."""
from __future__ import annotations
from dataclasses import replace
import argparse
import numpy as np
from .assembly import ALL,World,variables,construct,CHECKS,shop,BASE,SEAT,WIDE
from .study import pack,check_or_save,EVIDENCE,require

SEED=238815374
POPULATION=shop.Batch(SEED,600)
W=World()
LAYOUTS=ALL|{
    'pins_seated':replace(BASE,location='slot',register=.00072),
    'pins_takeup':replace(BASE,location='slot',register=.00072,route='takeup'),
    'thinX':replace(WIDE,thickness=.0001),
    'open':replace(WIDE,capture=False),
}
CASES={'base':W,'exposed':replace(W,workflow='exposed'),
       'equal':replace(W,workflow='captive'),'clean':replace(W,errors=0.),
       'more':replace(W,errors=3.),'high':replace(W,axial=2.65),
       'scatter':replace(W,variability=1.35),'service':replace(W,wear=1.),
       'petg':replace(W,material='PETG'),'more_heat':replace(W,temperature=18.),
       'less_clamp':replace(W,preload_scale=.55),'more_clamp':replace(W,preload_scale=1.8)}


def measure(m,size=48):
    good=m['usable']
    alive=np.ones_like(good)
    lost={}
    for k in CHECKS:
        lost[k]=int((alive&~m[k]).sum())
        alive&=m[k]
    require(np.array_equal(alive,good),'screen')
    return dict(starts=len(good),pass_count=int(good.sum()),
        marginal={k:int((~m[k]).sum()) for k in CHECKS},ordered_loss=lost,
        all48=int(good.reshape(-1,size).all(1).sum()),
        all24=int(good.reshape(-1,size)[:,:24].all(1).sum()),
        shop_pass=np.percentile(good.reshape(-1,size).mean(1),[5,50,95]).tolist())


def study(batch=POPULATION):
    base=variables(batch)
    tab={}
    for key,w in CASES.items():
        z=base if w.material==W.material and w.variability==W.variability else variables(batch,w)
        tab[key]={}
        for k,s in LAYOUTS.items():
            m,f=construct(z,s,w)
            tab[key][k]=measure(m)
            if key=='base':
                tab[key][k]['percentile']={q:np.percentile(m[q],[1,50,99]).tolist()
                   for q in ('clamp','settle','stop','parasitic','guide','pivot','lash','preload',
                             'motion','extension','stress','strain','knee','face_k','tilt','beta')}
    return tab


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    t=study()
    check_or_save(EVIDENCE/'assembly.json',pack(t),p.parse_args().record)
    print('layout',*CASES)
    for k in LAYOUTS:
        print(k,*(round(100*t[c][k]['pass_count']/POPULATION.size,2) for c in CASES))
