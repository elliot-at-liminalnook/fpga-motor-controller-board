"""Check capture register overwrite as well as processor and decision deadlines."""
from collections import defaultdict
import argparse
import csv
import json
import math
from . import width_budget as w
from .held import HERE,EVIDENCE,need,digest,data_hash,canonical
from .baseline import tab,save


def schedule(s,n,groups,decode,compare,delay,reads):
    need(min(decode,compare,reads)>0 and n in (6,7) and delay>=0,'Bad clock case')
    f=s.f
    slack={'rise':10**7,'fall':10**7,'reuse':10**7,'pulse':10**7,'current':10**7}
    late=defaultdict(int)
    samples=queued=0
    def record(name,left):
        slack[name]=min(slack[name],left)
        late[name]+=int(left<0)
    for shift,block in groups:
        deadline=(8400-4200//n-shift)/168.
        finish=0
        for i,reduce,words,old,decision in block:
            samples+=1
            reading=i*50+s.end(shift)+w.al.JITTER*(-1 if i%2 else 1)
            local=math.ceil(f*(reading+delay))
            queued+=int(local<finish)
            reduced=max(local,finish)+w.ex.OVERHEAD+int(reduce)+int(words)
            reuse=math.floor(f*(100.+i*50-shift/168.+s.skew(shift)-w.al.JITTER))
            record('reuse',reuse-reduced)
            base=50*(i+1)
            # All first rising edges arrive by 7.74 us. Read after 8 us,
            # before the second cycle begins even at the widest duty.
            message=math.ceil(f*(base+w.al.JITTER))+w.LAST
            start=math.ceil(f*(base+8.+w.al.JITTER+delay))
            first=max(message,reduced,start)+reads
            record('rise',math.floor(f*(base+50./3.-w.al.JITTER))-first)
            # The earliest falling edge is at 9 us. Require the first
            # set to be safe even before halfway through the next cycle.
            ready=math.ceil(f*(base+50./3.+w.al.JITTER+delay))
            second=max(first+decode,ready)+reads
            record('fall',math.floor(f*(base+25.-w.al.JITTER))-second)
            checked=second+compare
            record('pulse',math.floor(f*(base+deadline-w.al.JITTER))-checked-128)
            finish=checked+decision+w.ex.RESERVE
            record('current',math.floor(f*(base+50.-w.al.JITTER))-finish)
    return dict(profile=s.title(),channels=n,delay_us=delay,reads=reads,
                decoder=decode,capture=compare,active=samples,queued=queued,
                **{k+'_left':margin for k,margin in slack.items()},
                **{k+'_late':late[k] for k in slack})


def run(costs):
    return [schedule(s,n,block,*costs,delay,read) for s,n,block in w.traces()
            for delay in (0.,2.,4.,6.) for read in (16,32,48,64)]


def measured(tag):
    path=EVIDENCE/(tag+'.csv')
    meta=json.loads((EVIDENCE/(tag+'.json')).read_text())
    need(digest(path)==meta['table'],'Timing experiment')
    with path.open() as f:items=list(csv.DictReader(f))
    return [max(int(float(r[k])) for r in items) for k in ('received','captured')]


def verify(record=False):
    stats=run(measured('staged'))
    need(len(stats)==384,'Timing sweep')
    info=dict(sources={p:digest(HERE/p) for p in ('capture_budget.py','width_budget.py',
         'evidence/alignment.json','evidence/staged.json')},table=data_hash(tab(stats).encode()))
    save(EVIDENCE/'capture-budget.csv',tab(stats),record)
    save(EVIDENCE/'capture-budget.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
