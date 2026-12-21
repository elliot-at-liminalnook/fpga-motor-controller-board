"""Challenge every chosen protection strategy over the common physical trajectories."""
import argparse
import json
import numpy as np
from . import choose_alarm as sel
from .choose_alarm import EVIDENCE,cc,d,gate,check,receipt

INPUTS=[*sel.INPUTS,sel.__file__,EVIDENCE/'alarm_fit.json',__file__]
IDS=range(4800,4806)


def policies():
    plans=json.loads((EVIDENCE/'alarm_fit.json').read_text())['results']['chosen']
    return {k:gate.Policy(**v) for k,v in sorted(plans.items())}


def effort(t):
    n=t.row.length()
    torque=t.row.pulses['torque'].ravel()[:n]
    b=t.row.nominal.b
    goal=b.amp*t.row.nominal.d.plant.machine.K
    pulse=d.sc.SLOT
    impulse=pulse*np.cumsum(np.abs(torque-goal))
    severe=np.abs(torque-goal)>.25*abs(goal)
    severe[:t.at]=False
    where=d.first(np.convolve(severe.astype(int),[1,1,1],mode='full')[:n]>=3)
    # Score only injected trials at unchanged commands. This is a demand
    # comparison. A case can avoid reversing torque and still fail here.
    def missed(cut):
        if t.event=='-':return dict(large=-1,delivered=-1,error_mNms='')
        def at(k):return 0. if k<1 else impulse[k-1]
        total=at(min(cut,n) if cut>=0 else n)-at(min(t.at,n))
        return dict(large=where,delivered=int(where>=0 and (cut<0 or cut>where)),
                    error_mNms=1000*max(0.,total))
    return missed


def challenge(trials):
    chosen=policies()
    data=[]
    for t in trials:
        a=gate.checks(t.signals)
        check(t.log['calibration']==1,'failed commissioning needs explicit handling')
        proxy=sel.measure(t,chosen.values())
        other=effort(t)
        for estimate,(name,r) in zip(proxy,chosen.items(),strict=True):
            index=d.first(gate.trip(a,r))
            check(index==estimate['watch'],'mismatched monitor')
            values=d.shadow(t,index)
            # Also charge one entire extra period to the monitoring path.
            delayed=d.shadow(t,index+1 if index!=-1 else -1)
            data.append(dict(**t.log,kind=name,**values,late_plus_one=delayed['unsafe'],
               **other(values['cut'])))
    return data


def group(x):
    f=[r for r in x if r['event']!='-']
    gates=sel.outcomes([dict(r,hazard=int(r['first_bad']>=0 and r['event']!='-'),
                           injected=int(r['event']!='-')) for r in x])
    return dict(**gates,plus=sum(r['late_plus_one'] for r in f),
                large=sum(r['large']!=-1 for r in f),
                delivered=sum(r['delivered'] for r in f),
                impulse95=cc.quantile(f,'error_mNms'),
                disk=sum(r['exceeds_disk'] for r in x))


def run(record=False,workers=1):
    rows,info=d.experiments('challenge',IDS,challenge,workers,extra=True)
    def subset(case):
        if case in d.NORMAL:return 'ordinary'
        if case in (k[0] for k in d.RUNS):return 'primary'
        if case.startswith('shared_'):return 'common'
        if case.startswith('lost_'):return 'secondary'
        if case in (k[0] for k in d.EXTRA if k[2]=='-'):return 'changed'
        return 'more'
    for r in rows:r['group']=subset(r['episode'])
    def coverage(fields):return [dict(**k,**group(v)) for k,v in cc.group(rows,fields)]
    overall=coverage(['kind','group'])
    tasks=coverage(['kind','episode'])
    for z in overall:
        if z['group']=='primary' and z['kind'].endswith(('_0','_2')):
            print(z['kind'],z['false'],z['hazards'],z['unsafe'],z['hidden'],z['delivered'])
    paths=cc.write('alarm_held',[('trials',rows,True),('modes',overall,False),
                   ('events',tasks,False)],record)
    receipt('alarm_held',INPUTS,dict(**info,profiles=len(policies()),rows=len(rows)),record,paths)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
