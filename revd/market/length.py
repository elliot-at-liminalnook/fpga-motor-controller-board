"""Test the strength counterexample on a new population using longer full-width guides."""
from dataclasses import replace,dataclass
from functools import lru_cache
import argparse
import numpy as np
from .. import panel as H, rapid, results as R, study as T, assembly as A, coach
from .optimize import Stock,rate,STEEL
from .trials import plans

STATION=1980359240
SEED=980359239
NAMES=('short','single','wrong','reclamp')


@dataclass(frozen=True)
class OneSize(Stock):
    def stock_guide(self,z,f,w):
        # Same lot, same thickness band as the springs.
        return super().stock_guide(dict(z,guide=1.2*z['strip']),f,w)


@lru_cache
def proposal(label):
    base=plans()['robust']
    old=base.layout
    if label=='short':return base
    T.require(label in NAMES,'unknown intervention')
    L=.070
    s=OneSize(**(vars(old)|dict(thickness=STEEL['s8'],guide_length=L,guide_rate=rate(STEEL['s8'],L))))
    if label in ('wrong','reclamp'):
        # Accidental 10 mil secondary replacement with or without corrected seat.
        length=.024 if label=='reclamp' else s.stiff_length
        s=replace(s,stiff=STEEL['s10'],stiff_length=length,end_rate=rate(STEEL['s10'],length))
    return replace(base,label=label,layout=s)


def examine():
    b=A.shop.Batch(STATION,200)
    out={}
    for k in NAMES:
        r=proposal(k)
        out[k]={}
        for mpa in (250,320,400,965):
            w=replace(r.world,temper=mpa*1e6)
            v,_,(z,m,f)=coach.run(b,r.layout,w)
            t=coach.R.table(v,b)['final']
            # Retain original unsafe definition AND count accepted stress violations.
            bending=np.maximum(m['guide_stress'],m['stress'])
            t.update(bending_mpa=np.percentile(bending/1e6,[50,95,100]).tolist(),
                     stress_clear=int(((bending>=w.temper)&v['final']['ready']).sum()),
                     any_danger_clear=int((((bending>=w.temper)|v['final']['hazardous'])&
                                            v['final']['ready']).sum()))
            out[k][str(mpa)]=t
            print(k,mpa,t['good'],t['miss'],t['stress_clear'],t['false_hold'],flush=True)
    return out


def trial(pair):
    k,i=pair
    return [H.case(k,proposal(k),i,SEED,0,runner=rapid.accelerated)]


def summary(rows):
    T.require([(u['design'],u['pair'],u['seed']) for u in rows]==
        [(k,i,SEED) for k in NAMES for i in range(120)],'lot')
    out={}
    for k in NAMES:
        part=[u for u in rows if u['design']==k]
        f,_=R.common(part,rows[:120])
        out[k]=f
        print(k,[v['done'] for v in f.values()])
    return out


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--record',action='store_true')
    p.add_argument('--summary',action='store_true')
    args=p.parse_args()
    T.require(not(args.record and args.summary),'no rewriting from summary')
    stress=examine()
    if args.summary:
        rows=T.data('market_length')
    else:
        H.M.I.build()
        rapid.F.build()
        rows=T.collect(trial,[(k,i) for k in NAMES for i in range(120)],every=60)
        T.evidence('market_length',rows,args.record)
    T.check_or_save(T.EVIDENCE/'market_length.json',
                    T.pack(dict(stress=stress,tasks=summary(rows))),args.record)
