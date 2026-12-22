"""Schedule an optional measurement in the full drive workload, not on an idle CPU."""
from . import free_slots as core,port as sensor
from .free_slots import (patterns,pipeline,Job,check,fill,cc,EVIDENCE,receipt,product,
                         argparse,lru_cache,ceil)
from .crest import tables
INPUTS=[*core.INPUTS,*sensor.INPUTS,core.__file__,sensor.__file__,__file__,
            EVIDENCE/'free_slots.json',EVIDENCE/'free_slots-timing.csv.gz',EVIDENCE/'port.json',
            EVIDENCE/'secondary_core-sources.json',sensor.REF/'secondary_core.tsv',
            'docs/rev-e/OPTION-TEST.md','docs/rev-e/ADVANCE-TEST.md']
HANDOFF=(160,320,640)
SOURCES=(('single',0,0),*product(('assist','relay'),(160,240),HANDOFF))


@lru_cache(None)
def reader(cpu,level):
    return max(int(v[level]) for v in tables('observations-costs')if v['cpu']==cpu)


@lru_cache(None)
def status(level):
    return next(r for r in core.eb.estimates()if r['cpu']=='m4' and r['level']==level
                 and r['stretch']==1. and r['motors']==1)


@lru_cache(None)
def secondary(level,kind,mhz,move,scale,k,lead):
    # Reserve distinct mailbox windows. The assist schedules the diagnostics
    # after they are handed over at latest. It does not preempt the drive.
    if not mhz:return 1,0,0
    costs=status(level)
    rx=reader('m4',level)
    # Windows in microseconds. Each reservation includes its entry cost.
    # Tie to the 1 ms timer. The 1 us tails cover the earlier clock spread.
    transfers=[(250,391,costs['boundary']+move),
               (750,845,costs['half']+move),(885,978,costs['state']+move)]
    if kind=='relay':
        for j in range(k):
            by=1000*(j+1)/k-lead
            process=rx+move+(rx if (j+1)%(k//2)==0 else 0)
            # Each confirmation precedes the local receive window. The
            # decimated record pays another complete parse as encoding proxy.
            transfers.append((by-20,by-1,process))
    intervals=[]
    jobs=sorted(transfers,key=lambda t:t[1])
    total=sum(w+160 for _,_,w in jobs)
    cap=mhz*999*4//5-total
    # Preempt service at each sensor window. Give the 19 us of protected
    # time to that observation only. The other checks have flexible windows.
    margin=10**6
    for t,u,w in transfers[3:]:
        margin=min(margin,int((u-t)*mhz)-ceil((w+160)*scale))
        intervals.append((t,u))
    for t,u,w in transfers[:3]:
        available=u-t
        pieces=1
        for j,a in intervals:
            if j<u and a>t:
                available-=min(u,a)-max(t,j)
                pieces+=1
        cap-=160*(pieces-1)
        margin=min(margin,int(available*mhz)-ceil((w+160*pieces)*scale))
    return int(cap>=0 and margin>=0),cap,margin


def schedule(track,periods,level,n,scale,k,lead,kind,mhz,move,marker=100):
    plans,slices,ready,same=track
    half=sum(periods[:30])
    last=sum(periods)
    active=core.background('prior',level,periods)
    check(marker in (100,150),'clock reference')
    for j in active:
        if j.name=='timer':j.start=last-480*(marker-3)
    if mhz:
        for j in active:
            if j.name in ('epoch','middle','reply'):j.work=move
            if j.name=='reply':j.by=last-480*116
    count=2 if kind=='relay'else k
    for i in range(count):
        boundary=round((i+1)*last/count)
        if i==count//2-1:boundary=half
        active.append(Job('reading'+str(i),boundary-480*lead,boundary-480*50,
                        reader('m7',level)))
    sequence=sorted(active,key=lambda j:j.by)
    lines=fill(sequence,slices,scale,160)
    control=min(u['control'] for u in plans)
    post=min(u['post'] for u in plans)
    cost=sum(u['work']for u in plans)+sum(j.work for j in sequence)+160*len(lines)
    budget=last*4//5-cost
    missing=[a.name for a in sequence if a.closed<0]
    # A partial run cannot report used time as proof of spare capacity.
    aligned=all(r['consistent']for r in ready)
    fit=int(same and min(control,post)>=0 and aligned and not missing)
    supplied,aux,extra=secondary(level,kind,mhz,move,scale,k,lead)
    return dict(marker=marker,level=level,plan=n,factor=scale,khz=k,lead_us=lead,service=kind,
           mhz=mhz,transfer=move,control=control,post=post,space=budget,
           missed=' '.join(missing),fits=fit,other=supplied,reserve=aux,
           narrowest=extra,passed=int(fit and supplied and budget>=0))


def latency(k,lead,kind,path):
    # The last useful conversion is the one reserved for the next half
    # millisecond law. A later conversion cannot change the pending duty.
    np=sensor.np
    rate=k*1000
    duration={'local':25,'remote':75,'pair':60}[path]
    until=lead+duration+5+20*int(kind=='relay')
    trigger=(-until)%(1000//k)
    spec=sensor.statistics(rate,True)
    response={}
    for key in ('median','ninety'):
        time=np.arange(500)
        first=np.ceil((time+spec[key+'_us']+until)/500.)*500.+50.-time
        response[key]=max(first)
        response[key+'_over']=int(sum(first>1000))
    return dict(khz=k,lead_us=lead,service=kind,path=path,trigger=trigger,
                lead_total=until,continuous_bound=until+spec['ninety_us']+550.,**response)


def run(record=False):
    data=[];prior=[]
    for level,n,scale in product(('table','busy'),range(-8,9),(1.,1.2)):
        intervals=patterns(n)
        track=pipeline(level,intervals,scale,16,24)
        baseline,_,_=core.check_one(level,n,scale,16,24,'prior',160,track)
        prior.append(baseline)
        for k,lead,(kind,mhz,mv),marker in product((2,4,8),(65,80,105),SOURCES,(100,150)):
            data.append(schedule(track,intervals,level,n,scale,k,lead,kind,mhz,mv,marker))
    ref=tables('free_slots-timing')
    current=[z for z in ref if z['level']in ('table','busy')and z['mode']=='prior' and
               z['guard']=='24'and z['transfer']=='16'and z['switch']=='160']
    for a,b in zip(current,prior,strict=True):
        check(all(a[k]==str(val)for k,val in b.items()),'prior changed')
    select=[]
    for key,group in cc.group(data,['marker','level','khz','lead_us','service','mhz','transfer']):
        check(len(group)==34,'plan coverage')
        select.append(dict(**key,met=sum(i['fits']for i in group),service_ok=sum(i['other']for i in group),
               space=min(i['space']for i in group),reserve=min(i['reserve']for i in group),
               narrowest=min(i['narrowest']for i in group),all=sum(i['passed']for i in group)))
    windows=[latency(*case)for case in product((2,4,8),(65,80,105),
                                 ('single','assist','relay'),('local','remote','pair'))]
    out=cc.write('option',[('paths',data,True),('summary',select,False),
                           ('latency',windows,False)],record)
    receipt('option',INPUTS,dict(rows=len(data),equal=len(current)),record,out)


if __name__=='__main__':
    opts=argparse.ArgumentParser(description=__doc__)
    opts.add_argument('--record',action='store_true')
    run(**vars(opts.parse_args()))
