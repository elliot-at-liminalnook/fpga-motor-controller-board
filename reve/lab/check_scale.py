"""Compare an independent voltage with a current path isolated from gain errors."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import argparse
import ctypes as ct
from dataclasses import replace
import numpy as np

from . import gain_event as g
from .gain_event import d,a,test,check
from .records import EVIDENCE
from ..controller import scale

INPUTS=[*g.INPUTS,g.__file__,scale.__file__,'docs/rev-e/SCALE-TEST.md',
        EVIDENCE/'gain_held.json',EVIDENCE/'polarity-sources.json',__file__]
IDS=range(5350,5356)
PLANS=[f for f in g.PLANS if f.name!='single']+[
    g.Fault('reference'),g.Fault('tiny',.50,command=.025),g.Fault('tiny_drift',.5,3000,.025),
    g.Fault('weak_loss',.72,1000,.1),g.Fault('negative',.5,1,-1.),
    g.Fault('negative_drift',.5,3000,-.1),g.Fault('reverse_gain',1.33,500,-1.)]


def reference(lot,i,j,count):
    r=d.c.p.rng(lot,i,'electronics',18870+j)
    level=2.5*(1.+r.uniform(-.002,.002))
    voltage=3.3*(1.+r.uniform(-.005,.005))
    return np.rint(4096*level/voltage+r.uniform(-3.,3.)+r.normal(0.,1.,count)).astype(int)


def run_set(tool,inject,lot,index,motor):
    j=list(d.c.DUTY).index(motor)
    reader=d.c.s.USERS[(index+j)%4]
    fit=d.c.s.setup(tool.sensor,motor,reader,lot,index)
    r=d.c.p.rng(lot,index,'mechanics',5179+j)
    initial,phase=r.uniform(0.,2*np.pi,2)
    n=464
    idx=204
    start=idx*3
    first=start+1
    check(fit.accepted,'setup rejected')
    profile=next(p for p in a.PROFILES if p.name=='index')
    volts=reference(lot,index,j,n*3)
    for q,p in enumerate(PLANS):
        name=p.name
        case={'both_still':'rest','both_slow':'creep','short_L':'reverse','noise':'vibrate'}.get(
                    name,'positive')
        b=d.c.Spec(motor=motor,n=n,reader=reader,case=case,command=p.command*d.c.DUTY[motor][3],
                         initial=initial,phase=phase)
        if name=='weak_flux':b=replace(b,Rgain=1.32,power=.89)
        if name=='low_L':b=replace(b,Lgain=.52)
        if name=='short_L':b=replace(b,Lgain=.66)
        if name=='noise':b=replace(b,white=2.5)
        cmd=d.c.request(b)
        if name=='step':cmd[idx:idx+110,0]*=.10
        x=d.c.prepare(tool.sensor,lot,index,b,fit)
        offset=(q*11+j*3+index*7)%25
        shape=g.pattern(n,idx*75+offset,p)
        stage='SGI'[(index+j+q)%3]
        h=d.t.power(stage,lot,index)
        fault=name=='reference' or p.to!=1.
        event='ref' if name=='reference' else 'gain' if fault else '-'
        same=None
        for paths in ((3,1) if p.to!=1. else (3,)):
            inject(shape.ctypes.data,len(shape),paths)
            row=tool.run(x,h,'separate',cmd)
            inject(None,0,0)
            if same is not None:
                check(np.array_equal(same,row.pulses['torque']),'monitor affected physical trajectory')
            same=row.pulses['torque']
            size=row.length()
            pos=d.pos.sense(x,size)
            meas=d.signals(row,pos)
            facts=d.grade(row,name,event,first,pos,stage,cmd)
            trial=d.Trial(name,event,first,meas,facts,row)
            info=a.features(meas,row.inputs[:,:,:3])
            flags=a.flags(info,profile)
            mismatch=scale.drift(meas.lead[:,:2],meas.second[:,:2])
            cost=test.h.effort(trial)
            # Reference sample 12, ready only for the following boundary.
            raw=volts[:size].copy()
            if name=='reference':raw[start:]=3200
            known=np.r_[False,scale.known(raw[:-1])]
            affected=np.rint((raw-2048)*shape[12::25][:size]).astype(int)+2048
            ref=np.r_[False,scale.known(affected[:-1])]
            for label,monitor in ([('coupled',known),('pilot',ref)] if paths==3 else [('isolated',known)]):
                for integrate in (False,True):
                    total=(flags!=0)|monitor
                    if integrate:total|=mismatch
                    where=d.first(total)
                    stop=d.shadow(trial,where)
                    late=d.shadow(trial,where+1 if where!=-1 else -1)
                    result={} if not fault else cost(stop['cut'])
                    if not fault:result=dict(large=-1,delivered=-1,error_mNms='')
                    after=cost(late['cut'])['delivered'] if fault else -1
                    yield dict(**facts,kind=label+('_slow' if integrate else ''),
                         group=('injection' if p.to!=1. else 'known' if fault else 'ordinary'),
                         offset=offset,reason=int(flags[where]) if where!=-1 else 0,
                         reference=d.first(monitor),extended=d.first(mismatch),
                         late_plus_one=late['unsafe'],large_plus=after,**stop,**result)


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    path,base=g.compile_plant()
    src,info=d.sc.wire.library()
    instrument=d.sc.Instrument(path,d.sc.wire.connect(src))
    setter=ct.CDLL(str(path)).pattern
    setter.argtypes=[ct.c_void_p,ct.c_uint,ct.c_uint];setter.restype=None
    lot='confirmation'
    def item(pair):return list(run_set(instrument,setter,lot,*pair))
    data=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for j,batch in enumerate(pool.map(item,product(IDS,d.c.DUTY))):
            data+=batch
            if j%8==7:print(j+1,len(data),flush=True)
    profiles=sum(6 if p.to!=1. else 4 for p in PLANS)
    check(len(data)==len(IDS)*8*profiles,'coverage')
    for key,group in test.cc.group(data,['kind','group']):
        print(key,test.h.group(group))
    tables=[(n,[dict(**k,**test.h.group(v),extra=sum(y['large_plus']==1 for y in v))
                  for k,v in test.cc.group(data,['kind',tag])],False)
            for n,tag in [('summary','group'),('episodes','episode')]]
    files=test.cc.write('proof_voltage',[('trials',data,True),*tables],record)
    test.receipt('proof_voltage',INPUTS,dict(ids=list(IDS),lot=lot,compiler=base,reader=info),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
