"""Offline static equilibrium with independent spool locks. No brake hardware exists."""
from __future__ import annotations
import argparse
from dataclasses import replace
from functools import lru_cache
import numpy as np
from . import rematch as B,panel as H,study as T

SEED=865009317
N=20
MATERIAL_LOSS=.0666
SHAPES=('default','pivot','chosen','balanced','remote','rack')


@lru_cache
def create(label):
    recipe=B.proposal(label) if label=='balanced' else H.recipe(label)
    s=recipe.layout
    rows=[]
    for page in range(N):
        seed=SEED+page*45139
        o=H.P.bank(seed)
        q=H.L.stages(seed,s,recipe.procedure)['guided']
        n=H.BATCH
        def pair(k):return q.m[k].reshape(n,2)
        rows.append(dict(gap=o['gap'][:n],mu=o['mu'][:n],weight=9.80665*o['m'][:n],
             object_k=o['kobj'][:n],good=q.flags['good'].reshape(n,2).all(axis=1),
             spring=pair('k1'),extra=pair('k2'),engage=pair('knee'),
             soft=104.01444*pair('firmness'),back=pair('face_k'),web=pair('face_knee'),
             guide=pair('guide'),lash=pair('lash'),radius=H.L.A.drives.PATHS[s.drive].radius*pair('motion')))
    return {k:np.concatenate([x[k] for x in rows]) for k in rows[0]}


def series(f,k,b,knee):
    return np.minimum(f/k,(f+b*knee)/(k+b))


def seat(q,load,decay=0.):
    pad=series(load,(1.-decay)*q['soft'],(1.-decay)*q['back'],q['web'])
    return q['gap']+load/q['object_k']+pad


def takeup(q,x,N):
    return x+series(N+q['guide']*x,q['spring'],q['extra'],q['engage'])


def contact(q,d,f):
    return np.maximum((q['spring']*d-f)/(q['spring']+q['guide']),
          ((q['spring']+q['extra'])*d-f-q['extra']*q['engage'])/
          (q['spring']+q['extra']+q['guide']))


def equalize(q,d,decay,top):
    # Force equilibrium with a horizontally free centered mass requires
    # equal normal loads. The remaining offset of the left jaw is the
    # negative of the offset of the right one. Both springs are monotone.
    lo=np.zeros(len(d))
    hi=lo+top
    for _ in range(38):
        f=.5*(lo+hi)
        x=contact(q,d,f[:,None])
        positive=np.sum(x-seat(q,f[:,None],decay),axis=1)>0.
        lo=np.where(positive,f,lo)
        hi=np.where(positive,hi,f)
    return lo


def summary(q,load,decay,slack,turn=0.,shift=0.):
    n=len(q['good'])
    x=seat(q,load)
    d=takeup(q,x,load)
    # Full flank motion is a sensitivity, not an assertion of initial
    # torque direction. A local output latch isolates this loss path.
    loss=q['radius']*np.radians(turn)+q['lash']*slack+shift
    f=equalize(q,d-loss,decay,load)
    needed=q['weight']/q['mu'].sum(1)
    cylinder=.5*q['weight']/q['mu'].min(1)
    reachable=q['good']&(d.max(1)<=.008)
    static=reachable&(load>=needed)
    stable=reachable&(load>=cylinder)
    kept=static&(f>=needed)
    roll=stable&(f>=cylinder)
    def stats(x):return np.round(np.percentile(x,[5,50,95]),6).tolist()
    return dict(starts=n,ready=int(q['good'].sum()),reach=int(reachable.sum()),
         static=int(static.sum()),balanced=int(stable.sum()),
         stayed=int(kept.sum()),round_stayed=int(roll.sum()),
         retained_drop=int((static&(f*.55>=needed)).sum()),
         roll_drop=int((stable&(f*.55>=cylinder)).sum()),
         winding_mm=stats(d[static].max(1)*1000.),
         retreat_mm=stats(loss[static].max(1)*1000.),
         residual_N=stats(f[static]),
         max_torque_mNm=stats(np.max((load+x*q['guide'])*q['radius']*1000.,axis=1)[static]),
         torque7_mNm=stats(np.max((7.5+q['guide']*.008)*q['radius']*1000.,axis=1)[static]))


def calculate():
    return {label:{k:summary(create(label),4.5,*v) for k,v in {
             'lock':(0.,0.),'creep':(MATERIAL_LOSS,0.),'flank':(MATERIAL_LOSS,1.),
             'fine':(MATERIAL_LOSS,0.,0.,.0001),'one':(MATERIAL_LOSS,0.,1.),
             'coarse':(MATERIAL_LOSS,0.,5.),'late':(.20,1.,5.)}.items()}
             for label in SHAPES}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    data=calculate()
    T.check_or_save(T.EVIDENCE/'support.json',T.pack(data),p.parse_args().record)
    for k,v in data.items():
        print(k,v['lock']['ready'],v['lock']['reach'],v['lock']['static'],v['lock']['balanced'],
              [z['round_stayed'] for z in v.values()])
