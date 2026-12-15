"""Replay the two heavy-axis monitor schedules with a first-pulse deadline."""
import argparse
import csv
import json
import math
from . import alignment as al,exchange as ex
from .held import HERE,WORK,EVIDENCE,digest,data_hash,canonical,need
from .baseline import save,tab

# Index in the 50 us update. The previous comparison used a 72-bit
# message. The direct check uses seven 16-bit words.
FIRST=800
LAST=872


def serial(s,bits=112):
    # Count from select to received status. Include a command interval
    # and the slower of one serial bit and eight monitor clocks.
    stop=(16+16*bits)*s.f/168.
    return math.floor(stop)-2,math.ceil(stop+max(16*s.f/168,8.))+2


def traces():
    record=json.loads((EVIDENCE/'alignment.json').read_text())
    keys=record['columns']
    idx=[keys.index(k) for k in ('active','stop','reduce_busy','total_data','decode_busy','busy')]
    logs={r['group']:r for r in record['logs']}
    need(len(logs)==24,'Alignment profiles')
    for s in al.conditions():
        for n,paths in ((6,('H6',)),(7,('P','arm','H7'))):
            k=f'align-{n}-{s.title()}'
            p=WORK/(k+'.log')
            need(digest(p)==logs[k]['trace'],'Regenerate alignment before using '+k)
            cases=[]
            with p.open() as f:
                for path in paths:
                    for t in al.scenarios(s,path,True):
                        run=t.scenario.run
                        live=[]
                        for i in range(run.frames):
                            words=next(f).split()
                            need(len(words)==len(keys) and words[0]==t.name and int(words[1])==i,'Frame binding')
                            if path!=paths[-1]:continue
                            active,stop,*cost=[int(words[j]) for j in idx]
                            if active and not stop:live.append((i,*cost))
                        if path==paths[-1]:
                            need(live and all(x[0]==j for j,x in enumerate(live)),'Missing prefix')
                            cases.append((run.shift,live))
                need(next(f,None) is None and len(cases)==15,'Timing cases')
            yield s,n,cases


def schedule(s,n,cases,kind,watch,delay,handoff=128):
    need(kind in ('direct','marker','early') and 0<=handoff<=ex.RESERVE and
         n in (6,7) and min(watch,delay)>=0,'Workload')
    direct=kind=='direct'
    lo,hi=serial(s,112 if direct else 72)
    if direct:need(al.THRESHOLD< FIRST<=lo<=hi<=LAST,'Report outside interval')
    else:need(hi==s.elapsed,'Earlier serial deadline')
    arrival=LAST if direct else al.THRESHOLD
    f=s.f
    # One extra memory wait per word. The lower bound on busy
    # includes two cycles per data access, so half bounds the count.
    extra=math.ceil(watch/2.)
    time_left=current_left=overwrite=slack=1000000
    late=waited=samples=lost=0
    for shift,rows in cases:
        finish=0
        capture=50./3.+al.JITTER+delay
        compare=(8400-4200//n-shift)/168.
        for i,reduce,data,decode,decision in rows:
            samples+=1
            awake=math.ceil(f*(50*i+s.end(shift)+al.JITTER*(-1 if i%2 else 1)+delay))
            slack=min(slack,awake-finish)
            waited+=int(awake<finish)
            # Charge arbitration for the entire old monitor including
            # its original serial decoder even if it is replaced here.
            reduced=max(awake,finish)+ex.OVERHEAD+reduce+data
            reuse=math.floor(f*(100.+i*50-shift/168.+s.skew(shift)-al.JITTER))
            overwrite=min(overwrite,reuse-reduced)
            base=50*(i+1)
            arrived=math.ceil(f*(base+al.JITTER))+arrival
            ready=math.ceil(f*(base+capture))
            prior=max(reduced,arrived)+(0 if direct else decode)
            checked=max(prior,ready)+watch+extra
            if kind=='early':
                # A control that ignores the pulse, to isolate the
                # schedule cost of waiting for the physical edges.
                checked=prior
            deadline=math.floor(f*(base+compare-al.JITTER))
            margin=deadline-checked-handoff
            time_left=min(time_left,margin)
            late+=int(margin<0)
            finish=checked+decision+ex.RESERVE
            gap=math.floor(f*(base+50-al.JITTER))-finish
            current_left=min(current_left,gap)
            lost+=int(gap<0)
    return dict(profile=s.title(),channels=n,method=kind,delay_us=delay,
                first=lo,last=hi,cutoff=arrival,busy=watch,extra=extra,handoff=handoff,
                active=samples,queued=waited,ready_slack=slack,reuse_left=overwrite,
                pulse_left=time_left,pulse_late=late,current_left=current_left,current_late=lost)


def compare(cases):
    stats=[]
    costs={'early':0}
    for key,name in (('marker','pulse-marker'),('direct','width-report')):
        path=EVIDENCE/(name+'.csv')
        meta=json.loads((EVIDENCE/(name+'.json')).read_text())
        need(digest(path)==meta['table'],'Width report inputs')
        with path.open() as f:
            costs[key]=max(int(float(z['watch_busy'])) for z in csv.DictReader(f))
    for s,n,block in cases:
        for kind,cost in costs.items():
            for delay in (0.,2.,4.):
                stats.append(schedule(s,n,block,kind,cost,delay))
    return stats


def verify(record=False):
    results=compare(traces())
    need(len(results)==216 and all(z['active']>0 for z in results),'Missing workload')
    info=dict(table=data_hash(tab(results).encode()),sources={p:digest(HERE/p) for p in
        ('width_budget.py','alignment.py','exchange.py','evidence/alignment.json',
         'evidence/width-report.json','evidence/pulse-marker.json')})
    save(EVIDENCE/'width-budget.csv',tab(results),record)
    save(EVIDENCE/'width-budget.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
