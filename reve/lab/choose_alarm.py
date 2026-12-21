"""Search the false-stop / intervention frontier on fresh simulations."""
import argparse
from dataclasses import asdict
from itertools import product
import numpy as np

from . import gearing_alarm as initial,coast_compare as cc
from . import disagree as d
from .disagree import gate,check
from .records import receipt,EVIDENCE

INPUTS=[*initial.INPUTS,initial.__file__,EVIDENCE/'disagreement.json',__file__]
IDS=range(4600,4604)
ANGLE={'none':[0],'repeat':[8,20,120],'stationary':[1000,4200,7200],'flux':[512,720,900,1152],
       'hall':[8192,8704,9216,10240],'optical':[2752,3328,4096,4864],
       'relative':[1024,1280,1536,1792,2048]}
CURRENT={0:[0],1:[64,96,144],2:[64,96,144],3:[64,96,144]}


def proposed():
    for position,extra in product(ANGLE,CURRENT):
        for limit,difference in product(ANGLE[position],CURRENT[extra]):
            label=f'{position}_{extra}_{limit}_{difference}'
            yield gate.Policy(label,position,limit,extra,difference,48)
    yield gate.Policy('repeat_all','repeat',8,0,0,48,3)


def policy_class(p):
    if p.label=='repeat_all':return p.label
    return p.position+'_'+str(p.currents)


def measure(trial,policies):
    levels=gate.checks(trial.signals)
    # Compute first crossings once for every test and threshold. A direct
    # replay of the chosen rules independently checks the minimum.
    cache={}
    def threshold(key,limit):
        tag=(key,limit)
        if tag not in cache:
            indices=np.flatnonzero(levels[key]>limit)
            cache[tag]=int(indices[0]) if len(indices) else 2**30
        return cache[tag]
    out=[]
    for policy in policies:
        alarm=min(threshold('primary',0),threshold('watch',policy.imbalance))
        if policy.position!='none':
            alarm=min(alarm,threshold(policy.position,policy.limit))
        if policy.currents:
            alarm=min(alarm,threshold('channels'+str(policy.currents),policy.difference))
        if policy.standby:
            alarm=min(alarm,threshold('standby',policy.standby-1))
        stop=d.shadow(trial,alarm if alarm<2**30 else -1)
        out.append(dict(device=trial.log['index'],motor=trial.log['motor'],
                        case=trial.episode,tag=policy.label,
                        hazard=int(trial.event!='-' and trial.log['first_bad']>=0),
                        injected=int(trial.event!='-'),**stop))
    return out


def group(trials):
    policies=list(proposed())
    return [v for tr in trials for v in measure(tr,policies)]


def outcomes(rows):
    lag=sorted(r['lag'] for r in rows if r['seen'])
    return dict(test=len(rows),hazards=sum(r['hazard'] for r in rows),
        faults=sum(r['injected'] for r in rows),false=sum(r['false'] for r in rows),
        unsafe=sum(r['unsafe'] for r in rows),hidden=sum(r['hidden'] for r in rows),
        seen=len(lag),delay95=lag[int(.95*(len(lag)-1))] if lag else -1,
        worst=lag[-1] if lag else -1)


def pick(data):
    choices={p.label:p for p in proposed()}
    ranking=[]
    for tag,items in cc.group(data,['tag']):
        p=choices[tag['tag']]
        ranking.append(dict(kind=policy_class(p),**asdict(p),**outcomes(items)))
    decisions={}
    def score(x):
        return (x['false'],x['unsafe'],x['hidden'],x['delay95'],x['worst'],
                -x['difference'],-x['limit'])
    for k,g in cc.group(ranking,['kind']):
        winner=min(g,key=score)
        decisions[k['kind']]=asdict(choices[winner['label']])
        for line in g:line['selected']=int(line is winner)
    check(len(decisions)==len(ANGLE)*len(CURRENT)+1,'missing option')
    return ranking,decisions


def run(record=False,workers=1):
    rows,info=d.experiments('selection',IDS,group,workers)
    ranking,policies=pick(rows)
    for r in ranking:
        if r['selected'] and r['currents'] in (0,2):
            print(r['label'],r['false'],r['unsafe'],r['hidden'],r['delay95'])
    files=cc.write('alarm_fit',[('cases',rows,True),('ranking',ranking,False)],record)
    receipt('alarm_fit',INPUTS,dict(**info,chosen=policies),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
