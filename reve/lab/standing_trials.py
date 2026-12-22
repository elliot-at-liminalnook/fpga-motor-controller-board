"""Drive the balancing plant from the actual receiver's single, latched permission trace."""
import argparse
from dataclasses import dataclass,replace
from concurrent.futures import ThreadPoolExecutor
import numpy as np

from . import standing as gate,balance_trials as challenge
from .balance_trials import b,choose,check,cc,receipt,EVIDENCE,BEGIN

INPUTS=[*gate.INPUTS,gate.__file__,*challenge.INPUTS,challenge.__file__,__file__,
        EVIDENCE/'standing.json',EVIDENCE/'wheel_motion.json']
TRIALS=range(8050,8066)


@dataclass(frozen=True)
class Test:
    name:str
    span:int=2
    silence:int=0
    extra:str=''


def cases():
    yield Test('always')
    for limit in [2,12,32]:
        for duration in sorted({1,3,11,limit-2,limit-1,limit,10000}):
            if duration:
                key=str(duration) if duration<10000 else 'forever'
                yield Test(f'gap_{limit}_{key}',limit,duration)
    for other in ('power','clock','drift','stale','late','cutoff','stamp','badcheck'):
        yield Test(other,12,10,other)


def stream(case):
    role=gate.Role(duration=case.span*1000)
    start=BEGIN
    end=start+case.silence*2
    events=[]
    for k in range(b.COUNT):
        t=gate.exchange(role,k)
        if start<=k<end:t=replace(t,raw=b'')
        if case.extra=='power' and k==start+2:t=replace(t,qualified=0)
        if case.extra=='clock' and k==start+4:t=replace(t,local=t.local-500)
        if case.extra=='drift' and k>=start:t=replace(t,local=t.local+k-start+1)
        if k==end:
            if case.extra=='late':t=replace(t,delay=946)
            if case.extra=='cutoff':t=replace(t,delay=945)
            if case.extra=='stamp':t=replace(t,raw=gate.message(role,k,when=t.time-1000))
            if case.extra=='stale':t=replace(t,raw=gate.message(role,start-2))
            if case.extra=='badcheck':t=replace(t,raw=t.raw[:-1]+bytes([t.raw[-1]^1]))
        events.append(t)
    return role,events


def signals(fn,case):
    g,e=stream(case)
    guard=gate.verify(fn,g,e)
    full=np.flatnonzero(guard[:,3])
    edge=int(full[0]) if len(full) else -1
    # Only active, then off. Pass the corresponding permit, not a time
    # until cutoff, to eb_loop. This compression would be invalid for
    # a command carrying a target or for any restartable program.
    wanted=(np.arange(len(e))<edge) if edge>=0 else np.ones(len(e),bool)
    check(np.array_equal(guard[:,0],wanted),'noncausal compression')
    at=BEGIN+2*case.silence
    census=dict(scenario=case.name,cut=edge,first_reason=int(guard[-1,3]),
        duration=case.span,renewals=int(guard[:,1].sum()),
        returning=int(guard[at,1]) if at<b.COUNT else -1,
        returning_error=int(guard[at,2]) if at<b.COUNT else -1)
    return census


def run(workers=1,record=False):
    check(1<=workers<=4,'workers')
    table,guard=gate.library()
    receiver=gate.connect(table)
    actions=[signals(receiver,v) for v in cases()]
    path,compiled=b.library()
    fn=b.connect(path)
    active=choose.finalists()
    for ctrl in active:ctrl.pack()
    def series(i):
        s=b.sample('confirmation',i)
        noise=b.noise('confirmation',i)
        stats=[];waves=[]
        for choice in actions:
            m=replace(s,cut=choice['cut'])
            for ctrl in active:
                key=dict(index=i,scenario=choice['scenario'],estimator=ctrl.estimator)
                q=b.execute(fn,m,ctrl,noise)
                z=b.score(m,q,key)
                if m.cut>=0:
                    check(0<=z['cut']<=m.cut,'torque beyond guard')
                stats.append(dict(**z,authority_cut=m.cut))
                if i==8050 and ctrl.estimator=='offset' and choice['scenario'] in (
                    'gap_2_1','gap_12_3','gap_12_11','gap_32_11','gap_32_forever','always'):
                    waves.extend(b.trace(q,key,4))
        return stats,waves
    with ThreadPoolExecutor(workers) as pool:
        rows=list(pool.map(series,TRIALS))
    data=sum((z for z,_ in rows),[])
    traces=sum((z for _,z in rows),[])
    stats=challenge.stats(data)
    for row in stats:
        if row['estimator']=='offset':print(row['scenario'],row['passes'],row['earliest'])
    files=cc.write('standing_motion',[('authority',actions,False),('reports',data,True),
                    ('results',stats,False),('examples',traces,True)],record)
    receipt('standing_motion',INPUTS,dict(guard=guard,plant=compiled,
            simulations=len(data),ticks=len(actions)*b.COUNT),record,files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--workers',type=int,default=1)
    run(**vars(parser.parse_args()))
