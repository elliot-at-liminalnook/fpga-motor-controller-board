"""A second rise in normal force. Keep wear, current, support and slip disagreement visible."""
import argparse
from dataclasses import replace,asdict
from itertools import product
import json
import numpy as np

from . import brush_trials as t
from .brush_trials import P,check,D,base,Catch,ORIGINAL,TIGHT,EVIDENCE,write,receipt,r
from . import cohort
from .coast_compare import group

INPUTS=[*t.INPUTS,t.__file__,__file__,'docs/rev-e/CATCH-TEST.md']
RESEARCH=(ORIGINAL,Catch('higher',6.9,6.9),Catch('limit',7.1,7.1),
          *(Catch('after_'+str(n),6.55,7.05,n,440.,50.) for n in (8,14,22)),
          Catch('projected',6.55,7.05,8,440.,50.,3.,.25))
PAGES={'selection':2,'challenge':2,'confirmation':4}
TYPES={'selection':['original'],
       'challenge':['original','bump','hot','slip2','slip8','layer2','layer8'],
       'confirmation':['original','layer4']}


def identity(stage,page):
    return int(cohort.rng(stage,19000+page,'task',31911).integers(1,1<<30))


def designs(stage):
    if stage=='selection':return RESEARCH
    sel=json.loads((EVIDENCE/'grip_late_selection.json').read_text())
    best=next(g for g in RESEARCH if g.name==sel['results']['chosen'])
    return tuple(dict.fromkeys([ORIGINAL,best]))


def jobs(stage):
    for page in range(PAGES[stage]):
        draw=identity(stage,page)
        o=P.bank(draw)
        force=9.80665*o['m'][:120]/(t.CUT*o['mu'][:120].sum(1))
        moving=force/o['kin'][:120]
        ids=np.flatnonzero((force>4.55)&(moving>=6.1)&(moving<=6.8))[:6]
        for idx in ids:
            yield stage,page,draw,int(idx),float(force[idx]),float(moving[idx])


def exercise(task):
    stage,page,seed,i,static,sliding=task
    tag=dict(lot=stage,page=page,pair=i)
    plans=designs(stage)
    dev=[base.h.L.hardware(seed,2*i+n,base.stock())[0] for n in (0,1)]
    valid=all(x is not None for x in dev)
    place=dict(**tag,seed=seed,static=static,kinetic=sliding,ready=int(valid))
    rows=[];trace=[]
    if not valid:return place,rows,trace
    for test in TYPES[stage]:
        material='medium' if test.startswith('layer') else 'simple'
        slices=int(test[-1]) if test[-1].isdigit() else 1
        bump=.00025 if test=='bump' else 0.
        setup=replace(TIGHT,extreme='hot',sample=t.SLOW) if test=='hot' else TIGHT
        reference=None
        for option in plans:
            # Each quiet control must use the same policy as the disturbed grasp.
            y,z=[t.response(dev,seed,i,setup,option,loss,material,slices,bump) for loss in (.55,1.)]
            report=t.measure(y,z,setup)
            check(not report['trip_mismatch'],'joint accounting')
            alarm=int(np.argmax(y.alarm)) if y.alarm.any() else len(y)
            if reference is None:reference=y[:alarm].copy()
            else:check(np.array_equal(y[:alarm],reference),'anticipation')
            top=max(float(y.peak.max()),float(z.peak.max()))
            bad=int(bool(report['over_force'] or report['trip'] or report['gated']
                         or report['over'] or report['false']))
            ident=dict(**tag,model=test,law=option.name)
            rows.append(dict(**ident,**report,hazard=bad,peak_both=top,
                     first_drop=int(np.any(y.height[P.EVENT:]<.018)),
                     safety_trip=bool(y.allowed.any() or z.allowed.any()),
                     integration=max(abs(y.integrator).max(),abs(z.integrator).max()),
                     energy=max(abs(y.balance).max(),abs(z.balance).max())))
            if stage=='confirmation' and page==0 and i in [j[3] for j in list(jobs(stage))[:3]]:
                trace.extend(t.traces(ident,y,10))
    print(stage,page,i,len(rows),sum(z['usable'] for z in rows),flush=True)
    return place,rows,trace


def select(rows):
    scores=[]
    for order,policy in enumerate(RESEARCH):
        a=[z for z in rows if z['law']==policy.name]
        check(a,'missing option')
        scores.append((sum(z['hazard'] for z in a),-sum(z['usable'] for z in a),
                  float(max(z['peak_both'] for z in a)),order,policy.name))
    return min(scores)[-1]


def run(stage,record=False,workers=1):
    fresh=[identity(label,page) for label in PAGES for page in range(PAGES[label])]
    prior={base.seed(s,i) for s in cohort.LOTS for i in range(56)}
    check(len(set(fresh))==8 and not (set(fresh)&prior),'cohort overlap')
    candidates=designs(stage)
    inputs=INPUTS.copy()
    if stage!='selection':
        inputs.extend([EVIDENCE/'grip_late_selection.json',EVIDENCE/'grip_late_selection-trials.csv'])
    roster,data,trace=t.run_batch(list(jobs(stage)),exercise,workers)
    check(len(data)==sum(x['ready'] for x in roster)*len(candidates)*len(TYPES[stage]),
          'incomplete study')
    picks=select(data) if stage=='selection' else candidates[-1].name
    summary=list(t.summary(data,['model','law']))
    name='grip_late_'+stage
    groups=[('roster',roster,False),('trials',data,False),('summary',summary,False)]
    if trace:groups.append(('waves',trace,True))
    files=write(name,groups,record)
    receipt(name,inputs,dict(pairs=len(roster),trials=len(data),chosen=picks,
         hardware=asdict(TIGHT),policies=[asdict(a) for a in candidates]),record,files)
    print(name,picks)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('stage',choices=list(PAGES))
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
