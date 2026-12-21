"""Slide a correlated, abrupt or gradual conversion scale error through the actual closed loop."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass,replace
from itertools import product
import ctypes as ct
import argparse
import numpy as np

from . import alarm_confirm as test
from .alarm_confirm import a,check,d
from .records import EVIDENCE,OUT,ROOT,digest

HOOK='reve/lab/gain_hook.hpp'
INPUTS=[*test.INPUTS,test.__file__,HOOK,EVIDENCE/'adjacent_held.json',__file__]
IDS=range(5260,5264)


def compile_plant():
    # The sidecar generator checks every string it reuses. Add a single
    # plant hook before the code becomes available to either controller.
    _,base=d.sc.library()
    folder=OUT/'gain'
    folder.mkdir(exist_ok=True)
    for name in base['source']:
        p=OUT/'sidecar'/name
        check(base['source'][name]==digest(p),'instrument mismatch')
        text=p.read_text()
        if name=='instrument.hpp':
            call='evidence::port.take(i,seq,c.front.block[i%3][seq].adc);'
            check(text.count(call)==1,'injection point')
            text='#include "../../lab/gain_hook.hpp"\n'+text.replace(call,call+
            '\n            gain_event::inject(i,seq,c.front.block[i%3][seq].adc);')
        (folder/name).write_text(text)
    prog,info=d.sc.build('gain',[folder/'slots.cpp'],shared=True)
    return prog,dict(**info,base=base,source={k:digest(folder/k) for k in base['source']})


@dataclass(frozen=True)
class Fault:
    name:str
    to:float=1.
    duration:int=1
    command:float=1.
    paths:int=3
    sweep:bool=False


PLANS=[
    Fault('transparent'),Fault('step'),Fault('short_L'),Fault('low_L'),Fault('noise'),
    Fault('weak_flux'),Fault('abrupt',.5,sweep=True),Fault('dim',.5,command=.10,sweep=True),
    Fault('single',.5,paths=1),Fault('open',0.),Fault('four_samples',.5,4),
    Fault('one_period',.5,25),Fault('one_ms',.5,1500),Fault('five_ms',.5,7500),
    Fault('ten_percent',.90),Fault('gain',1.4,1500),Fault('small_loss',.90,7500),
    Fault('both_still',.5,1500),Fault('both_slow',.5,1500,.1),Fault('raised',1.2),
]


def pattern(frames,at,event):
    q=np.arange(frames*75,dtype=float)
    return 1.+(event.to-1.)*np.clip((q-at+1.)/event.duration,0.,1.)


def stream(tool,inject,lot,i,k,sweep_all):
    j=list(d.c.DUTY).index(k)
    reader=d.c.s.USERS[(i+j)%4]
    fit=d.c.s.setup(tool.sensor,k,reader,lot,i)
    r=d.c.p.rng(lot,i,'mechanics',5012+j)
    initial,phase=r.uniform(0.,np.pi*2.,2)
    for index,fault in enumerate(PLANS):
        event='-' if fault.to==1. else 'scale'
        name=fault.name
        n=420
        at=193
        stage='SGI'[(i+j+index)%3]
        h=d.t.power(stage,lot,i)
        case={'both_still':'rest','both_slow':'creep','short_L':'reverse','noise':'vibrate'}.get(
                    name,'positive')
        b=d.c.Spec(motor=k,n=n,reader=reader,case=case,command=fault.command*d.c.DUTY[k][3],
                         initial=initial,phase=phase)
        if name=='weak_flux':b=replace(b,Rgain=1.32,power=.89)
        if name=='low_L':b=replace(b,Lgain=.52)
        if name=='short_L':b=replace(b,Lgain=.66)
        if name=='noise':b=replace(b,white=2.5)
        cmd=d.c.request(b)
        if name=='step':cmd[at:at+110,0]*=.10
        x=d.c.prepare(tool.sensor,lot,i,b,fit)
        samples=range(25) if sweep_all and fault.sweep else [(i+j+index)%25]
        for offset in samples:
            origin=at*75+offset
            trace=pattern(n,origin,fault)
            inject(trace.ctypes.data,len(trace),fault.paths)
            row=tool.run(x,h,'separate',cmd)
            inject(None,0,0)
            p=d.pos.sense(x,row.length())
            sig=d.signals(row,p)
            # k = 3 * at has already been issued when its first sample
            # changes. No effect on the plant is possible before k + 1.
            start=origin//25+1
            log=d.grade(row,name,event,start,p,stage,cmd)
            trial=d.Trial(name,event,start,sig,log,row)
            for v in test.evaluate(trial,'changed' if event=='-' else 'injection'):
                v.update(offset=offset,scale=fault.to,channels=fault.paths,duration=fault.duration,
                         from_sample_us=(v['lag']*25+25-offset-.5)*2./3. if v['lag']>=0 else '')
                yield v


def run(record=False,workers=1,demo=False):
    check(1<=workers<=4,'worker budget')
    program,base=compile_plant()
    lib,info=d.sc.wire.library()
    tool=d.sc.Instrument(program,d.sc.wire.connect(lib))
    fn=ct.CDLL(str(program)).pattern
    fn.argtypes=[ct.c_void_p,ct.c_uint,ct.c_uint]
    fn.restype=None
    ids=IDS if not demo else [5055]
    lot='development' if demo else 'confirmation'
    def job(item):return list(stream(tool,fn,lot,*item,not demo))
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for j,group in enumerate(pool.map(job,product(ids,d.c.DUTY))):
            rows+=group
            if j%8==7:print('batches',j+1,len(rows),flush=True)
    if demo:return
    check(len(rows)==len(a.PROFILES)*len(ids)*8*(len(PLANS)+48),'gain sweep length')
    config=dict(ids=list(ids),lot=lot,compiler=base,encoder=info)
    test.collect('gain_held',rows,config,INPUTS,record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--demo',action='store_true')
    run(**vars(ap.parse_args()))
