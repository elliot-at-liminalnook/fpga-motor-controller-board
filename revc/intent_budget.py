"""Static timing of the protection scan and a preemptible 1 kHz intent job."""
import argparse
from dataclasses import dataclass
from itertools import product
import csv
import json
import math
from . import transport as t,alignment as al,capture_budget as cb
from .held import HERE,EVIDENCE,WORK,need,digest,canonical,data_hash
from .baseline import tab,save

# Start every fixed slot from the local timestamp of a motor frame marker.
INITIAL=(960,1620)
SELECTED=(1041,1760)
COPY=64
PULSE_OUTPUT=128
# Separate unmeasured costs for CAN readout and final verified handoff.
INPUT,COMMIT=128,96
MAX_CLOCK_ERROR=100
RANGE=(77.5*(1.-1.e-4)/(1.+1.e-4),77.5*(1.+1.e-4)/(1.-1.e-4))


def evidence(name):
    return json.loads((EVIDENCE/(name+'.json')).read_text())


@dataclass(frozen=True)
class Work:
    reduction:int
    report:int
    edge:int
    decision:int
    reserve:int
    processing:int
    transfer:int


def costs():
    data=evidence('batches')
    base=evidence('alignment')
    intent=evidence('intent')
    need(data['alignment']==digest(EVIDENCE/'alignment.json') and
         intent['checks']==digest(EVIDENCE/'intent.csv'),'Trace identity')
    fields=base['columns']
    f=[fields.index(name) for name in ('busy','words')]
    peak=0
    access=0
    for group in data['replay']:
        log=WORK/(group['group']+'.log')
        need(digest(log)==group['baseline'],'Changed workload')
        with log.open() as stream:
            for row in stream:
                cols=row.split()
                peak=max(peak,int(cols[f[0]]))
                access=max(access,int(cols[f[1]]))
    with (EVIDENCE/'intent.csv').open() as stream:
        proc=max(int(r['busy'])+int(r['words']) for r in csv.DictReader(stream))
    decoder,capture=cb.measured('quick')
    # Retain even the old receiver's memory charge after replacing it.
    reserve=max(r['new_max'][2] for r in data['replay'])-access-data['variant']['words']
    need(reserve>=0,'Unexplained baseline')
    return Work(data['variant']['plus_wait'],decoder,capture,peak+access,reserve,
                proc,INPUT+COMMIT)


