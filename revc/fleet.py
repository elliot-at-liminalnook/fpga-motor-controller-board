"""Matched per-axis communication services for a 24 or 48 motor robot."""
import argparse
from dataclasses import replace
from itertools import product
import random
from . import transport as t
from .held import HERE,EVIDENCE,need,canonical,data_hash,digest
from .baseline import save,tab


def applies(kind,backend,s):
    # A repeated estimate in the grid never implies a test of a technology
    # that the disturbance does not affect.
    return (s.name in ('isolated','slow','burst') or
            s.name=='occupied' and kind=='switched' or
            s.name=='retry' and backend.startswith('can') or
            s.name=='slow_serial' and (kind=='chain' or backend=='serial'))


def motion():
    for axes,div,s in product((24,48),(0,2,1),t.STRESS):
        for kind,g,ports,rate,backend,cut,trial,b in t.schedules(axes,div,s):
            if not applies(kind,backend,s):continue
            yield dict(axes=axes,topology=kind,group=g,links=ports,Mbps=rate,backend=backend,
                stream_div=div,stress=s.name,break_axes=cut,
                first_command_ns=trial.first,command_ns=trial.command,state_ns=trial.state,log_ns=trial.diag,
                command_bound_ns=b.command,state_bound_ns=b.state,cycle_bound_ns=max(b.next_free,b.state,b.diag),
                log_bound_ns=b.diag,beacon_bound_ns=b.stamp,
                down_wire_ns=b.down,up_wire_ns=b.up,slack_ns=b.slack(),
                window='fits' if b.slack()>=0 else 'exceeded')


def jobs():
    # Stagger power changes. No independence claim for intent='none'.
    for axes,g,stride,rate,s,mode in product((24,48),(2,4,6,8),(1,2,3,4),t.can.RATES,
                              (t.STRESS[0],t.STRESS[2],t.STRESS[3]),('none','single','combined')):
        if g%stride==0:
            yield t.power(axes,g,stride,rate,s,mode)


def stock():
    for axes,g,width,s in product((24,48),(2,3,4,6),(2,4),(t.STRESS[0],t.STRESS[2])):
        yield t.native(axes,g,width,s)


def perturb(n=4000):
    """Challenge the analytic queue envelope with shorter individual transmissions.

    Independently move releases earlier. Include a slow diagnostic already
    in flight when a state appears and a full-size traffic burst after idle.
    """
    rng=random.Random(0x20261215)
    equal=lows=missed=0
    for _ in range(n):
        count=rng.randrange(1,13)
        rate=rng.choice((100,1000))
        size=rng.choice((134,182,278))
        trace=rng.choice((134,182,278))
        s=replace(t.STRESS[0],block=rng.randrange(3))
        a=[]
        b=[]
        plan=[]
        for i in range(count):
            release=rng.randint(1,40)*10_000
            second=release+rng.randint(0,10)*1000
            a.append((release,t.wire(size,rate)))
            b.append((second,t.wire(trace,rate)))
            actual=rng.randint(1,release)
            log=rng.randint(actual,second)
            plan.extend([(actual,0,i,rng.randint(84,size)),(log,1,i,rng.randint(84,trace))])
        wait=t.blocking(rate,s)
        final=t.drain(a+b,wait)
        control=min(final,t.drain(a,max(wait,t.wire(trace,rate))))
        times=t.merge(plan,rate,s)
        result=max(times[0,k] for k in range(count))
        need(result<=control and max(times.values())<=final,'Violation of queue bound')
        equal+=int(result==control)
        lows+=int(min(times[1,k] for k in range(count))<result)
        # A flawed bound assumes the diagnostic can be interrupted instantly.
        if result>t.drain([(x,t.wire(length,rate)) for x,role,_,length in plan if not role],wait):
            missed+=1
    need(lows>0 and missed>0,'Unchallenged priority bound')
    return dict(shuffles=n,tight=equal,earlier_diagnostic=lows,preemptible_assumption_failed=missed)


def lookup(rows,**filters):
    subset=[r for r in rows if all(r[k]==v for k,v in filters.items())]
    need(len(subset)==1,('Schedule filter',filters,len(subset)))
    return subset[0]


def verify(record=False):
    m=list(motion())
    p=list(jobs())
    native=list(stock())
    def get(k,backend,scenario='isolated',group=4,ports=1,divider=1,rate=1000):
        return lookup(m,axes=48,topology=k,backend=backend,stress=scenario,group=group,
                      links=ports,stream_div=divider,Mbps=rate)
    nominal=get('switched','serial')
    can=get('switched','can5')
    need(nominal['slack_ns']>can['slack_ns']>0,'Switched schedules')
    need(get('switched','serial','occupied')['slack_ns']>0 and
         get('switched','serial','burst')['slack_ns']<0,'Priority sensitivity')
    need(get('switched','can5','retry')['slack_ns']<0 and
         get('switched','can5','retry',divider=2)['slack_ns']>0,'Retry cost')
    for r in m:
        if r['topology']!='chain' or r['backend']!='overlap':continue
        old=lookup(m,backend='serial',**{k:r[k] for k in
              ('axes','group','topology','links','stream_div','stress')})
        need(old['command_ns']==r['command_ns'] and old['state_ns']==r['state_ns'] and
             old['log_ns']>=r['log_ns'],'Log time or effect on control')
    before=get('chain','serial',rate=100)
    after=get('chain','overlap',rate=100)
    need(before['slack_ns']<0<after['slack_ns'],'Overlap experiment')
    need(all(r['command_ns']<=r['command_bound_ns'] and r['state_ns']<=r['state_bound_ns']
         and r['log_ns']<=r['log_bound_ns'] for r in m),'Non-conservative summary')
    summary=dict(cycle_ns=t.MS,command_ns=t.READY,motion=len(m),battery=len(p),commercial=len(native),
                 queues=perturb(),stressvectors=[vars(s) for s in t.STRESS],
                 tables={k:data_hash(tab(rows).encode()) for k,rows in
                         [('motion',m),('power',p),('commercial',native)]},
                 lan9252c='e1a7c0c1a023a5947e117ba5ec740451daee6b27e136740714e83cc92b80e05b',
                 sources={f:digest(HERE/f) for f in ('transport.py','fleet.py','network/route.hpp',
                         'bus_time.py','evidence/bus-time.csv','evidence/bus-edge.json')})
    save(EVIDENCE/'fleet-motion.csv',tab(m),record)
    save(EVIDENCE/'fleet-power.csv',tab(p),record)
    save(EVIDENCE/'fleet-native.csv',tab(native),record)
    save(EVIDENCE/'fleet.json',canonical(summary),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
