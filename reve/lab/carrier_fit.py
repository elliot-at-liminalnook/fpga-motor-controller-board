"""Check two phase-current deadlines under the same stationary variations."""
from dataclasses import asdict,replace
import argparse
import json
import numpy as np

from . import carrier as b,coast_compare as cc,regulation_search as rs
from .records import check,EVIDENCE,receipt

NAME='carrier'
PATH=EVIDENCE/(NAME+'.json')
INPUTS=[*rs.INPUTS,rs.__file__,b.__file__,__file__,'docs/rev-e/CARRIER-TEST.md',
          EVIDENCE/'regulation.json']
D=b.Target
CASES={
    'fast_short':D(0,3150,8,820,1.27,1.,.006),
    'fast_soft':D(0,2350,20,820,1.27,1.,.006),
    'fast_mid':D(0,3150,20,820,1.27,1.,.006),
    'fast_full':D(0,3820,20,820,1.27,1.,.006),
    'fast_smooth':D(0,3400,28,700,1.26,1.,.038),
    'fast_pushed':D(0,4350,20,820,1.27,1.,.006),
    'late_short':D(1,1900,20,820,1.27,1.,.006),
    'late_soft':D(1,1550,32,820,1.27,1.,.006),
    'late_mid':D(1,1900,32,820,1.27,1.,.006),
    'late_full':D(1,2070,40,820,1.27,1.,.006),
    'late_smooth':D(1,1960,36,700,1.26,1.,.038),
    'late_pushed':D(1,2350,32,820,1.27,1.,.006),
}


def options():
    methods={'fast_pi':b.Fit(0,3150.,(0.,)),'late_pi':b.Fit(1,1900.,(0.,)),
             'fast_direct':b.Fit(0,3150.,(1.,)),'late_direct':b.Fit(1,1900.,(1.,))}
    skipped={}
    for k,p in CASES.items():
        try:methods[k]=b.fit(p)
        except ValueError as e:skipped[k]=str(e)
    return methods,skipped


def methods():
    r=json.loads(PATH.read_text())['results']
    return {n:b.Fit(**r['fits'][n]) for n in r['selected']}


def test_results(n,d):
    cases=[]
    repeat=[]
    for label,x in b.scope():
        t=b.profile(x,d)
        tag=dict(config=n,group=label,**asdict(x))
        cases.append(dict(**tag,**t))
        if label=='nominal' or abs(t['margin']-45.)<.42 or abs(t['band']-1000.)<20.:
            y=b.profile(x,d,m=4)
            repeat.append(dict(**tag,shift=y['margin']-t['margin'],change=y['band']-t['band'],
                            first=t['good'],after=y['good']))
    return cases,repeat


def run(record=False):
    options_,misses=options()
    rows=[]
    refined=[]
    selected=[]
    for k,d in options_.items():
        results,mesh=test_results(k,d)
        rows+=results
        refined+=mesh
        if all(r['good'] for r in results if r['group']!='outside'):
            selected.append(k)
        print(k,sum(r['good'] for r in results),k in selected,flush=True)
    summary=[]
    for key,cases in cc.group(rows,['config','group']):
        summary.append(dict(**key,count=len(cases),passed=sum(r['good'] for r in cases),
             **{k:max(r[k] for r in cases) for k in ('pole','memory','high','settle_ms')},
             **{k:min(r[k] for r in cases) for k in ('issue_margin','stage_margin','band')}))
    check(336*len(options_)==len(rows) and len(selected)>=2,'grid coverage')
    files=cc.write(NAME,[('grid',rows,True),('refine',refined,False),
                  ('methods',summary,False)],record)
    receipt(NAME,INPUTS,dict(sample=b.TS,lag_s=b.SHIFT*b.TS,profiles={k:asdict(d) for k,d in CASES.items()},
           fits={k:asdict(d) for k,d in options_.items()},selected=selected,skipped=misses),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
