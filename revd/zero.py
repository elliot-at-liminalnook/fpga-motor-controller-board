"""Can the actuator know that a stationary pad has nothing touching it?"""
import argparse
import numpy as np
from . import duty as D,study as T

SEED=39170182
CASES=('clear','near','residual','misleading')
POLICIES=('locked','encoder','marker','window','oversight')


def sight(gap,local,error,offset,blocked):
    # Hypothetical station cameras, in metres. A clear feature 0.4 mm
    # from the actual contact path can be visible behind a trapped thread.
    return dict(marker=gap-local+error+offset+blocked,
                window=gap-local+.8*error+.6*offset,
                oversight=gap-local+error+offset+blocked)


def select(views,mode,permission):
    if mode=='locked':return False
    if mode=='encoder':return permission
    T.require(mode in views,'view')
    needed=.000300 if mode=='oversight' else .000180
    return bool(permission and views[mode]>needed)


def record(p,gap,bias,seed,i,blocked):
    plan=D.cycles(2.5,gap)+D.cycles(2.5,.0012)
    def go(enable):return D.run(p.modify(rig={'return_bias':bias}),plan,D.Thermal(retare=enable))
    a,b=go(0),go(1)
    T.require(np.array_equal(a[:499],b[:499]),'different prefix')
    rng=np.random.default_rng([seed,i,18437])
    sys=np.random.default_rng([seed,i//24,2903])
    # One image before the end of the first opening. Neither sensor
    # gets the force. Only the marker sees the apparent background.
    view=sight(gap,b.close_mm[498]*.001,rng.normal(0.,40.e-6),sys.normal(0.,50.e-6),blocked)
    t=slice(579,588)
    def touch(y):return dict(true_gf=float(y.actual[t].mean()/D.GF),
         seen_gf=float(y.estimated[t].mean()/D.GF),trip=int(max(y.trip)>0.))
    return dict(gap_um=1.e6*gap,bias=bias,near_gf=float(a.actual[499]/D.GF),
          peak_gf=float(a.peak[480:500].max()/D.GF),views_um={k:v*1.e6 for k,v in view.items()},
          take={k:int(select(view,k,bool(b.tare_count[499]))) for k in POLICIES},
          bad=int(a.peak[480:500].max()>.001),accepted_bad=int(b.hidden_zero[499]),
          adjusted=touch(b),fixed=touch(a))


def trial(i):
    p=D.C.unit(SEED,i)[0].modify(world=D.C.M.C.STATION_OBJECT)
    gen=np.random.default_rng([SEED,i,731])
    bias=gen.uniform(-.33,-.08)
    gap=gen.uniform(.1e-6,.000045)
    output=[]
    # Same physical motion on residual and misleading. Only the line
    # of sight changes. Give the first two cases the same return preload.
    for mode in CASES[:-1]:
        x=record(p,dict(clear=.0012,near=.00025,residual=gap)[mode],bias,SEED,i,0.)
        output.append(dict(pair=i,scene=mode,**x))
    y=output[-1]
    v=y['views_um'].copy()
    v['marker']+=400.;v['oversight']+=400.
    obs={k:t*1.e-6 for k,t in v.items()}
    output.append(y|dict(scene='misleading',views_um=v,
            take={k:int(select(obs,k,bool(y['take']['encoder']))) for k in POLICIES}))
    return output


def measure(rows):
    for scene in CASES:
        q=[x for x in rows if x['scene']==scene]
        for k in POLICIES:
            y=[x['adjusted' if x['take'][k] else 'fixed'] for x in q]
            actual=np.array([a['true_gf'] for a in y])
            seen=np.array([a['seen_gf'] for a in y])
            print(scene,k,'actual contact, zero updates, false updates, error >.5gf, missed',
                 sum(x['bad'] for x in q),sum(x['take'][k] for x in q),
                 sum(x['take'][k]*x['bad'] for x in q),sum(abs(actual-1.)>.5),
                 sum((abs(actual-1.)>.5)&(abs(seen-1.)<.10)))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--summary',action='store_true')
    args=p.parse_args()
    if args.summary: rows=T.data('zero')
    else:
        D.K.build('duty')
        rows=T.collect(trial,range(120))
        T.evidence('zero',rows,args.record)
    measure(rows)
