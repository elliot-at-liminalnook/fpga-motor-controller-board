"""Replay selected ordinary-panel cases and check them against the original scores."""
from __future__ import annotations
import argparse
import numpy as np
from . import panel as H, results as R, study as T

P=H.P
SCENES=((0,26),(0,43),(1,6),(0,56),(0,45))
DESIGNS=('chosen','reference','C','pivot','rack','remote')
FIELDS=['height','command','left','right','estimated','peak','reading','shear','slide','alarm','trip','travel']


def replay(label,page,i,record):
    s=H.seed(page)
    spec=H.recipe(label)
    obj=P.bank(s)
    info=record['jobs']['7']
    mass=obj['m'][i]
    static=mass*9.80665/(.55*sum(obj['mu'][i]))
    summary=H.serialize(dict(page=page,pair=i,design=label,metric=info,
                       mass_g=mass*1000,static=static,kinetic=static/obj['kin'][i]))
    axes=[H.L.hardware(s,j,spec) for j in (2*i,2*i+1)]
    if any(p is None for p,r in axes):
        T.require(info['refused'],'missed refusal')
        return summary
    ps=[p for p,r in axes]
    z=P.grip(ps,i,s,rate=240.)
    y=P.grip(ps,i,s,drop=.55,rate=240.)
    grade=P.traction(y,z)
    T.require(all(info[k if k!='success' else 'original']==v for k,v in H.serialize(grade).items()),
              'trace contradicts archived metrics')
    # At each millisecond retain one sample and both peak and trip over
    # the following bucket. Keep all original decision metrics as well.
    def pack(field):
        sl=slice(P.EVENT-1000,None,20)
        if field in ('peak','trip'):
            a=y[field][sl.start:].reshape(-1,20).max(1)
        elif field=='slide':a=np.maximum(abs(y.slideL),abs(y.slideR))[sl]*1000.
        else:
            a=y[field][sl]
            if field in ('height','travel'):a=a*1000.
        return np.round(a,4).tolist() if field not in ('trip','alarm') else a.astype(int).tolist()
    return summary|dict(samples={k:pack(k) for k in FIELDS})


def run():
    out=[]
    for design in DESIGNS:
        ref=R.checked(design)
        for page,i in SCENES:
            out.append(replay(design,page,i,ref[page*120+i]))
    return out


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    T.check_or_save(T.EVIDENCE/'story.json.gz',T.pack(run()),cli.parse_args().record)
