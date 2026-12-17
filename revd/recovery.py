"""Diagnostic study of actual friction losses. Kept separate from the ten jobs."""
from dataclasses import replace
import argparse
import numpy as np
from .fixture import Policy,grip,build
from .study import data,evidence,collect,require
from .profile import I,J,B,inherited
from .survey import STAGED,STIFF,CURVED
from revc.force.affordable import pairs as P

SEED=603715807
MECH={'C':replace(STIFF,spring=2000.),'staged':STAGED,
      'smooth':CURVED,'stiff':STIFF,'drum':replace(STAGED,path='drum100'),
      'short':replace(STAGED,path='drum100s')}
FIRST=Policy(delay_ms=1,samples=1,trigger=.94)
PUSH=replace(FIRST,pulse=.20,duration=10)
RECIPES={
    'old': (Policy(),240.),
    'earlier': (FIRST,240.),
    'lower': (replace(FIRST,max_request=6.2),240.),
    'harder': (replace(FIRST,max_request=7.2),600.),
    'push': (PUSH,240.),
    'kick': (replace(PUSH,max_request=6.5),500.),
    'damped': (Policy(drag=12.),240.),
    'dampedFast': (replace(FIRST,drag=12.),440.),
    'dampedPush': (replace(PUSH,drag=12.),440.),
    'light': (replace(FIRST,drag=6.,ks=.6),440.),
    'firm': (replace(FIRST,drag=6.,ks=1.6),440.),
    'split': (replace(FIRST,drag=12.,pattern=2.),440.),
    'half': (replace(FIRST,drag=6.,noise=.020),440.),
}


def challenge(ps,i,seed,config,rate,drop,refine=1):
    y=grip(ps,i,seed,config,rate=rate,drop=drop,refine=refine)
    z=grip(ps,i,seed,config,rate=rate,refine=refine)
    # P.traction uses the C event index. This experiment changes no event timing.
    require(not config.shift,'use a shifted scoring window')
    result=P.traction(y,z)
    j=P.EVENT
    dist=np.maximum(abs(y.slideL-y.slideL[j-1]),abs(y.slideR-y.slideR[j-1]))
    onset=j+J.first(dist[j:]>.000020)
    after=min(len(y)-1,onset+5000)
    sumJ=y.sourceJ
    ms=sumJ[20:]-sumJ[:-20]
    require((y.additionalA<=.25).all() and (y.additionalA[~y.allowed.astype(bool)]==0.).all(),
            'pulse outside simulated permission')
    o=P.bank(seed)
    crit=o['m'][i]*9.80665/(drop*o['mu'][i].sum())
    return dict(result,detected_win=int(result['success'] and result['detected']),
        launch_height=float(y.height[j-1]*1000.),min_height=float(y.height[j:].min()*1000.),
        drop_mm=float((y.height[j-1]-y.height[j:].min())*1000.),
        cutoff_speed=float(abs(y.speed[after:]).max()*1000.),onset_ms=(onset-j)/20 if onset<len(y) else None,
        avg_grip=float(.5*(y.left[j-100:j].mean()+y.right[j-100:j].mean())),
        amp_peak=float(y.maxA.max()),heat_margin=float(y.marginJ.min()),
        msec_watts=float(ms.max()*1000),msec_return=float(ms.min()*1000),
        added_A_ms=float(y.additionalA.sum()/20.),before_trip=int(y.trip[:j].max()),
        static_N=float(crit),moving_N=float(crit/o['kin'][i]),ctrl_peak_N=float(z.peak.max()))


def screen(item):
    mech,i=item
    rows=[]
    d=MECH[mech]
    ps=[inherited(J.sample(SEED,j),d)[0] for j in [2*i,2*i+1]]
    o=P.bank(SEED)
    # Impose a friction step requiring 4.7–5.9 N of static grip on a
    # balanced pinch if the nominal 4.5 N grip could originally support it.
    goal=4.7+1.2*((37*i+11)%101)/100.
    drop=min(1.,o['m'][i]*9.80665/(goal*sum(o['mu'][i])))
    for label,(config,rate) in RECIPES.items():
        ident=dict(arm=mech,pair=i,policy=label,drop=float(drop))
        try:
            rows.append(ident|challenge(ps,i,SEED,config,rate,drop))
        except (ValueError,RuntimeError,FloatingPointError) as e:
            rows.append(ident|{'exception':str(e)})
    return rows


def summary(rows):
    for m in MECH:
        print(m,'cases / bad / detected wins / held / short stroke / over force / false / tripped / over 2 mm')
        for k in RECIPES:
            allrow=[x for x in rows if x['arm']==m and x['policy']==k]
            q=[x for x in allrow if not x.get('exception')]
            print(k,len(allrow),len(allrow)-len(q),sum(x['detected_win'] for x in q),
                   sum(x['min_height']>=18 for x in q),sum(x['travel_mm']>8 for x in q),
                   sum(x['peak_N']>7.5 for x in q),sum(x['false'] for x in q),
                   sum(x['trip'] for x in q),sum(x['slide_mm']>2 for x in q))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--summary',action='store_true')
    ap.add_argument('--record',action='store_true')
    args=ap.parse_args()
    if not args.summary:
        build()
        I.build()
        rows=collect(screen,[(m,i) for i in range(96) for m in MECH],every=12)
        evidence('recovery',rows,args.record)
    else:
        rows=data('recovery')
    summary(rows)
