"""Multi-objective design search over the coupled C bench and D cohorts.

Use development devices only. Each generation gets fresh shops, motors,
object tasks, surfaces, and an untouched set of common controls.
"""
from __future__ import annotations
from dataclasses import asdict,replace
from functools import lru_cache
import argparse
import numpy as np
from scipy.stats import qmc
from . import assembly as A,study as T,coupled as C,profile as M
from revc.force.affordable import pairs as P


BOUNDS={
    'length_mm':(17.,29.),'engagement_mm':(.38,1.08),'end':(3500.,10800.),
    'backing':(.85,2.3),'speed':(65.,150.),'near':(42.,92.),
    'drive':(0.,3.),'feed':(0.,6.e6),'hold':(.27,.36),'delay':(.33,1.1),
    'vibration':(.55,1.45),'ramp':(.32,1.65),'travel_mm':(8.45,8.85),
    'thickness_mm':(.113,.133),'fitted':(0.,1.),'trim':(.68,1.2),
    'sensor':(0.,1.),'gear':(0.,1.),
}
SEEDS=(27982681,212936177,531012713)
GROUPS=('seat','cassette','rack','remote')
TASKS=(1,2,3,4,5,6,7,8,9,10)
# Deliberately include a broad pressure test and the fixed 55% drop.
# Never credit the controller for silently staying put after a drop.
BASE=C.Control()
DEFAULTS=np.array([24.5,.75,6500.,1.,78.,60.,.2,3.e6,.32,.80,1.,1.,8.65,.12,1.,1.,1.,1.])
LOW,HIGH=np.array(list(BOUNDS.values())).T
CENTER=(DEFAULTS-LOW)/(HIGH-LOW)


def decode(group,x):
    layout=A.ALL[group]
    y=LOW+(HIGH-LOW)*np.asarray(x)
    T.require(np.all(y>=LOW-1e-10) and np.all(y<=HIGH+1e-10),'search coordinates')
    l,e,k,b,s,n,drive,estimate,i,h,v,t,r,th,fit,trim,sensor,gear=y
    path=layout.drive
    if group in ('seat','cassette'):
        path=('drum100s','drum75','drum100')[min(2,int(drive))]
    if group=='rack' and gear<.5:
        layout=replace(layout,guide='fold',thickness=.0001,guide_rate=59.)
    if layout.guide=='wide':
        layout=replace(layout,thickness=th*.001,guide_rate=125.*(th/.12)**3)
    layout=replace(layout,drive=path,length=l*.001,engagement=e*.001,end_rate=k,
                   normal_scale=b,stroke=r*.001,cpr=16384 if sensor>=.5 else 4096)
    control=replace(BASE,speed=s,gentle=n,delay=h,hold=i,estimate=estimate,
                    ramp=t,vibration=v,tuning=bool(fit>=.35),trim=trim)
    return layout,control


def cost(s,c):
    # Differential search penalty only. The installed estimate is separate.
    return (dict(seat=1.,cassette=2.,rack=0.,remote=4.)[s.name]
            +1.*(s.guide=='fold')+.8*(s.cpr==16384)+.4*c.tuning+
            .75*(s.normal_scale-1.)+.3*(s.end_rate>8500))


def group(seed,n):
    # Every point covers all architecture classes through balanced interleaving.
    points=qmc.LatinHypercube(d=len(BOUNDS),seed=seed).random(n)
    return {f'{a}-{i//len(GROUPS):03d}':(a,CENTER.copy() if i<len(GROUPS) else x)
             for i,x in enumerate(points) for a in [GROUPS[i%len(GROUPS)]]}


@lru_cache(maxsize=6)
def panel(seed,count):
    # Independent shop for each two-finger pair in early selection.
    b=A.shop.Batch(seed,count,width=2)
    w=A.World()
    z=A.variables(b,w)
    return z,w


@lru_cache(maxsize=8)
def chassis(seed,n,s):
    z,w=panel(seed,n)
    m,f=A.construct(z,s,w,force=())
    return z,w,m


