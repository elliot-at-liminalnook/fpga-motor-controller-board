"""Freeze controllers, interventions and geometry before seeing the test population."""
from dataclasses import replace,asdict
import argparse
import json
from . import study as T,search as S,panel as H
L=H.L
LABELS=('chosen','pivot','rack','remote','default','rounded','initial','service','worn','stale')


def entries():
    scores=json.loads((T.EVIDENCE/'round2.json').read_text())
    parents=S.parents(scores,1)
    T.require(parents==['seat-018','cassette-014','rack-013','remote-019'],'selection changed')
    T.require(max(scores,key=lambda k:scores[k]['objective'])==parents[1],'leader changed')
    d={}
    for k,label in zip(parents,('pivot','chosen','rack','remote')):
        z=scores[k]
        T.require(z['n']==128 and not z['errors'],'unresolved search')
        s,c=S.decode(z['group'],z['point'])
        d[label]=L.Recipe(label,s,c)
    d['default']=L.Recipe('default',L.A.WIDE)
    a=d['chosen']
    # Nominal gauges and rounded stops, 14-bit pickup. An intervention,
    # not a new optimization. Retain the same controller parameters.
    s=replace(a.layout,length=.025,end_rate=5200.,engagement=.000625,cpr=16384,
              normal_scale=2.25,stroke=.00865,thickness=.000125,guide_rate=125.*(.125/.12)**3)
    d['rounded']=replace(a,label='rounded',layout=s)
    for stage in ('initial','service','worn','stale'):
        d[stage]=replace(a,label=stage,state=stage)
    T.require(set(d)==set(LABELS),'missing architecture')
    return d


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    d=entries()
    T.check_or_save(H.PLANS,T.pack({k:asdict(v) for k,v in d.items()}),p.parse_args().record)
    for k in LABELS:T.require(H.recipe(k)==d[k],'lost parameters')
    print(' '.join(LABELS))
