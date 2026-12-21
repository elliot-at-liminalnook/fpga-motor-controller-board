"""Fresh confirmation of electrical continuity and two angular horizons."""
from dataclasses import asdict
import argparse
import numpy as np

from ..controller import activity as a
from . import adjacent_grid as grid,held_alarm as h
from .held_alarm import check,cc,d,receipt,EVIDENCE

INPUTS=[*grid.INPUTS,grid.__file__,a.__file__,'docs/rev-e/ADJACENT-TEST.md',
        EVIDENCE/'adjacent.json',__file__]
IDS=range(5100,5108)


def groups(label):
    if label in d.NORMAL:return 'ordinary'
    if label in (k[0] for k in d.RUNS):return 'primary'
    if label.startswith('shared_'):return 'common'
    if label.startswith('lost_'):return 'secondary'
    if label in (k[0] for k in d.EXTRA if k[2]=='-'):return 'changed'
    return 'more'


def evaluate(t,group,profiles=a.PROFILES):
    f=a.features(t.signals,t.row.inputs[:,:,:3])
    cost=h.effort(t)
    for profile in profiles:
        flags=a.flags(f,profile)
        where=d.first(flags!=0)
        stop=d.shadow(t,where)
        one=d.shadow(t,where+1 if where!=-1 else -1)
        if profile.name=='baseline':
            method=d.gate.Policy('relative_2','relative',1280,2,144,48)
            check(np.array_equal(flags!=0,d.gate.trip(f,method)),'previous alarm mismatch')
        yield dict(**t.log,kind=profile.name,group=group,reason=int(flags[where]) if where!=-1 else 0,
             late_plus_one=one['unsafe'],**stop,**cost(stop['cut']))


def cohort(trials):
    return [result for trial in trials for result in evaluate(trial,groups(trial.episode))]


def collect(key,data,info,inputs,record):
    modes=[dict(**tag,**h.group(values)) for tag,values in cc.group(data,['kind','group'])]
    tasks=[dict(**tag,**h.group(values)) for tag,values in cc.group(data,['kind','episode'])]
    for item in modes:
        if item['kind'] in ('count','electrical','cheap','baseline'):
            print(*(item[k] for k in ('kind','group','false','hazards','unsafe','hidden','delivered')))
    files=cc.write(key,[('trials',data,True),('modes',modes,False),('episodes',tasks,False)],record)
    receipt(key,inputs,dict(**info,profiles=list(map(asdict,a.PROFILES)),count=len(data)),record,files)


def run(workers=1,record=False):
    rows,info=d.experiments('confirmation',IDS,cohort,workers,extra=True)
    check(len(rows)==len(a.PROFILES)*len(IDS)*8*43,'confirmation count')
    collect('adjacent_held',rows,info,INPUTS,record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
