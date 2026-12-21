"""Release-aware, single-core slot schedule using captured task maxima."""
import argparse
import csv
import math
from dataclasses import asdict,dataclass
from functools import lru_cache
from itertools import product

from . import short_select as work,coast_compare as cc,gather_cost
from .records import check,EVIDENCE,receipt

FILES=['gather','ahead','high_cpu','short_cpu','pulse_choice']
TABLES=['gather-chunks','ahead-tasks','high_cpu-tasks','short_cpu-tasks',
        'pulse_choice-modes','pulse_choice-steps']
INPUTS=[*work.INPUTS,work.__file__,*gather_cost.INPUTS,gather_cost.__file__,
        *(EVIDENCE/(key+'.json') for key in FILES),
        *(EVIDENCE/(key+'.csv') for key in TABLES),EVIDENCE/'processors-sources.json',
        'reve/lab/clock_manual.py',__file__]


@dataclass(frozen=True)
class Rate:
    MHz:int
    ticks:int
    cadence:int
    remaining:int       # core clocks after aperture midpoint through SAR
    move:int            # assumed final DMA, window latch and coherency
    entry:int           # assumed exception and dispatch cost
    aggregate:int       # assumed update sums and transfer accounting
    commit:int          # assumed six shadow writes and coherent update guard


# ADC CKMODE 11. H7 fADC = 30 MHz, sample 2.5, plus 6.5 clocks @12-bit.
# G4 fADC = 42 MHz, sample 6.5, plus 12.5 clocks @12-bit.
CLOCK={'m4':Rate(168,2800,112,63,28,56,42,84),'m7':Rate(480,8000,320,124,80,160,64,240)}
PATHS=(('m4','direct',False),('m4','integrate',False),('m4','early',False),
       ('m7','prepared',False),('m7','early',False),('m7','integrate',False),
       ('m4','direct',True),('m4','integrate',True))
COSTS=('optimistic','table','busy')


def read(name):
    with (EVIDENCE/(name+'.csv')).open() as f:return list(csv.DictReader(f))


@lru_cache
def jobs(cpu,plan,cost,mapped):
    if plan=='early':
        q={(r['task'],int(r['slot'])):int(r[cost]) for r in read('ahead-tasks') if r['cpu']==cpu}
    else:
        name='high_cpu-tasks' if cpu=='m7' else 'short_cpu-tasks'
        q={(r['task'],k):int(r[cost]) for r in read(name) if r['plan']==plan for k in (-1,0,1,2)}
    chunk={int(r['n']):int(r[cost]) for r in read('gather-chunks') if r['cpu']==cpu and
                 int(r['table_enabled'])==int(mapped)}
    chunk[0]=0
    return q,chunk


