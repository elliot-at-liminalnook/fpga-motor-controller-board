"""Field maintenance isolation strategies. Computed probabilities are conditional.

Replaceable parts can cause fresh faults even after a successful build.
An unchanged cartridge keeps latent faults. No transport or aging assumption
is allowed to silently replace a failed part or erase its fault.
"""
from __future__ import annotations
import argparse
from dataclasses import replace
import numpy as np
from . import assembly as A,coach as C,lifecycle as L,repair as R,study as T,panel as H,rematch

SEED=981057433
# Parts actually disturbed by the service event. A matching fault is
# resampled only on interfaces that changed.
OPEN={
    'repeat':('',''),
    'plug':('', 'missing swapped polarity reverse'),
    'pod':('seat fastener nut end', 'missing swapped polarity reverse washer loose unseated'),
    'tip':('adhesive angle position','missing swapped polarity'),
    'all':(' '.join(sorted(A.FRESH)), ' '.join(k for k in A.FAULTS if k not in L.FIXED))
}


def perturb(b,s,w,old,mode):
    z,m,f=old
    moving,changes=OPEN[mode]
    fresh=A.variables(b,w)
    issues=A.issues(fresh,s,w)
    u=z|{key:fresh[key] for key in moving.split()}
    v=f|{key:issues[key] for key in changes.split()}
    return (u,*A.realize(u,s,w,v))


def after(b,s,w,old,mode):
    # Use an undisturbed second reading even on the null intervention.
    z,m,f=perturb(b,s,w,old,mode)
    d,x=C.evaluate(b,z,m,f,s,w,'physics')
    alt=replace(b,seed=b.seed+97643,episode=b.episode+1)
    spare=A.variables(alt,w)
    spare['skill']=z['skill']
    probs=A.issues(spare,s,w)
    new,f2=R.repair(z,f,spare,probs,d,b.u(717)<.94,modules=C.MODULES)
    mm,_=A.realize(new,s,w,f2)
    retest=replace(b,episode=b.episode+1)
    e,y=C.evaluate(retest,new,mm,f2,s,w,'physics')
    retry=(d.action>0)&(d.action<C.D.STOP)
    outcome={k:np.where(retry,y[k],x[k]) for k in x}
    return x,outcome,d.action,d.seconds+retry*e.seconds


def ready_by_bank(q,initial,width):
    # Report two different questions. Condition all-ready on all-ready
    # systems. For swaps, only service a first complete population.
    def by_system(x):
        return x.reshape(-1,48)[:,:width].all(1)
    begin=by_system(initial)
    return dict(total=int(begin.sum()),pass_all=int((begin&by_system(q['good'])).sum()),
        false_all=int((begin&by_system(q['ready'])&~by_system(q['usable'])).sum()))


def panel(b,label,age=0.,tripled=False):
    s=rematch.proposal('balanced').layout if label=='balanced' else H.recipe(label).layout
    w=A.World(errors=3. if tripled else 1.)
    metrics,_,old=C.run(b,s,w)
    was=metrics['final']['good']
    base=replace(b,episode=2)
    kinds={}
    for mode in OPEN:
        raw,with_one,action,time=after(base,s,replace(w,wear=age),old,mode)
        def outcomes(a):
            return dict(**{k:int((v&was).sum()) for k,v in a.items()},
                       hands={k:ready_by_bank(a,was,k) for k in (24,48)})
        kinds[mode]=dict(original=int(was.sum()),first=outcomes(raw),repair=outcomes(with_one),
                        requests=np.bincount(action[was],minlength=9).tolist(),
                        extra_minutes=float(R.MINUTES[action[was]].mean()),
                        repair_usd=float(R.CASH[action[was]].mean()),
                        test_s=np.percentile(time[was],[50,95,99,100]).tolist())
    return kinds


def study():
    b=A.shop.Batch(SEED,500)
    return {f'{label}_{cond}':panel(b,label,age,tripled)
            for label in ('default','balanced','chosen')
            for cond,age,tripled in (('refit',0.,False),('worn',1.,False),('novice',0.,True))}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    args=parser.parse_args()
    result=study()
    for label,pop in result.items():
        for mode,row in pop.items():
            x,y=row['first'],row['repair']
            print(label,mode,row['original'],x['good'],x['miss'],y['good'],y['miss'],
                  *(u['hands'][48]['pass_all'] for u in (x,y)),x['hands'][48]['total'])
    T.check_or_save(T.EVIDENCE/'refurbish.json',T.pack(result),args.record)
