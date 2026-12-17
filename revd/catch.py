"""Challenge loss-responsive force shaping with a moving pair and measured signals."""
from __future__ import annotations
from dataclasses import replace,asdict,dataclass
from functools import lru_cache
import argparse
import numpy as np
from . import blend as G,panel as H,events as E,guides as M,study as T
from revc.force.affordable import pairs as P

F=E.F
Plan=G.Plan
SEED=242931761


@dataclass(frozen=True)
class Design:
    policy:Plan=Plan()
    high:float=6.9
    rate:float=440.
    detector:str='either'


@dataclass(frozen=True)
class Case:
    design:str='chosen'
    layer:str='medium'
    mount:str='load'
    ratio:float=4.
    bump:str='bump'
    pickup:str='short'
    refine:int=2
    hold_s:float=0.
    extra:float=0.
    fixed:bool=False
    memory_um:float=35.
    recovery_ms:float=30.


LEAD=Plan(0.,5.,.45,1.20)
BOTH=replace(LEAD,margin=1.10)
ARMS={
    'original':Design(Plan(),6.9,240.,'old'),
    'detect':Design(Plan(),6.9,240.),
    'fast':Design(),
    'cap':Design(Plan(),6.4),
    'ratio':Design(Plan(1.10)),
    'early':Design(Plan(1.05,0.,0.,0.,5.9)),
    'brake':Design(LEAD),
    'both':Design(BOTH),
    'later':Design(replace(BOTH,margin=1.16,horizon_ms=3.,floor=5.7),6.8),
    'gentle':Design(replace(BOTH,soften=.36),6.65),
    'slow':Design(replace(BOTH,soften=.40),6.75,260.),
    'soft':Design(Plan(0.,3.,.4,.8,5.6,.4),6.65,360.)}


def acquisition(case):
    return G.E.options()[case.pickup].sampler


@lru_cache(maxsize=24)
def load(label,seed,i,pickup):
    cfg=H.recipe(label)
    with G.route(sampling=G.E.options()[pickup].sampler):
        return [H.L.hardware(seed,j,cfg) for j in (2*i,2*i+1)]


def scenario(seed,i,design,case):
    source=design.detector
    base=E.build(i,'level' if source=='old' else source,case.bump,seed)
    setting=base['settings']
    if source=='old':
        setting=replace(setting,trigger=.88,delay_ms=2,samples=2)
    # Optional variations do not reveal the perturbation to the controller.
    g=np.random.default_rng([seed,i,4021])
    setting=replace(setting,max_request=design.high,drag=0.,unload=case.extra,
                    shift=case.hold_s)
    args=E.R.V.options(case.layer,case.ratio,setting)
    style='pivot' if H.recipe(case.design).layout.guide=='pivot' else 'strip'
    args.update(guides=M.mount(style,i,case.mount,seed),refine=case.refine,
                weakening=(case.memory_um*1.e-6,case.recovery_ms*.001),
                edge=base['edge'],rate=design.rate)
    o=P.bank(seed)
    static=g.uniform(4.52,6.05)
    drop=.55 if case.fixed else min(1.,o['m'][i]*9.80665/(static*sum(o['mu'][i])))
    return args,drop


def simulate(seed,i,design,case,*,place=False,observer=None,disk=F.Cylinder()):
    axes=load(case.design,seed,i,case.pickup)
    if any(p is None for p,q in axes):
        return dict(refused=1,unsafe=int(any(x.get('unsafe') for p,x in axes)))
    ps=[p for p,q in axes]
    args,drop=scenario(seed,i,design,case)
    args['roll']=disk
    T.require(case.hold_s==0. and case.extra==0.,'fixed primary scorer required')
    with G.route(design.policy,acquisition(case)):
        def run(delay=-1.,d=1.):
            return F.grip(ps,i,seed,drop=d,delay=delay,**args)
        z=run()
        y=run(d=drop)
        r=P.traction(y,z)
        carry=P.carry(z)
        trials=[z,y]
        result=dict()
        if observer is not None:result.update(observer(z,y))
        if place:
            for delay in (0.,.16):
                trials.append(run(delay=delay))
            a,b=[P.place(trial) for trial in trials[2:]]
            result.update(place=a['success']*b['success'],early=max(a['early'],b['early']))
    raw=max(float(max(abs(t.raw_reaction))) for t in trials)
    over=raw>7.649
    on=bool(r['success'] and r['detected'])
    stored=float(max(abs(t.balance).max() for t in trials))
    err=float(max(abs(t.work_error).max() for t in trials))
    o=P.bank(seed)
    required=o['m'][i]*9.80665/(drop*sum(o['mu'][i]))
    body=y.height[P.EVENT:]
    return H.serialize(dict(r,**result,refused=0,raw_N=raw,over=int(over),
        carry=carry['success'],carry_peak=carry['peak_N'],strict=int(on),
        got=int(on and r['moved'] and not over),excursion=int(r['travel_mm']>8.),
        excessive=int(r['peak_N']>7.5),minimum_mm=1000.*min(body),
        escapes=int(min(body)<.018 or r['slide_mm']>2.),
        cap=float(y.command.max()),margin=min(v.marginJ.min() for v in trials),
        amplitude_A=max(t.maxA.max() for t in trials),
        lag_ms=r['alarm_ms'],static_N=required,kinetic_N=required/o['kin'][i],
        work_uJ=1.e6*err,balance_nJ=1.e9*stored,
        worst_speed_mm_s=1000.*abs(y.speed[P.EVENT+5000:]).max()))


def trial(item):
    seed,i,arms,scenes,place=item
    out=[]
    for name,case in scenes.items():
        for label,a in arms.items():
            row=dict(seed=seed,pair=i,case=name,arm=label)
            try:
                row.update(simulate(seed,i,a,case,place=place))
                T.pack(row)
            except (RuntimeError,ValueError,FloatingPointError) as e:
                row['exception']=str(e)
            out.append(row)
    return out


def summary(rows):
    print('exceptions',sum('exception' in r for r in rows))
    for scene in sorted(set(r['case'] for r in rows)):
        print(scene,'n refused carry moved detected got false peak>7.5 trip lost >8mm overrange place early')
        for arm in dict.fromkeys(r['arm'] for r in rows):
            q=[r for r in rows if r['arm']==arm and r['case']==scene]
            print(arm,len(q),*[sum(x.get(k,0) for x in q)
              for k in ('refused','carry','moved','detected','got','false','excessive',
                        'trip','escapes','excursion','over','place','early')])


def experiment(label,seed,arms,scenes,n,cli,place=False):
    if cli.summary:q=T.data(label)
    else:
        G.build()
        q=T.collect(trial,[(seed,i,arms,scenes,place) for i in range(n)],every=4)
        T.evidence(label,q,cli.record)
    T.require(len(q)==n*len(arms)*len(scenes),'incomplete')
    summary(q)
    return q


def args():
    cli=argparse.ArgumentParser()
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--summary',action='store_true')
    return cli.parse_args()


if __name__=='__main__':
    experiment('catch',SEED,ARMS,dict(bump=Case(),flex=Case(ratio=1.)),120,args())