def timeline(clock,q,chunk,full,sums,n,k,factor=1.):
    """Time zero is the start of acquisition of the newest (fast) slot.

    Previous pulse already issued. Its retire work can run now. The angle
    window ends now, one carrier before the first actuation boundary.
    For full readout process the previous group's *tail*, followed by the
    new group's prefix and the two pieces of the central window. A ring
    holds both across a DMA wrap. No old contribution is read twice.
    """
    check(0<=k<n and 4<=n<=16,'crop')
    prefix=(26-n)//2
    tail=25-prefix-n
    def ready(count):
        return (count*clock.cadence-clock.cadence//2+clock.remaining+clock.move)
    def charge(value):return math.ceil(value*factor)
    results=[]
    for j in range(3):
        spent=0
        start=0
        def add(ticks,release=0):
            nonlocal start,spent
            spent+=charge(ticks)
            start=max(start,release)+charge(ticks)
        add(clock.entry+q['retire',(j+2)%3])
        if full:
            add(chunk[tail]+clock.aggregate,ready(0))
        if j==0:add(q['angle',-1])
        add(q['prepare',j])
        if full:add(chunk[prefix],ready(prefix))
        if k:add(chunk[k]+clock.aggregate,ready(prefix+k))
        lead=start
        available=ready(prefix+n)
        add(14 if sums else chunk[n-k],available)
        add(q['issue',j]+clock.commit)
        results.append(dict(slot=j,cost=spent,prepared=lead,available=available,
                         finish=start,slack=clock.ticks-start,idle=start-spent))
    return results


def budget(cpu,plan,sums,mapped,n,kind):
    check(not (sums and (mapped or plan not in ('direct','integrate') or n not in (8,16))),
          'unsupported accumulation')
    q,chunk=jobs(cpu,plan,kind,mapped)
    clk=CLOCK[cpu]
    choice=None
    for k in range(1 if sums else n):
        def at(scale):return timeline(clk,q,chunk,plan in ('early','prepared'),sums,n,k,scale)
        nominal=at(1.)
        slower=at(1.2)
        get=lambda key:min(r['slack'] for r in key)
        spent=sum(t['cost'] for t in nominal)
        frame=3*clk.ticks
        reserve=int(frame*.8)-spent
        balance=get(slower)
        ok=reserve>=0 and balance>=0
        policy=(ok,min(reserve,balance),get(nominal),reserve)
        if choice is None or policy>choice[0]:
            result=dict(cpu=cpu,path=plan,reading='sum' if sums else 'map' if mapped else 'raw',
                  n=n,cost=kind,early=k,total=spent,available=frame,free_20=reserve,
                  duty=spent/frame,worst=get(nominal),slowest=balance,screen=int(ok))
            outputs=[dict(cpu=cpu,path=plan,reading=result['reading'],n=n,early=k,case=kind,
                     **a,stretched=b['slack']) for a,b in zip(nominal,slower,strict=True)]
            choice=policy,result,outputs
    return choice[1:]


def pick(data):
    modes={r['mode']:r for r in read('pulse_choice-modes')}
    steps={r['mode']:r for r in read('pulse_choice-steps') if float(r['fraction'])==1.}
    profiles=work.keys(work.PLANS)
    decisions=[]
    selected={}
    for route,keys in work.CLASSES.items():
        for name in keys:
            p=profiles[name]
            cpu,path,mode=(('m4','direct' if p.kind==1 else 'integrate','raw') if route=='g4'
                 else ('m7','early','map' if route=='h7_mapped' else 'raw'))
            a=next(r for r in data if (r['cpu'],r['path'],r['reading'],r['n'],r['cost'])==
                           (cpu,path,mode,p.n,'table'))
            z=modes[name]
            good=int(z['attempts'])==int(z['eligible']) and not int(z['wrong_any'])
            decisions.append(dict(route=route,name=name,clean=int(good),
                 passed=int(z['meets']),n=int(z['attempts']),raw=int(steps[name]['per_tick']),
                 each=int(steps[name]['per_carrier']),time=a['screen'],clocks=a['total'],
                 slack=a['worst'],busy_allowance=a['slowest']))
        group=[x for x in decisions if x['route']==route]
        sort=lambda x:(x['clean'],x['time'],x['passed'],x['raw'],x['each'],-x['clocks'])
        top=max(group,key=sort)
        selected[route]=dict(name=top['name'],conditional=bool(top['time'] and top['clean']))
    return decisions,selected


def run(record=False):
    data=[];slots=[]
    for (cpu,plan,sums),n,kind,mapped in product(PATHS,(6,8,10,12,16),COSTS,(False,True)):
        if sums and (mapped or n not in (8,16)):continue
        a,b=budget(cpu,plan,sums,mapped,n,kind)
        data.append(a)
        slots+=b
    decisions,selected=pick(data)
    print(selected)
    files=cc.write('allocation',[('timing',data,False),('slots',slots,False),
                     ('comparison',decisions,False)],record)
    receipt('allocation',INPUTS,dict(clocks={k:asdict(c) for k,c in CLOCK.items()},
             finish=selected,coverage='inner arithmetic plus estimated release overheads only'),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
