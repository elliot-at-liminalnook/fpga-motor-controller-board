"""Time partition a drive using only unused periods between completed samples."""
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from math import ceil
import argparse
from . import combined as c,patterns as p,bank as bankstudy,endpoint_budget as eb
from .combined import check,receipt,cc,EVIDENCE

INPUTS=[*p.INPUTS,p.__file__,*bankstudy.INPUTS,bankstudy.__file__,*c.INPUTS,c.__file__,
        eb.__file__,__file__,EVIDENCE/'slip_clock.json',*(EVIDENCE/v for v in ('bank.json','patterns.json','bank-groups.csv',
            'patterns-calls.csv','endpoint-work.csv','endpoint_budget.json','timer_table-bits.csv'))]
PULSE=c.CORE
OLD=c.PATHS[1]
MODES=('plain','early','hardware','prior','mirror','delayed')
# plain = old timer, edge goal; early = template, edge goal
# hardware = FPGA publication with mirrored checks later
# prior = prepare actual state earlier as well
# mirror = prior plus a separate software precheck
# delayed = as prior, but still build each timing page at the last marker


@lru_cache
def patterns(n):
    data=c.b.read('timer_table-bits')
    periods=tuple(int(r['value']) for r in data if int(r['plan'])==n)
    check(len(periods)==60 and sum(periods)==480000+16*n,'wrong timing table')
    return periods


@lru_cache
def costs(level):
    jobs,_,pair=c.settings(level,'report_clock')
    groups={int(r['n']):int(r[level]) for r in c.b.read('bank-groups')}
    mirror=next(row for row in eb.estimates()if row['level']==level and row['cpu']=='m7'
               and row['stretch']==1 and row['motors']==1)
    tests=c.b.read('patterns-calls')
    addition={task:max(int(r[level])for r in tests if r['task']==task)
             for task in ('balance','page','corrupt')}
    check(addition['page']>=addition['corrupt'],'missed failure path')
    return jobs,pair,groups,mirror,addition


def pipeline(level,periods,factor,transfer,guard):
    # Replay an absolute timeline. Keep one order across all studies.
    jobs,pair,groups,_,_=costs(level)
    def charge(n):return ceil(n*factor)
    plans=[];ready=[];slices=[]
    t=0;end=0
    for j,ticks in enumerate(periods*3):
        part=j%3
        arrival=end
        nominal=0
        def use(cost):
            nonlocal end,nominal
            end+=charge(cost)
            nominal+=cost
        def convert(n,delay):
            nonlocal end
            # Only the first reading is the tail from the preceding
            # period. That period can be 16 clocks shorter or longer.
            due=t+320*delay+44+(8000-periods[(j-1)%60]if not delay else 0)
            if end<due:
                if 60<=j<120:slices.append((j%60,end-sum(periods),due-sum(periods)))
                end=due
            # Phase position snapshots and ordering cost are *additional*
            # to the transfer and prior dispatch estimates.
            use(guard)
            if 60<=j<120:
                # Assume first compare at 110 core clocks and commitment
                # exactly 44 clocks after the end of a sample spacing.
                done=6+(end-t-44)//320
                _,_,lo,hi=next(u for u in bankstudy.BANDS if u[0]==n)
                ready.append(dict(slot=j%60,n=n,at=end-t,completed=done,low=lo,
                                  high=hi,consistent=int(lo<=done<=hi)))
            use(groups[n]+(PULSE.aggregate if n==6 else 0))
        use(PULSE.entry+jobs['retire',(part+2)%3])
        convert(6,0)
        if part==0:use(jobs['angle',-1])
        use(jobs['prepare',part])
        convert(7,7)
        if part:use(pair[0]+OLD.misalignment)
        convert(12,19)
        use(jobs['issue',part]+PULSE.commit+transfer)
        margin=t+ticks-end
        if not part:use(pair[0]+OLD.misalignment)
        use(pair[1]+OLD.setup)
        t+=ticks
        # With paced acquisition the first select moved from 2380 to as
        # little as 2272 drive clocks. Retain the earlier 72-clock reserve.
        plans.append(dict(slot=j%60,length=ticks,work=nominal,
             control=margin,post=t+2200-end,carry=end-t,before=arrival-t+ticks))
    same=plans[60:120]==plans[120:]
    return plans[60:120],slices,ready,same


@dataclass
class Job:
    name:str
    start:int
    by:int
    work:int
    spent:int=0
    closed:int=-1


