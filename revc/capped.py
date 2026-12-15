"""Trade allowable network clock corrections against local pulse discrimination."""
from fractions import Fraction as F
from itertools import product
import argparse
import math
import subprocess as sp
from . import synchrony as s,native,intent_budget as b,request_budget as rb
from .baseline import save,rounded,tab
from .held import HERE,EVIDENCE,need,digest,data_hash,canonical


def maximum(cap):
    # Any 32 periods intersect two or three ms. For each of 20 starting
    # residues, maximize the sum for each affected millisecond independently.
    # Changing the sign of any adjustment cannot enlarge that maximum.
    need(0<=cap<=16,'Claimed correction range')
    def upto(z,i):
        return (max(0,min(16,i-2))*z+8)//16
    def segment(i):
        return max(upto(z,i+32)-upto(z,i) for z in range(cap+1))
    return max(sum(segment(i-20*j) for j in range(3)) for i in range(20))


def estimate(cap,fine=True,rate=100,edge=6,mark=100):
    """Worst-case in independent monitor ticks. rate is a change over 32
    samples, separate from each oscillator's absolute frequency error."""
    need(min(rate,edge,mark)>=0,'Uncertainty must be nonnegative')
    count=maximum(cap)
    monitor=F(775,10)*F(10001,10000)
    ratio=monitor/(168*F(9999,10000))
    reference=1+2*mark*monitor/1000
    relative=ratio*F(rate,1_000_000)
    moved=ratio*4*count
    # Endpoints each contribute timing uncertainty. Their common capture
    # clock cancels in the width. Allow ±2 counter offsets for the sum.
    skew=2*edge*monitor/1000
    conversion=F(1,2)*ratio if fine else 0
    scale=(reference+moved)/(8400*32)+relative
    width=1+conversion+skew+2566*scale
    center=2+4+2*mark*monitor/1000+skew+2810*scale
    remaining=F(11,4)-width
    max_drift=rate+1_000_000*remaining/(2566*ratio)
    authority=4*cap*s.NS*F(9999,10000)
    return rounded(dict(cap=cap,division=16 if fine else 1,changed=count,
        correction_ns=float(authority),edge_ns=edge,marker_ns=mark,rate_ppm=rate,
        relative_ppm_limit=float(max_drift),width_ticks=float(width),sum_ticks=float(center),
        width_reserve=float(remaining),sum_reserve=float(32-center),
        fits=int(authority>100 and width<=F(11,4) and center<=32)))


def monitor(delay=4.,stall=96):
    work=b.Work(**b.evidence('request-budget')['costs'])
    row=rb.calculate(work,b.t.STRESS[2],stall,True,delay,0)
    # Charge the maximal four-clock interval reduction to BOTH buffers
    # and to the next update. Allow the full correction even when some
    # boundaries move together. First carrier has no period modulation.
    cost=math.ceil(4*b.RANGE[1]/168)
    for name in ('bank_ready','bank_reuse','current','min_interval','slot2'):
        row[name]-=cost
    row['max_interval']+=cost
    row['slot2']=max(0,row['slot2'])
    n=row['slot1']+row['slot2']
    row['usable']=n
    row['tightest']=min(row[k] for k in rb.MARGINS)
    row['finish_bound_ns']=b.finish(row['arrival_ns'],row['processing'],n)
    row['service_margin_ns']=b.t.READY-row['finish_bound_ns']
    row['extra_per_ms']=18*n-row['processing']
    row['valid']=int(row['tightest']>=0)
    row['fits']=int(row['valid'] and min(row[k] for k in ('extra_per_ms','service_margin_ns','wire_left_ns'))>=0)
    row['shortest_gap_us']=(8400-4)/168-49*74/b.RANGE[0]-.2
    return rounded(row)


def replay():
    files=['network/limited.hpp',*s.SRCS]
    program=(HERE/'network/epochs.cpp').read_text()
    need(program.count('Discipline')==1 and 'Discipline servo;' in program,'Unexpected binder')
    binary,info=native.compile_native('shorter',HERE/'network/capped_trials.cpp',
                                     [HERE/x for x in files],('-O3',))
    table=s.traffic()
    rows=[]
    runs=[]
    for t in s.trials():
        if not t.stagger:continue
        args=t.argv(table)
        text=sp.check_output(['nice','-n','12',str(binary),*args],text=True,timeout=550)
        metrics,_,counts=s.parse(t,text)
        need(not any(r['beyond'] for r in metrics),'Skew after rate limit')
        changed=next(r for r in metrics if r['event']=='correction')
        need(changed['max_ns']<=191,'Ignored limit')
        rows.extend(metrics)
        runs.append(dict(trial=t.name,args=args,hash=data_hash(text.encode()),**counts))
        print(t.name,counts['commands'],max(r['max_ns'] for r in metrics),flush=True)
    return rows,dict(build=info,runs=runs)


def verify(record=False):
    grid=[estimate(*v) for v in product(range(17),(False,True),(0,100,200,400))]
    need(not estimate(16,True,0)['fits'] and estimate(8)['fits'] and
         not estimate(8,True,200)['fits'] and not estimate(4)['fits'],'Clock trade')
    budget=[monitor(delay,stall) for delay,stall in product((4.,4.5,5.,6.),(64,96,128,192))]
    need(monitor()['fits'] and not monitor(6.)['fits'],'Protection timing')
    clocks,info=replay()
    info.update(sources={f:digest(HERE/f) for f in ('capped.py','synchrony.py','intent_budget.py',
         'request_budget.py','evidence/request-budget.json','evidence/fleet-motion.csv',
         'evidence/combined-fit.json','m0/request_stage.c','m0/quick_edge.c')},
         hashes=[data_hash(tab(x).encode()) for x in (grid,budget,clocks)])
    save(EVIDENCE/'correction.csv',tab(grid),record)
    save(EVIDENCE/'correction-monitor.csv',tab(budget),record)
    save(EVIDENCE/'correction-clocks.csv',tab(clocks),record)
    save(EVIDENCE/'correction.json',canonical(info),record)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