def layout(w,delay,overhead,offsets=SELECTED):
    FIRST,SECOND=offsets
    ppm=MAX_CLOCK_ERROR
    need(overhead>=0 and delay>=0 and 0<=ppm<=MAX_CLOCK_ERROR,'Fixture bounds')
    fmin,fmax=RANGE
    # +/- 0.1 us mark position plus two clocks to read asynchronous counters.
    low=math.floor(fmin*(50.-2*al.JITTER)-2)
    high=math.ceil(fmax*(50.+2*al.JITTER)+2)
    begin=cb.w.ex.OVERHEAD+w.reduction+w.reserve
    second_ready=FIRST+COPY+w.report
    last=SECOND+COPY+w.edge
    stop=last+w.decision+cb.w.ex.RESERVE
    def cost(mark):
        return math.ceil(fmax*(mark+al.JITTER+delay)+2)
    def before(mark):
        return math.floor(fmin*(mark-al.JITTER)-2)
    early=late=10**6
    for off,marker,shift in product((-ppm,0,ppm),('wire','select'),(2068,1680)):
        s=al.Sync(77.5*(1+off/1e6)/al.NOMINAL-1,-off/1e6,74,marker)
        # Previous ADC bank must be complete before the next marker.
        early=min(early,math.floor((50.-s.end(shift)-delay-2*al.JITTER)*s.f)-2)
        overwrite=50.-shift/168.+s.skew(shift)-2*al.JITTER
        late=min(late,math.floor(overwrite*s.f)-begin-2)
    margins=dict(bank_ready=early,bank_reuse=late,reduce=FIRST-begin,arrival=FIRST-cb.w.LAST,
         rise_ready=FIRST-cost(8.),rise_hold=before(50./3.)-FIRST-COPY,
         decoder=SECOND-second_ready,fall_ready=SECOND-cost(50./3.),
         fall_hold=before(25.)-SECOND-COPY,
         pulse=before((8400-4200//6-2068)/168.)-last-PULSE_OUTPUT,
         current=low-stop)
    # Require available time for two separate stop/resume operations.
    slots=[(begin,FIRST),(stop,low)]
    free=[max(0,b-a-overhead) for a,b in slots]
    return dict(min_interval=low,max_interval=high,slot1=free[0],slot2=free[1],
                slot1_begin=begin,slot2_begin=stop,usable=sum(free),
                valid=int(min(margins.values())>=0),**margins)


def finish(arrival,cycles,available):
    """Skip the partial frame, then charge whole periods at the slowest tested rate."""
    if available<=0:return t.MS*10
    # Consecutive markers differ by at most 50.21 us. Allow 51 us for
    # service boundaries even with rounding, jitter and relative drift.
    return arrival+51_000*(1+t.up(cycles,available))


def choose(w):
    # Maximize the smallest timing reserve while still admitting an
    # independent intent message at high preemption cost with a retry.
    # later use the full schedule again to verify the selected offsets.
    a,b=INITIAL
    base=layout(w,4.,128,INITIAL)
    arrival=t.power(48,4,2,5,t.STRESS[2],'combined')['signed_ready_ns']-t.STRESS[2].check
    choices=fit=0
    best=None
    for i in range(-base['rise_ready'],base['rise_hold']+1):
        for j in range(-base['fall_ready'],base['fall_hold']+1):
            choices+=1
            left,right=base['slot1']+i,base['slot2']-j
            if min(left,right)<=0 or finish(arrival,w.processing+w.transfer,left+right)>t.READY:continue
            margin=min(base['bank_ready'],base['bank_reuse'],base['reduce']+i,
                       base['rise_ready']+i,base['rise_hold']-i,base['decoder']+j-i,
                       base['fall_ready']+j,base['fall_hold']-j,base['arrival']+i,
                       base['pulse']-j,base['current']-j)
            if margin<0:continue
            fit+=1
            score=(margin,left+right,-abs(left-right),a+i,b+j)
            if best is None or score>best:best=score
    need(best is not None and tuple(best[-2:])==SELECTED,'Protection slot choice')
    return dict(combinations=choices,fitted=fit,min_margin=best[0],offsets=best[-2:])


def exercise(w,s,overhead,only_last,delay=4.,group=4,rate=5):
    row=layout(w,delay,overhead)
    wire=t.power(48,group,2,rate,s,'combined')
    arrival=wire['signed_ready_ns']-s.check
    cycles=w.processing+w.transfer
    available=row['slot2'] if only_last else row['usable']
    end=finish(arrival,cycles,available)
    # In an arbitrary interval take only complete protection periods.
    # Charge a full missed window on either side of a 1 ms interval.
    spare=18*available-cycles
    return dict(stress=s.name,group=group,rate=rate,preempt_cost=overhead,
                slots=int(not only_last)+1,delay_us=delay,arrival_ns=arrival,
                processing=cycles,finish_bound_ns=end,service_margin_ns=t.READY-end,
                extra_per_ms=spare,wire_left_ns=wire['slack_ns'],
                fits=int(row['valid'] and wire['slack_ns']>=0 and end<=t.READY and spare>=0),**row)


def verify(record=False):
    w=costs()
    grid=[exercise(w,s,h,q,d,g,r) for s,h,q,d,g,r in
          product(t.STRESS[:3:2],(32,64,96,128,192,256,384),(False,True),
                  (0.,4.,4.25,5.,5.25,6.),(4,),(4,5))]
    typical=exercise(w,t.STRESS[2],96,False)
    old=layout(Work(1055,w.report,w.edge,w.decision,w.reserve,w.processing,w.transfer),4,96)
    need(not old['valid'] and typical['fits'] and not exercise(w,t.STRESS[2],96,True)['fits'],
         'Timing experiment')
    need(not any(x['valid'] for x in grid if x['delay_us']==6.),'Stale snapshots')
    info=dict(inputs={k:digest(HERE/k) for k in ('intent_budget.py','transport.py','alignment.py',
               'capture_budget.py','evidence/batches.json','evidence/intent.json','evidence/quick.json',
               'evidence/fleet.json')},costs=vars(w),original=old,first_attempt=layout(w,4.,96,INITIAL),search=choose(w),
               overheads=dict(read=INPUT,publish=COMMIT,first=SELECTED[0],second=SELECTED[1],copy=COPY),
               chosen_stress=typical,cases=len(grid),table=data_hash(tab(grid).encode()))
    save(EVIDENCE/'intent-budget.csv',tab(grid),record)
    save(EVIDENCE/'intent-budget.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
