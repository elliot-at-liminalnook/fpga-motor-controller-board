"""Exhaustive periodic schedules using max-plus recurrences and direct event replay."""
import argparse
import numpy as np

from . import combined as c
from .combined import receipt,check,EVIDENCE,cc

INPUTS=[*c.INPUTS,c.__file__,EVIDENCE/'delivery.json',__file__]
CHOICES=tuple((k,p) for k in range(12) for p in range(3))
INDEX=np.indices((36,36,36),dtype=np.int32).reshape(3,-1)


def bounds(base,link,factor):
    zero=[c.step(c.CORE,*base,k,order,link,factor,floor=True)[0] for k,order in CHOICES]
    def matrix(key):
        array=np.asarray([[r[key] for r in row] for row in zero],dtype=np.int64)
        return array[INDEX,np.arange(3)[:,None]]
    work=matrix('work')
    # Each slot produces max(a, carry + b) clocks relative to its reload.
    # New carry cannot be negative. Include the loop from the last slot.
    a=link.clocks-matrix('publish')
    b=work-c.CORE.ticks
    check(np.all(a>=b),'negative release penalty')
    f=np.maximum(a,0)
    carry=np.maximum.reduce([f[2],f[1]+b[2],f[0]+b[1]+b[2]])
    initial=carry
    margins=np.empty_like(a)
    packet=np.empty_like(a)
    cutoff=matrix('control')
    for i in range(3):
        result=np.maximum(a[i],carry+b[i])
        margins[i]=cutoff[i]-(result-a[i])
        packet[i]=link.clocks-result
        carry=np.maximum(result,0)
    cost=work.sum(axis=0)
    stable=cost<=3*c.CORE.ticks
    check(np.all(initial[stable]==carry[stable]),'failed periodic closure')
    return cost,stable,margins.min(axis=0),packet.min(axis=0)


def rank(kind,sender,link):
    base=c.settings(kind,sender)
    nominal,stress=[bounds(base,link,s) for s in (1.,1.2)]
    work,ok,gate,ready=nominal
    _,locked,slow,slow_post=stress
    free=int(c.CORE.ticks*3*.8)-work
    valid=ok&locked
    utility=np.minimum.reduce([slow,slow_post,free])
    passable=(utility>=0)&valid
    j=int(np.lexsort((free,np.minimum(gate,ready),utility,valid,passable))[-1])
    candidate=tuple(CHOICES[i] for i in INDEX[:,j])
    result=dict(kind=kind,sender=sender,link=link.key,options=len(valid),stable=int(valid.sum()),
                passing=int(passable.sum()),plan=' '.join(f'{k}/{p}' for k,p in candidate))
    details=[]
    for factor,(total,status,limits,publication) in zip((1.,1.2),(nominal,stress),strict=True):
        replay,found=c.step(c.CORE,*base,0,0,link,factor,vary=candidate)
        check(found==status[j],'lock disagrees')
        if found:
            check(min(r['control'] for r in replay)==limits[j],'control mismatch')
            check(min(r['publish'] for r in replay)==publication[j],'publication mismatch')
        check(sum(r['work'] for r in replay)==total[j],'cost mismatch')
        details.extend(dict(kind=kind,sender=sender,link=link.key,factor=factor,stable=int(found),
                   k=k,order=p,**r) for (k,p),r in zip(candidate,replay,strict=True))
    def fresh(v,m):return int(v[j]) if m[j] else ''
    result.update(cycles=int(work[j]),free=int(free[j]),control=fresh(gate,ok),post=fresh(ready,ok),
            slow=fresh(slow,locked),slow_post=fresh(slow_post,locked),screen=int(passable[j]))
    return result,details


def run(record=False):
    outcomes=[];data=[]
    for kind in c.b.COSTS:
        for sender in ('send','report_clock'):
            for link in c.PATHS:
                choice,detail=rank(kind,sender,link)
                outcomes.append(choice)
                data+=detail
                if kind=='table':print(choice)
    files=cc.write('periodic',[('summary',outcomes,False),('timeline',data,False)],record)
    receipt('periodic',INPUTS,dict(patterns=len(CHOICES)**3,groups=len(outcomes)),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