def trial(item):
    seed,n,key,group,u,i=item
    s,c=decode(group,u)
    z,w,m=chassis(seed,n,s)
    ident=dict(key=key,pair=i,seed=seed)
    try:
        devices=[]
        for j in (2*i,2*i+1):
            q=C.instrument(M.J.sample(seed,j),s,w,z,m,j,c)
            devices.append(C.calibrate(q,s,c,jig_error=z['jig'][j]))
        ps=[a[0] for a in devices]
        jobs=[C.jobs(p,2*i+j,seed) for j,p in enumerate(ps)]
        station=[v[1] for v in devices]
        # A physical fit fail still runs in a sandbox to expose why,
        # but contributes zero useful work in design ranking.
        good=[bool(m['usable'][j] and not r.trip and r.travel_mm<=8.)
              for r,j in zip(station,(2*i,2*i+1))]
        p=P.grip(ps,i,seed,rate=240.)
        t=P.traction(P.grip(ps,i,seed,drop=.55,rate=240.),p)
        a=P.carry(p)
        b=[P.place(P.grip(ps,i,seed,delay=delta,rate=240.)) for delta in (0.,.16)]
        task={j:sum(int(r[j]['success']) for r in jobs) for j in jobs[0]}
        task.update({6:a['success'],7:t['detected']*t['success'],
                     9:b[0]['success']*b[1]['success']})
        wins=[int(task[k]) for k in TASKS]
        tripped=any(j['trip'] for r in jobs for j in r.values()) or any(r.trip for r in station)
        tripped|=any(j['trip'] for j in [t,a,*b])
        travel=max([j['travel_mm'] for r in jobs for j in r.values()]+[j['travel_mm'] for j in [t,a,*b]])
        return [ident|dict(pass_axes=sum(good),wins=wins,trip=int(tripped),travel_mm=round(travel,5),
                 calls=sum(r.attempts for r in station),peak_N=round(t['peak_N'],6),moved=t['moved'],
                 mean_gf=round(sum(r[3]['relative_gf'] for r in jobs)/2,6),
                 tail_gf=round(sum(r[5]['tail_worst_gf'] for r in jobs)/2,6),
                 worst_J=round(max(r[k]['winding_J'] for r in jobs for k in M.J.PRESS),5))]
    except (ValueError,RuntimeError,FloatingPointError) as e:
        return [ident|dict(exception=str(e))]


DENOM=np.array([2,2,2,2,2,1,1,2,1,2])


def rank(pop,rows):
    result={}
    for label,(group,u) in pop.items():
        block=[x for x in rows if x['key']==label]
        n=len(block)
        T.require(n>0 and len({x['pair'] for x in block})==n,'incomplete paired data')
        q=[x for x in block if 'exception' not in x]
        ok=[x for x in q if x['pass_axes']==2]
        s,c=decode(group,u)
        score=np.array([x['wins'] for x in ok],float).reshape(-1,10)/DENOM
        av=score.sum(0)/n
        bad=(n-len(q)+sum(x['trip'] for x in q))/n
        high=sum(x['peak_N']>7.5 for x in q)/n
        excess=sum(x['travel_mm']>8. for x in q)/n
        lower=np.sort(np.r_[score.mean(1),np.zeros(n-len(ok))])[:max(1,n//4)].mean()
        # This selection score is never a capability claim. Show violations
        # and individual results even for the top designs.
        utility=(av.mean()+.20*lower+.08*av[2]+.08*av[4]+.08*av[8]-
                 .6*bad-.20*excess-.30*high-.002*cost(s,c))
        result[label]=dict(group=group,point=u.tolist(),layout=asdict(s),control=asdict(c),n=n,
            fit=len(ok),errors=n-len(q),trip=bad,excursion=excess,high=high,success=av.tolist(),
            worst_quarter=float(lower),objective=float(utility),delta=cost(s,c))
    return result


def parents(scores,n):
    return [k for g in GROUPS for k in sorted([x for x,v in scores.items() if v['group']==g],
                  key=lambda k:-scores[k]['objective'])[:n]]


def evolve(scores,seed,size):
    rng=np.random.default_rng(seed)
    elite=parents(scores,6)
    nextpop={}
    for k in GROUPS:
        points=np.array([scores[x]['point'] for x in elite if scores[x]['group']==k])
        for j in range(size):
            if j==0: vec=CENTER
            elif j<=3: vec=points[j-1]
            else:
                a,b=rng.choice(len(points),2,replace=False)
                child=np.where(rng.random(len(BOUNDS))<.5,points[a],points[b])
                vec=np.clip(child+rng.normal(0.,.085,len(BOUNDS)),0.,1.)
                if j%3==0:
                    i=rng.integers(len(vec))
                    vec[i]=rng.random()
            nextpop[f'{k}-{j:03d}']=(k,vec)
    return nextpop


def pool(stage):
    if stage==0: return group(SEEDS[0],128)
    import json
    old=json.loads((T.EVIDENCE/f'round{stage-1}.json').read_text())
    if stage==1: return evolve(old,SEEDS[1],20)
    keep=parents(old,4)
    return {x:(old[x]['group'],np.array(old[x]['point'])) for x in keep}


def experiment(stage,record=False,summary=False):
    pop=pool(stage)
    pairs=(24,48,128)[stage]
    label=f'round{stage}'
    print(label,len(pop),pairs,flush=True)
    if summary:
        rows=T.data(label)
    else:
        M.I.build()
        # Contiguous groups amortize fabrication. Revisit starts identically
        # regardless of worker count or cache eviction.
        rows=T.collect(trial,[(SEEDS[stage],pairs,k,g,u,i) for k,(g,u) in pop.items()
                               for i in range(pairs)],every=96)
        T.evidence(label,rows,record)
    scores=rank(pop,rows)
    T.check_or_save(T.EVIDENCE/(label+'.json'),T.pack(scores),record)
    for k in parents(scores,2):
        s=scores[k]
        print(k,round(s['objective'],4),s['fit'],s['errors'],s['trip'],np.round(s['success'],3))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',type=int,choices=(0,1,2))
    p.add_argument('--record',action='store_true')
    p.add_argument('--summary',action='store_true')
    a=p.parse_args()
    experiment(a.stage,a.record,a.summary)
