"""Exercise the actual serial receiver, voter and restart guard with fresh physical traces."""
import argparse
import csv
import numpy as np

from . import monitor_route as route,alarm_confirm as trial
from .monitor_route import f
from .alarm_confirm import a,check,d
from .records import EVIDENCE,OUT,receipt,digest

BENCH=['reve/lab/monitor_bench.hpp','reve/lab/monitor.cpp']
INPUTS=[*route.INPUTS,*BENCH,route.__file__,__file__]
IDS=[5510]
PROFILE=next(v for v in a.PROFILES if v.name=='index')


def table():
    values=np.arange(256,dtype=np.uint16)<<8
    for i in range(15,7,-1):
        values^=np.where((values>>i)&1,0x107<<(i-8),0).astype(np.uint16)
    return values.astype(np.uint8)


CRC=table()


def lane(n,tag,angle,counts,status,initial):
    # Pack at the sender, independently of the serial receiver's bit logic.
    check(counts.shape==(n,3) and np.all((counts>=-32768)&(counts<32768)),'signed samples')
    check(np.all((angle>=0)&(angle<65536)),'wrapped shaft')
    data=np.empty((n,12),dtype=np.uint8)
    for i,v in enumerate((tag,angle,*counts.T)):
        data[:,2*i]=(v>>8)&255
        data[:,2*i+1]=v&255
    data[:,10]=status
    r=initial
    for i in range(11):r=CRC[r^data[:,i]]
    data[:,11]=r
    return data


def assemble(meas,raw,reference=None):
    n=len(meas.angle)
    check(0<n<65536 and len(raw)==n,'packet count')
    tag=np.arange(n,dtype=np.uint16)
    values=a.features(meas,raw)
    # Each flag is evaluated from observations available by the stated time.
    # Transport test uses an ideal constant on the pilot channel. Gain
    # errors and nonideal pilot dynamics are covered separately.
    flat=(np.ptp(a.a.take(raw),axis=1)==0).all(axis=1)
    flat[:2]=False
    status=(0xa0+meas.bad.astype(int)+2*flat+4*(values['coincidence']>1408)
           +8*(values['jump']>96))
    main=lane(n,tag,meas.angle,meas.lead,status,0x5a)
    if reference is None:reference=np.full(n,3103,dtype=int)
    other=np.column_stack((meas.second[:,:2],reference))
    alt=lane(n,tag,meas.optical,other,0x50+values['copy2'].astype(int),0xa5)
    mask=a.flags(values,PROFILE)
    # Python reports a clipped backup without also testing difference.
    # Hardware reports simultaneous causes for debugging.
    mask|=(abs(meas.lead[:,:2]-meas.second[:,:2])>144).any(axis=1)*a.CURRENT
    mask|=((reference<3055)|(reference>3151))*1024
    check(((mask>=0)&(mask<4096)).all(),'mask outside twelve bits')
    row=np.column_stack((main,alt,(mask>>8)&255,mask&255)).astype('u1')
    return mask,n.to_bytes(2,'big')+row.tobytes()


def physical(trials):
    out=[]
    for t in trials:
        expected,bits=assemble(t.signals,t.row.inputs[:,:,:3])
        index=d.first(expected!=0)
        cut=d.shadow(t,index+1 if index!=-1 else -1)
        where=int(expected[index]) if index!=-1 else 0
        out.append((dict(**t.log,group=trial.groups(t.episode),expected=index,mask=where,**cut),bits))
    return out


def model(early=False):
    return f.compile_model(route.TARGET,route.SOURCES,'monitor.cpp',
                    ['-DREVE_TEST']+(['-DE_EARLY'] if early else []),BENCH[:1])


def parse(lines):
    return {k:int(v) for k,v in (line.split() for line in lines.splitlines())}


def bench(record=False):
    results={}
    for early in (False,True):
        x=parse(f.simulate(model(early),timeout=390))
        print('early',early,x,flush=True)
        check(x['flips']==192 and x['asynchronous']==400 and x['rollover']>65536 and
              x['alias']==1 and x['restarts']==x['stops']==15,'missing stimulus')
        results['half' if early else 'full']=x
    receipt('logic_transport',INPUTS,dict(count=results,build=f.version()),record)


def run(workers=1,record=False):
    exe=model()
    cases,info=d.experiments('confirmation',IDS,physical,workers,extra=True)
    check(len(cases)==8*43*len(IDS),'incomplete motor traces')
    job=OUT/'vote_stream'
    job.mkdir(exist_ok=True)
    source=job/'input.bin'
    target=job/'output.csv'
    target.unlink(missing_ok=True)
    with source.open('wb') as stream:
        for _,packet in cases:stream.write(packet)
    n=sum(r['inputs'] for r,_ in cases)
    print('frames',n,'bytes',source.stat().st_size,flush=True)
    x=parse(f.simulate(exe,source,target,timeout=1200))
    check(x['streams']==len(cases) and x['frames']==n,'dropped traces')
    data=[]
    with target.open() as fp:
        pairs=zip(cases,csv.DictReader(fp),strict=True)
        for i,((row,_),fix) in enumerate(pairs):
            o={k:int(v) for k,v in fix.items()}
            check(o['episode']==i and o['slots']==row['inputs'],'reordered traces')
            check(o['first']==row['expected'] and o['flags']==row['mask'] and o['exact'],
                  f'digital disagreement {i} {row["episode"]} {o} {row}')
            check(o['reason']==o['flags'],'lost first reason')
            if o['initial']>=0:
                check(o['initial']==50 and o['close']==o['first'],'run timing')
            else:check(o['close']==-1 and 0<=o['first']<50,'unexpected start failure')
            data.append(dict(**row,number=i,digital=o['first'],drop=o['close'],armed=o['initial'],
                             cause=o['reason'],differences=o['differences']))
    total=[]
    for key,group in trial.cc.group(data,['group']):
        hazard=[r for r in group if r['event']!='-' and r['first_bad']>=0]
        summary=dict(**key,count=len(group),frames=sum(r['inputs'] for r in group),
                     refused=sum(r['armed']<0 for r in group),
                     early=sum(r['false'] for r in group),stops=sum(r['drop']>=0 for r in group),
                     hidden=sum(r['hidden'] for r in group),hazards=len(hazard),
                     late=sum(r['unsafe'] for r in hazard),
                     digital_late=sum(r['drop']<0 or r['drop']+1>r['first_bad'] for r in hazard),
                     above=sum(r['exceeds_disk'] for r in group))
        total.append(summary)
        print(summary,flush=True)
    files=trial.cc.write('logic',[('streams',data,False),('groups',total,False)],record)
    receipt('logic_sensor',[*INPUTS,*trial.INPUTS,trial.__file__,
            EVIDENCE/'adjacent_held.json'],dict(**x,build=f.version(),source=digest(source),
            reply=digest(target),**info),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--bench',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    args=ap.parse_args()
    if args.bench:bench(args.record)
    else:run(args.workers,args.record)
