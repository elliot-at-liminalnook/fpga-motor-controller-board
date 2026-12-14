"""Measure resolved current steps in motion, under load and near zero across three fixtures."""
from dataclasses import replace
import argparse
import math
from statistics import fmean as mean,pstdev
from . import ranges,model
from .ranges import TINY,Rig,Experiment
from .held import HERE,EVIDENCE,canonical,digest,need
from .baseline import rounded,save,tab

TICK=50.e-6


def plan(label,rig,move,angle=0.,quick=False):
    p=rig.p
    n=round(math.tau/(p['gear']*7*p['speed']*TICK)) if move else 120
    speed=math.tau/(p['gear']*7*n*TICK) if move else 0.
    tiny=TINY[rig.name]
    load=p['continuous']
    data=[(0.,0.,speed*min(1.,max(0.,(k-9)/60.))) for k in range(140)]
    steps=[('zero',0),('up',tiny),('return',0),('down',-tiny),('again',0),
           ('load',load),('stronger',load+tiny),('reload',load),('weaker',load-tiny)]
    if quick:
        steps=[('zero',0),('up',tiny),('load',load)]
        n=min(120,n)
    windows=[]
    for phase,v in steps:
        # Observe only after 5 ms settling time. Do not reset the loop.
        begin=len(data)
        data.extend([(v,-v,speed)]*(n+100))
        windows.append((phase,begin,begin+100,n))
    return Experiment(rig.name+'_'+label,rig,tuple(data),angle),windows


def scenarios(name):
    r=Rig(name)
    yield plan('stationary',r,False)
    yield plan('tilted',r,False,47.)
    yield plan('turning',r,True)
    yield plan('drift',replace(r,factor=1.005,bias=TINY[name],noise=TINY[name]*.20),True)
    yield plan('wrong_gear',replace(r,wrong_ratio=True),True,quick=True)
    yield plan('wrong_gain',replace(r,factor=.5),False,quick=True)


def summary(exp,windows,data):
    facts=[]
    cuts=[]
    for a in 'ab':
        mask=1 if a=='a' else 2
        bad=next((x for x in data if not int(x['live'])&mask or not x['permit']
                  or not int(x['feedback'])&mask),None)
        v=exp.values[-1][2]
        header=dict(case=exp.label,axis=a.upper(),joint_rad_s=v if a=='a' else -v)
        prev=0.
        for step,begin,start,n in windows:
            sample=data[start:start+n]
            if bad is not None and bad['period']<start+n:
                break
            def get(k):return [x[a+'_'+k] for x in sample]
            actual=get('q')
            sensed=get('sensed')
            desired=exp.values[start][0 if a=='a' else 1]
            if n>120 and v:
                expected=v*TICK*exp.rig.p['gear']*7*(1 if a=='a' else -1)
                angles=get('electrical')
                need(all(abs(math.remainder(y-x-expected,math.tau))<1.e-7
                         for x,y in zip(angles,angles[1:])), 'Inconsistent speed')
            hull=data[begin:start+n]
            gap=mean(actual)-prev if step in ('up','down','stronger','weaker') else ''
            prev=mean(actual)
            facts.append(rounded(dict(header,step=step,cycles=n,target_A=desired,
                received_A=mean(get('received')),limited_A=mean(get('limited')),
                mean_A=prev,error_mA=1000*(prev-desired),change_mA=1000*gap if gap!='' else '',
                sensed_A=mean(sensed),difference_mA=(mean(sensed)-prev)*1.e3,
                cycle_std_mA=1000*pstdev(actual),mean_d_A=mean(get('d')),
                cycle_span_A=mean(get('hi'))-mean(get('lo')),peak_phase_A=max(get('peak')),
                transient_A=max(r[a+'_peak'] for r in hull),
                mean_dc_W=mean(get('dc')),mean_winding_W=mean(get('coil')),
                peak_output_error_rad=max(map(abs,get('output_error'))))))
        cuts.append(rounded(dict(header,status='stopped' if bad else 'live',
            stop_ms=.05*(1+bad['period']) if bad else '',
            disagreed=any(int(r['disagreement'])&mask for r in data),
            clipped=any(int(r['excess'])&(7<<(3*(mask-1))) for r in data),
            old_phase=any(r['old'] for r in data),
            guard=any(r['fixture']>=0 for r in data),
            zero_command_start_A=max(r[a+'_peak'] for r in data[:140]),
            peak_phase_A=max(r[a+'_peak'] for r in data))))
    return facts,cuts


def verify(record=False):
    model.check_sources()
    results=[];stops=[]
    info=dict(analysis=digest(HERE/'precision.py'))
    for name in TINY:
        batch=list(scenarios(name))
        z,info[name]=ranges.evaluate([a for a,b in batch])
        for e,t in batch:
            rows,status=summary(e,t,z[e.label])
            results.extend(rows);stops.extend(status)
            print(e.label,len(rows),'plateaus',[x['status'] for x in status],flush=True)
    need(len(results)==234 and len(stops)==36,'Missing measurement interval')
    for r in stops:
        if r['case'].endswith('wrong_gear'):
            need(r['status']=='stopped' and r['disagreed'],'Wrong gearbox accepted')
        else:
            need(r['status']=='live','Missing enabled state')
    for r in results:
        gain=r['case'].endswith('wrong_gain')
        if gain and r['step']=='load':
            need(1.98<r['mean_A']/r['target_A']<2.02 and
                 .99<r['sensed_A']/r['target_A']<1.01,'Lost hidden doubling fixture')
        if not gain and r['change_mA']!='':
            sign=(1 if r['axis']=='A' else -1)*(1 if r['step'] in ('up','stronger') else -1)
            ratio=r['change_mA']*sign/(1000.*TINY[r['case'].split('_')[0]])
            need(.80<ratio<1.20,'Step sign or scale discrepancy')
    save(EVIDENCE/'precision.csv',tab(results),record)
    save(EVIDENCE/'precision-stop.csv',tab(stops),record)
    save(EVIDENCE/'precision.json',canonical(info),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
