"""Separate successful qualification from an actually correct torque response."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace,dataclass
import argparse
import json
from collections import Counter
import numpy as np

from ..controller import verify_effort as observe
from . import mesh_cases as g
from .mesh_cases import m,w,j,check,cc,receipt,S,Friction

INPUTS=[*g.INPUTS,g.__file__,__file__,observe.__file__,'docs/rev-e/FINE-TEST.md',
        m.EVIDENCE/'mesh_lab.json']
BANDS=(.55,.70,.85,1.)
LOTS={'selection':range(8620,8626),'challenge':range(8650,8654),'confirmation':range(8700,8712)}
TASKS=(0,2,5,8,11,18,23,25,28,34,37,39,40)
LEVELS={'preloaded':20.,'small':50.}
MUTATIONS=('standard','gain','misread','offset','hot','cold','repeat','disturbed','free','lost_scale')


@dataclass(frozen=True)
class Option:
    ident:str
    law:j.Profile
    weight:float=1.


def qualify(r,s):
    if r.warning:return
    picked=next(u for u in w.methods(r) if u.name==r.choice)
    yield Option('fit',picked)
    if r.choice!='preview':yield Option('simple',j.LINE)
    if s.condition=='small':
        for name,p,i in (('medium',.20,.07),('high',.20,.15),('hold',.05,.26)):
            yield Option(name,replace(picked,kp=p,ki=i))
        if picked.law==3:
            yield Option('less',picked,.80)
            yield Option('more',picked,1.20)
        yield Option('original',j.LEGACY)
        if (r.choice=='interval' and
            abs(r.drive.beta*(1.+s.eta)/(1.-s.eta)-1.)<=.05):
            yield Option('dry',m.basic.DRY)


def assess(fn,x,s,plant,ctrl,r,hz,stream):
    reason=''
    observed=None
    spec=replace(s,hz=hz)
    z=w.trace(fn,x,spec,plant,ctrl.law,r,ctrl.weight,stream)
    result=w.t.sampled(z,x.d.m.K,s.gear)
    model=observe.Tone(s.sign*spec.bias,s.sign*spec.tone,hz)
    try:observed=observe.assess(result,model)
    except w.Refusal as e:reason=str(e)
    risk=int(np.any(z['reason']))
    check(not risk or reason,'stopped motion passed')
    return dict(Hz=hz,level=ctrl.weight,stopped=risk,
           source=ctrl.law.name,option=ctrl.ident,accepted=int(not reason),
           code=int(max(z['reason'])),suggestion=reason,
           score=observed.score() if observed else 1000.,
           pressure_error=observed.error if observed else '',
           gain=observed.gain if observed else '',age_deg=observed.delay_deg if observed else '',
           span=observed.maximum if observed else '',gap=observed.sensor_scale if observed else '',
           peak_read=observed.peak if observed else '',peak_actual=max(z['top']),
           peak_A=max(z['peak']),heat_J=sum(z['thermal'])*j.T)


def rated(fn,x,s,plant,c,r,history):
    v=s;commands=None
    if history:
        steps=(0.,.80,.14,.0)
        prior=w.t.program(s.bias_scale,-s.sign,steps=steps)
        pad=np.zeros((2400-len(prior),3))
        commands=np.vstack((prior,pad,j.schedule(s)))
        check(len(commands)==s.n+2400 and s.hz==50.,'periodic window')
        v=replace(s,n=len(commands))
    z=w.trace(fn,x,v,plant,c.law,r,c.weight,stream=54003,command=commands)
    row=j.statistics(x,v,c.law,z)
    return dict(**row,option=c.ident,within=int(row['accepted'] and
          row['peak_load_Nm']<=1.20*(s.bias+s.tone) and row['total_pct']<=LEVELS[s.condition]))


def one_grade(fn,x,s,plant,r,label,tag):
    base=dict(**tag,condition=s.condition,choice=r.choice,warning=r.warning,intended=LEVELS[s.condition])
    attempts=[]
    candidates={}
    cut=False
    best=''
    score=1000.
    for opt in qualify(r,s):
        test=assess(fn,x,s,plant,opt,r,37.5,54001)
        attempts.append(dict(**base,**test))
        # Synthetic alternatives are retained even after a trip.
        # They do not restore qualification for this installation.
        cut|=bool(test['stopped'])
        candidates[opt.ident]=opt
        if test['score']<score:score=test['score'];best=opt.ident
    cert=1000.
    if best and not cut:
        test=assess(fn,x,s,plant,candidates[best],r,62.5,54002)
        attempts.append(dict(**base,**test))
        cut|=bool(test['stopped'])
        cert=test['score']
    # The verification portion is separate from selection.
    current=replace(s,efficiency=1.-(1.-s.loss)*(.67 if label=='hot' else 1.19)) if label in (
                   'cold','hot') else s
    if label=='disturbed':current=replace(current,zero=.002*s.bias_scale,delay=5)
    if label=='repeat':current=replace(current,gain=current.gain*.99)
    track=[]
    # Always retain conventional feedback, even on rejected installations.
    if 'original' not in candidates:candidates['original']=Option('original',j.LEGACY)
    if 'simple' not in candidates and r.choice!='preview':candidates['simple']=Option('simple',j.LINE)
    for k,law in candidates.items():
        result=rated(fn,x,current,plant,law,r,label=='repeat')
        track.append(dict(**result,spec=tag['spec'],lot=tag['lot'],stress=label,
                   site_loss=s.loss,test_loss=current.loss,pick=int(k==best)))
    correct={q['option']:q['within'] for q in track}
    successes=any(correct.values())
    primary=next((q for q in track if q['option']==best),None)
    ratio=max(score,cert)/LEVELS[s.condition] if best and not cut else 1.e4
    decision=dict(**base,joint_stopped=int(cut),winner=best,first=score,second=cert,
               fraction=ratio,alternatives=len(candidates),attempts=len(attempts),
               setup_s=(len(attempts)*.16+.384),
               earlier=int(bool(r.choice)),earlier_good=correct.get('fit',0),
               opportunity=int(successes),qualified_truth=correct.get(best,0),
               observed_pct=primary['total_pct'] if primary else '',
               peak_Nm=primary['peak_load_Nm'] if primary else '',
               actual_stop=primary['first'] if primary else '',
               original=correct['original'])
    return decision,attempts,track


def site(lot,i,k,s,plant):
    sub=m.cohort.rng(lot,i,'assembly',60000+k)
    b=s.bias_scale
    if lot=='selection' and i==8620:return s,plant
    loss=1.-(1.-s.loss)*sub.uniform(.72,1.05)
    s=replace(s,efficiency=loss,stiffness=s.stiffness*sub.uniform(.92,1.1),
           rotor=sub.uniform(.85,1.22),zeta=s.zeta*sub.uniform(.85,1.20),
           gain=sub.uniform(.999,1.001),zero=b*sub.uniform(-.00035,.00035),
           noise=sub.uniform(.25,.50),sign=int(sub.choice([1,-1])),
           delay=int(sub.choice([1,2,2,2,3])))
    if plant.shape!='dry':
        plant=replace(plant,spread=plant.spread*sub.uniform(.48,2.),
            asym=sub.uniform(-.03,.03))
    return s,plant


def simulated(fn,codec,i,lot):
    all_stations=[];queries=[];scores=[];cases=[]
    base={};conditions=list(g.conditions())
    for k in (TASKS if lot!='challenge' else (0,5,23,25,39)):
        _,s,plant=conditions[k]
        s,plant=site(lot,i,k,s,plant)
        if s.name not in base:base[s.name]=j.arrange(codec,lot,i,s,not s.real)
        x=base[s.name]
        records={}
        for label in (MUTATIONS if lot=='challenge' else ('standard',)):
            u=s;a=plant
            if label=='gain':u=replace(s,gain=.75);a=replace(plant,motor_gain=.75)
            if label=='misread':u=replace(s,gain=.994)
            if label=='offset':u=replace(s,zero=s.bias_scale*.003)
            key=u,a
            if key not in records:records[key]=w.measure(fn,x,u,a)
            z,v,prior,basic=records[key]
            if label in ('free','lost_scale'):
                prior=w.advise(replace(v,restrained=label!='free',scale_checked=label!='lost_scale'),u.bias_scale)
            if not x.d.accepted:
                prior=w.Advice(None,None,'','Verify pole count, phase and encoder calibration first.')
            tag=dict(lot=lot,index=i,spec=k,stress=label,motor=u.name)
            all_stations.append(dict(**tag,degree=u.stiffness,eta=u.loss,sign=u.sign,
                         inertia=u.rotor,reading=u.gain,zero=u.zero,shift=u.delay,shape=a.shape,
                         spread=a.spread,aligned=int(not prior.warning),issue=prior.warning,
                         reset=basic['cause'],motor_cal=int(x.d.accepted),choice=prior.choice))
            for grade in LEVELS:
                verdict,probes,actual=one_grade(fn,x,replace(u,condition=grade),a,prior,label,tag)
                scores.append(verdict)
                queries.extend(probes)
                cases.extend(actual)
    print(i,len(scores),len(cases),len(queries),Counter(r['winner'] for r in scores),flush=True)
    return all_stations,scores,queries,cases


def rate(group,factor):
    def add(condition):return sum(int(condition(r)) for r in group)
    return dict(margin=factor,attempts=len(group),
          tripped=add(lambda r:r['joint_stopped']),
          earlier=add(lambda r:r['earlier']),earlier_good=add(lambda r:r['earlier_good']),
          correct=add(lambda r:r['fraction']<=factor and r['qualified_truth']),
          incorrect=add(lambda r:r['fraction']<=factor and not r['qualified_truth']),
          declined=add(lambda r:r['fraction']>factor and r['opportunity']),
          no_success=add(lambda r:r['fraction']>factor and not r['opportunity']),
          original=add(lambda r:r['original']))


def process(lot,workers=1,record=False):
    check(1<=workers<=4,'workers')
    sources=INPUTS.copy()
    name='fine_'+lot
    fn,codec,meta=w.build()
    if lot!='selection':
        file=m.EVIDENCE/'fine_selection.json'
        sources.append(file)
        locked=json.loads(file.read_text())['results']['chosen']
    with j.extended(),ThreadPoolExecutor(workers) as pool:
        data=list(pool.map(lambda i:simulated(fn,codec,i,lot),LOTS[lot]))
    observations,decisions,attempts,tests=[sum(q,[]) for q in zip(*data,strict=True)]
    counts=[];chosen={}
    for tag,group in cc.group(decisions,['condition','stress']):
        k=tag['condition']
        factors=BANDS if lot=='selection' else [locked[k]]
        series=[dict(**tag,**rate(group,f)) for f in factors]
        counts.extend(series)
        best=min(series,key=lambda r:(r['incorrect'],-r['correct'],r['margin']))
        chosen[k]=best['margin']
        for r in group:r.update(admit=int(r['fraction']<=best['margin']))
    files=cc.write(name,[('fitted',observations,True),('grades',decisions,True),
             ('probes',attempts,True),('tests',tests,True),('score',counts,False)],record)
    receipt(name,sources,dict(build=meta,chosen=chosen,indices=list(LOTS[lot]),runs=len(tests),
                                probes=len(attempts)),record,files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lot',choices=tuple(LOTS))
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--record',action='store_true')
    process(**vars(parser.parse_args()))
