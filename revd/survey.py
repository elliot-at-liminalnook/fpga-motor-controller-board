"""Matched physical alternatives with the C dispersion assumptions. Development only."""
from __future__ import annotations
import argparse
from dataclasses import replace
from revc.force.affordable import pairs as P
from .profile import inherited,Design,I,J,S
from .study import collect,evidence,data,pack

SEED=230428931
STAGED=Design(spring=1250.,extra=6500.,knee=.00075,estimate=3.e6)
STIFF=Design(spring=3800.)
CURVED=Design(spring=850.,curve=3.e6)
ARMS={'frozen':Design(), 'fresh':Design(), 'stage':STAGED,
      'stiff':STIFF,'curve':CURVED, 'both':replace(STIFF,backing=3.)}
for key in ('compound','compact','drum50','drum75','drum100','drum100s','rack',
            'remote','long','directAC','budget'):
    d=STAGED
    if key=='directAC': d=replace(d,hold=.52,speed=95.,gentle=74.)
    if key=='budget': d=replace(d,hold=.11)
    ARMS[key]=replace(d,path=key)


def paired(ps,i,seed,rate=240.,refine=1):
    def trial(drop=1.,delay=-1.):
        return P.grip(ps,i,seed,delay,drop,refine,rate)
    z=trial()
    y=trial(.55)
    a,b=P.place(trial(delay=0.)),P.place(trial(delay=.16))
    t=P.traction(y,z)
    return dict(carry=P.carry(z),traction=t,rescue=int(t['success'] and t['detected']),
                place=int(a['success'] and b['success']),early=int(a['early'] or b['early']),
                placement_trip=int(a['trip'] or b['trip']))


def score(inputs,i,name,seed,**options):
    result=dict(pair=i,arm=name)
    ps=[e[0] for e in inputs]
    result['station']=[e[1] for e in inputs]
    # Track commissioning issues separately. These exploratory tasks are
    # simulated even for a bad unit, never a proposal to enable the joint.
    jobs=[]
    for p in ps:
        jobs.append({str(k):I.one(p,k) for k in J.PRESS})
    return result|dict(jobs=jobs)|paired(ps,i,seed,**options)


def run(item):
    i,key=item
    design=ARMS[key]
    units=[]
    try:
        for j in [2*i,2*i+1]:
            a=J.sample(SEED,j)
            q,r=inherited(a,design if key!='frozen' else replace(design,delay=.20))
            if key=='frozen': q=q.modify(law=dict(hold_delay=.80))
            units.append((q,r._asdict()))
        return [score(units,i,key,SEED)]
    except (ValueError,RuntimeError,FloatingPointError) as e:
        return [dict(pair=i,arm=key,exception=str(e))]


def summary(rows,arms):
    print("arm | errors | touch delicate step hold squeeze track | lift moved rescue place | stop trips | station trips and long travel")
    for name in arms:
        block=[x for x in rows if x['arm']==name]
        q=[x for x in block if 'exception' not in x]
        jobs=[j for x in q for j in x['jobs']]
        station=[s for x in q for s in x['station']]
        print(name,len(block)-len(q),*(sum(j[str(k)]['success'] for j in jobs) for k in J.PRESS),
            sum(x['carry']['success'] for x in q),sum(x['traction']['moved'] for x in q),
            sum(x['rescue'] for x in q),sum(x['place'] for x in q),
            sum(x['traction']['trip'] or x['placement_trip'] for x in q),
            sum(s['trip'] for s in station),sum(s['travel_mm']>8 for s in station))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--summary',action='store_true')
    opt=cli.parse_args()
    if opt.summary:
        rows=data('survey')
    else:
        I.build()
        rows=collect(run,[(i,k) for i in range(64) for k in ARMS],every=34)
        evidence('survey',rows,opt.record)
    summary(rows,ARMS)
