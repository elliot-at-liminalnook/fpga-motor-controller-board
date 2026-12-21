"""Supply substitution by matching rotor motion per fingertip travel."""
from functools import lru_cache
from dataclasses import replace
import argparse
from .. import drives as D,rapid,study as T,results as R,panel as H
from .trials import plans

SEED=802489354
ARMS=('robust','middle','match75','alternate','match50')


def options(gear):
    # r measures to the cord center, including half the 0.3048 mm line.
    target=D.motor('drum100s').mpr
    out=[]
    for tenth in range(32,66):
        path=D.Path(gear,tenth/10)
        motor=path.model()
        force=motor.npa*(motor.transient-motor.loss)
        valid=.8*force>=6.55 and path.drum_mm-1.5-.1524>=1.5
        out.append(dict(radius_mm=path.drum_mm,weak_N=.8*force,match=abs(motor.mpr/target-1),
               speed_mm_s=1000*motor.radius*motor.free,valid=valid))
    return out


def pick(gear):
    return min((x for x in options(gear) if x['valid']),key=lambda v:v['match'])


@lru_cache
def proposal(k):
    T.require(k in ARMS,'gear arm')
    if not k.startswith('match'):return plans()[k]
    gear=int(k[5:])
    p=D.Path(gear,pick(gear)['radius_mm'])
    T.require(D.PATHS.setdefault(k,p)==p,'conflicting path')
    base=plans()['robust']
    return replace(base,label=k,layout=replace(base.layout,drive=k))


def trial(pair):
    k,i=pair
    return [H.case(k,proposal(k),i,SEED,0,runner=rapid.accelerated)]


def summary(rows):
    T.require([(x['design'],x['pair'],x['seed']) for x in rows]==
        [(k,i,SEED) for k in ARMS for i in range(120)],'gear membership')
    out={}
    for k in ARMS:
        part=[x for x in rows if x['design']==k]
        out[k]=R.common(part,rows[:120])[0]
        print(k,[v['done'] for v in out[k].values()],out[k]['7']['moved'])
    return dict(tasks=out,search={str(g):options(g) for g in (50,75)},
                picks={str(g):pick(g) for g in (50,75)})


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--record',action='store_true')
    p.add_argument('--summary',action='store_true')
    args=p.parse_args()
    T.require(not(args.record and args.summary),'readback only')
    if args.summary:rows=T.data('market_gears')
    else:
        H.M.I.build()
        rapid.F.build()
        plans()
        rows=T.collect(trial,[(k,i) for k in ARMS for i in range(120)],every=60)
        T.evidence('market_gears',rows,args.record)
    T.check_or_save(T.EVIDENCE/'market_gears.json',T.pack(summary(rows)),args.record)
