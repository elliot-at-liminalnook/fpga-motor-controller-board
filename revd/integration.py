"""Separate PWM frequency from integration error on the same held command history."""
import argparse
import numpy as np
from . import sample as S,study as T

TESTS={'slowest':(2,4,8,16),'slow':(2,4),'lost':(2,4)}


def job(i):
    out=[]
    for k in TESTS:
        for n in TESTS[k]:
            r=dict(axis=i,trial=k,step=n,delta_us=50./(n*S.options()[k].rate))
            try:
                r.update(S.experiment(i,k,refine=n))
            except (RuntimeError,ValueError,FloatingPointError) as ex:r['exception']=str(ex)
            out.append(r)
    return out


def report(rows):
    old=T.data('sample')
    for k in TESTS:
        print(k,'substeps errors changed (common vs last) seven wins, max fine delta gf, peak A')
        a=[r for r in old if r['trial']==k]
        groups=[a]+[[r for r in rows if r['trial']==k and r['step']==n] for n in TESTS[k]]
        for q in groups:
            T.require([r['axis'] for r in q]==list(range(S.N)),'axis loss')
            common=[(u,v) for u,v in zip(q,groups[-1]) if not ('exception' in u or 'exception' in v)]
            clean=[r for r in q if 'exception' not in r]
            print(q[0].get('step',1),len(q)-len(clean),sum(u['wins']!=v['wins'] for u,v in common),
              sum(all(v['wins'].values()) for v in clean),
              round(max((abs(u['step_gf']-v['step_gf']) for u,v in common),default=0.),5),
              round(max((v['worst_A'] for v in clean),default=0.),5))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--summary',action='store_true')
    args=cli.parse_args()
    if args.summary:rows=T.data('integration')
    else:
        S.K.build('sample')
        rows=T.collect(job,range(S.N),every=6)
        T.evidence('integration',rows,args.record)
    report(rows)