def background(mode,level,periods):
    _,_,_,mirror,extra=costs(level)
    half=sum(periods[:30])
    last=sum(periods)
    # The reference time is an actual hardware capture at a named edge.
    # A foreground FPGA remains the independent, real-time veto.
    edge=mode in ('plain','early')
    preview=mode in ('prior','mirror','delayed')
    budget=5 if edge else 250
    work=[Job('epoch',0,480*budget,mirror['boundary']),
          Job('middle',half,half+480*budget,mirror['half']),
          Job('second law',half-480*50,half-480*8,extra['balance']),
          Job('first law',last-480*50,last-480*8,extra['balance']),
          Job('timer',last-480*97,last-480*25,
              mirror['page']if mode in ('plain','delayed')else extra['page'])]
    if preview:work.append(Job('reply',last-480*250,last-480*20,mirror['state']))
    else:work.append(Job('reply',0,480*20,mirror['state']))
    if mode=='mirror':
        work.append(Job('inspect',480*400,480*740,mirror['check']))
    return sorted(work,key=lambda j:j.by)


def fill(jobs,slices,factor,switch):
    # Earliest deadline first. Never borrow past the next converter
    # release. Preempt only at slice ends. Charge entry and return per
    # used slice and job transition. Discard space shorter than the toll.
    lines=[]
    overhead=ceil(switch*factor)
    for i,a,b in slices:
        if b<=a+overhead:continue
        for j in jobs:
            start=max(a,j.start)
            end=min(b,j.by)
            if j.closed>=0 or end<=start+overhead:continue
            cost=ceil(j.work*factor)
            first=start+overhead
            finish=min(end,first+cost-j.spent)
            j.spent+=finish-first
            if j.spent==cost:j.closed=finish
            lines.append(dict(slot=i,job=j.name,begin=start,overhead=overhead,
                    end=finish,first=j.start,deadline=j.by,residual=cost-j.spent))
            a=finish
    return lines


def check_one(level,n,factor,transfer,guard,mode,switch,track,save=False):
    pulses=patterns(n)
    plans,slices,ready,same=track
    jobs=background(mode,level,pulses)
    lines=fill(jobs,slices,factor,switch)
    control=min(r['control'] for r in plans)
    packet=min(r['post'] for r in plans)
    nominal=sum(r['work']for r in plans)+sum(j.work for j in jobs)+len(lines)*switch
    capacity=sum(pulses)*4//5-nominal
    wrong=sum(1-r['consistent']for r in ready)
    missed=[j.name for j in jobs if j.closed<0]
    row=dict(level=level,plan=n,factor=factor,transfer=transfer,guard=guard,
          switch=switch,mode=mode,settled=int(same),availability=sum(b-a for _,a,b in slices),
          chunks=len(lines),control=control,packet=packet,bad_position=wrong,usage=nominal,
          capacity=capacity,miss=' '.join(missed)or '-',missed=len(missed),
          success=int(same and min(control,packet,capacity)>=0 and not wrong and not missed))
    detail=[]
    if save:
        for j in jobs:
            detail.append(dict(mode=mode,plan=n,factor=factor,job=j.name,work=ceil(j.work*factor),
                  released=j.start,by=j.by,closed=j.closed,ran=j.spent))
    return row,detail,lines


def run(record=False):
    outcomes=[];data=[];events=[];measures=[];tasks=[]
    for level,n,factor,transfer,guard in product(c.b.COSTS,range(-8,9),(1.,1.2),(0,16),(0,24,48,80)):
        track=pipeline(level,patterns(n),factor,transfer,guard)
        collect=level=='table' and guard==24 and transfer==16
        if collect:
            for store,rows in [(measures,track[2]),(events,track[0])]:
                store.extend(dict(plan=n,factor=factor,**q)for q in rows)
        for mode,switch in product(MODES,(80,160,320)):
            save=collect and switch==160
            row,jobs,lines=check_one(level,n,factor,transfer,guard,mode,switch,track,save)
            outcomes.append(row)
            data.extend(jobs)
            if save:
                tasks.extend(dict(plan=n,factor=factor,mode=mode,**r)for r in lines)
            if save and n==-8 and factor==1.2:print(row)
    files=cc.write('free_slots',[('timing',outcomes,True),('edge',events,True),
        ('read',measures,True),('jobs',data,True),('windows',tasks,True)],record)
    receipt('free_slots',INPUTS,dict(tests=len(outcomes),plans=len(events)//60),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
