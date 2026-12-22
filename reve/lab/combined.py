"""Schedule physical sampling, control and packet creation on a single axis."""
from dataclasses import dataclass,asdict
import argparse
import itertools
from math import ceil
from . import pulse_budget as b,coast_compare as cc,report_budget as rb
from .records import EVIDENCE,check,receipt

SOURCES=['expanded-loads','ahead-tasks','send-load','report_clock-load','inspect-timing']
INPUTS=[*rb.INPUTS,rb.__file__,b.__file__,*b.INPUTS,*[EVIDENCE/(key+'.csv') for key in SOURCES],
        EVIDENCE/'report_clock.json',EVIDENCE/'wiretime.json',__file__]
CORE=b.CLOCK['m7']


@dataclass(frozen=True)
class Link:
    key:str
    clocks:int       # 480 MHz cycles past reload, before the next select
    setup:int        # sender allowance, including readiness check and transfer setup
    misalignment:int # allowance for 18 unaligned word loads on alternate buffers


PATHS=(Link('wire',2380,120,0),Link('extra',2380,240,36),
       Link('early',960,120,0),Link('barrier',960,240,36))


def step(core,tasks,loads,evidence,k,order,link:Link,factor,*,vary=None,floor=False):
    """Release model for the 12-sample pulse. Finish the sender before
    scheduling work in the next slot. Its payload needs the issued voltage
    and cannot be manufactured solely from an earlier measurement."""
    check(core.ticks==8000 and 0<=k<12 and order in (0,1,2),'unsupported phase')
    def ready(samples):
        return samples*core.cadence-core.cadence//2+core.remaining+core.move
    def charge(duration):return ceil(duration*factor)
    def loop(phase,carry):
        j=phase%3
        when=carry
        work=0
        def add(duration,after=0):
            nonlocal when,work
            v=charge(duration)
            work+=v
            when=max(when,after)+v
        add(core.entry+tasks['retire',(j+2)%3])
        add(loads[6]+core.aggregate,ready(0))
        if j==0:add(tasks['angle',-1])
        add(tasks['prepare',j])
        add(loads[7],ready(7))
        def prefix():add(evidence[0]+link.misalignment)
        lead,when_prefix=vary[j] if vary else (k,order)
        check(0<=lead<12 and 0<=when_prefix<3,'partial window')
        if when_prefix==0:prefix()
        if lead:add(loads[lead]+core.aggregate,ready(7+lead))
        if when_prefix==1:prefix()
        add(loads[12-lead],ready(19))
        add(tasks['issue',j]+core.commit)
        boundary=core.ticks-when
        if when_prefix==2:prefix()
        add(evidence[1]+link.setup)
        return dict(slot=j,work=work,control=boundary,publish=core.ticks+link.clocks-when,
                    carry_in=carry,carry_out=max(0,when-core.ticks))
    if floor:return [loop(j,0) for j in range(3)],None
    pending=0
    for epoch in range(6):
        start=pending
        points=[]
        for i in range(3):
            slot=loop(i,pending)
            points.append(slot)
            pending=slot['carry_out']
        if pending==start:break
    else:
        # Drift over successive periods is a miss. Preserve the failed schedule.
        return points,False
    return points,True


def settings(kind,sender):
    jobs,_=b.jobs('m7','early',kind,True)
    chunks={int(r['n']):int(r[kind]) for r in b.read('expanded-loads')}
    table={r['part']:int(r[kind]) for r in b.read(sender+'-load')}
    return jobs,chunks,(table['prefix'],table['packet'])


def select(kind,sender,link):
    jobs,chunks,charges=settings(kind,sender)
    candidates=[]
    for k,order in itertools.product(range(12),range(3)):
        def check_work(factor):return step(CORE,jobs,chunks,charges,k,order,link,factor)
        normal,locked=check_work(1.)
        stretched,sl=check_work(1.2)
        cost=sum(r['work'] for r in normal)
        room=int(3*CORE.ticks*.8)-cost
        def minimum(steps,key):return min(z[key] for z in steps)
        steady=minimum(normal,'control')
        posted=minimum(normal,'publish')
        slow=minimum(stretched,'control')
        packet=minimum(stretched,'publish')
        stress=min(room,slow,packet)
        profile=dict(kind=kind,sender=sender,link=link.key,k=k,order=order,cycles=cost,free=room,
                     stable=int(locked and sl),control=steady,post=posted,slow=slow,
                     slow_post=packet,screen=int(stress>=0 and locked and sl))
        candidates.append((profile,normal,stretched))
    def score(row):
        return (row['screen'],row['stable'],min(row['slow'],row['slow_post'],row['free']),
                min(row['control'],row['post']),row['free'])
    winner=max(candidates,key=lambda item:score(item[0]))
    plan,normal,stretched=winner
    events=[dict(kind=kind,sender=sender,link=link.key,k=plan['k'],order=plan['order'],factor=label,**e)
            for label,cluster in ((1.,normal),(1.2,stretched)) for e in cluster]
    return plan,events,[s[0] for s in candidates]


def run(record=False):
    outcomes=[];schedule=[];trials=[]
    for kind,driver,link in itertools.product(b.COSTS,['send','report_clock'],PATHS):
        result,tasks,scores=select(kind,driver,link)
        if kind=='table':print(result)
        outcomes.append(result);schedule+=tasks;trials+=scores
    files=cc.write('delivery',[('summary',outcomes,False),('costs',schedule,False),
                        ('all',trials,False)],record)
    receipt('delivery',INPUTS,dict(links=list(map(asdict,PATHS)),plans=len(trials)),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
