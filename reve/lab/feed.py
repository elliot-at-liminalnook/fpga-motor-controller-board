"""Run powered motion with energy-conserving supply, then withdraw onto separate terminals."""
from dataclasses import dataclass,replace,astuple
import ctypes as ct
import numpy as np
from . import overrun as a
from .overrun import OUT,ROOT,build,receipt,digest,check,p,h,post,T,DT,EVIDENCE

HEADER='reve/lab/feed.hpp'
SOURCE='reve/reference/branch.tsv'
INPUTS=[*a.INPUTS,a.__file__,HEADER,SOURCE,'docs/rev-e/BRANCH-TEST.md',
           EVIDENCE/'branch-sources.json',__file__]
METER='''elapsed cap terminal amp minimum maximum draw reverse peak exposure
   input wire resist stored coil active control breakage error trigger when reason
   omega angle q u flux current_at_event voltage_at_event'''.split()
TRACE='''end cap terminal line source line2 ripple2 bridge2 low high
           forward reverse wave cells duration'''.split()
DETAIL='age source draw amp cap vbus phase alarm'.split()
BRANCH=CHECK=BASE=ENC=STOP=START=END=None
AT_EPOCH="""
            auto &path=feed::node;
            bench::Record a;
            try {a=experiment.next(v[0],v[1],v[2],v[3],v[4],path.read());}
            catch(const feed::Break &trip) {
                *failure=8000+trip.reason;
                path.m.reason=trip.reason;
                return i;
            }
            if(!experiment.fault)path.finish(i);
"""
INTERVAL="""
            double t0=start+now;
            if(!wire.hit && t0+1.e-15>=wire.c.start) {
                wire.interrupt(t0);
                if(wire.ceiling<=t0+1.e-15)throw feed::Break{int(wire.m.trigger)};
            }
            if(!wire.hit && start+until>wire.c.start+1.e-15)until=wire.c.start-start;
            if(start+until>wire.ceiling+1.e-15)until=wire.ceiling-start;
            int parts=int(wire.c.refine)*p.slices;
            if(wire.hit || wire.m.trigger)
                parts=std::max(parts,int(std::ceil((until-now)/wire.c.resolution-1.e-9)));
"""
ADVANCE="""
                Point endpoint=at(ref,base+now+width);
                wire.calculate(start+now,width,winding,mid,endpoint,mean,volts,stats,rail);
                pole.limit=p.clamp/rail;
"""


@dataclass(frozen=True)
class Wire:
    volts:float=42.
    after:float=8.          # source after event
    start:float=10.
    gap:int=0               # upstream connector opens
    L:float=.5e-6
    R:float=.02
    cap:float=600.e-6
    esr:float=.004
    aux:float=.12
    trip:float=50.
    high:float=47.
    low:float=40.
    latency:float=2.e-6
    permit:float=-1.
    refine:int=1
    resolution:float=50.e-9
    alarm:int=1


def library():
    src,prior=p.sc.d.generate(high=True,early=True)
    folder=OUT/'feed'
    folder.mkdir(exist_ok=True)
    files={}
    def save(name,text):
        path=folder/name
        path.write_text(text)
        files[name]=digest(path)
    for name,sha in prior.items():
        path=src.parent/name
        check(digest(path)==sha,'generated controller')
        code=path.read_text()
        if name=='terminal.hpp':
            code=a.changed(code,('namespace terminal {',
                '#include <cstring>\n#include "../../lab/feed.hpp"\nnamespace terminal {'),
                ('double base=carrier*slot,now=0.;',
                 'double base=carrier*slot,now=0.;auto &wire=feed::node;\n'
                 '        double start=carrier*wire.lines++;rail=wire.m.terminal;pole.limit=p.clamp/rail;'),
                ('int parts=p.slices;',INTERVAL),
                ('winding.step(width,mid,volts,stats);',ADVANCE))
        if name==src.name:code+='\n#include "bench.hpp"\n'
        save(name,code)
    save('bench.hpp',a.changed((ROOT/'reve/lab/push_axis.hpp').read_text(),
          ('"rotary.hpp"','"../../lab/rotary.hpp"'),
          ('auto a=experiment.next(v[0],v[1],v[2],v[3],v[4],v[5]);',AT_EPOCH)))
    _,instrument=build('feed',[folder/src.name],shared=True)
    _,_,bench=p.library()
    _,free=post.library()
    return dict(instrument=instrument,base=bench,free=free,original=prior,changed=files)


def connect():
    global BRANCH,BASE,ENC,STOP,START,END
    BASE=p.connect()
    ENC=p.sc.wire.connect()
    STOP=post.connect()
    so=OUT/'bin/feed.so'
    BRANCH=p.connect(so)
    driver=ct.CDLL(str(so))
    START,END=driver.feed_start,driver.feed_end
    i,f=ct.c_int,ct.c_void_p
    START.argtypes=[f,i,i,i,f,i,i,f]
    END.argtypes=[f,i]
    START.restype=END.restype=i


def prepare(lot,index,motor,gear,speed,**kwargs):
    base=p.Load(stage='G',motor=motor,gear=gear,velocity=speed,clean=motor=='H',
          factor_L=.55 if motor=='H' else 1.,span=80. if motor=='H' else 100.,plateau=.020)
    z=h.explicit(replace(base,**kwargs))
    x=p.configuration(ENC,lot,index,z)
    parts,matrix=p.command(z)
    matrix[:,3]*=8./gear
    return x,z,matrix,parts


def evaluate(wire,x,z,matrix,scope=0):
    params=np.array(astuple(wire),dtype='f8')
    check(np.isfinite(params).all() and wire.volts==z.bus and scope>=0 and
          0.<wire.resolution<=1.e-6 and 1<=wire.refine<=8 and
          wire.gap in (0,1) and wire.alarm in (0,1),'feed input')
    result=np.zeros(len(METER))
    tape=np.zeros((len(matrix),len(TRACE)))
    detail=np.zeros((scope,len(DETAIL)))
    check(START(params.ctypes.data,len(params),len(tape),len(TRACE),tape.ctypes.data,scope,
                   len(DETAIL),detail.ctypes.data)==0,'instrument')
    code,w=p.evaluate(BRANCH,x,z,matrix)
    cut=END(result.ctypes.data,len(result))
    n=len(w['peak'])
    log=dict(zip(TRACE,tape[:n].T,strict=True))
    score=dict(zip(METER,map(float,result),strict=True))
    trace=dict(zip(DETAIL,detail[:cut].T,strict=True))
    check(0<=cut<=scope and all(np.isfinite(v).all()for v in [detail,tape,result])and
          score['error']<2.e-8*(1.+abs(score['input'])),'feed energy')
    if n:
        check(np.max(abs(log['end']-np.arange(1,n+1)*DT))<1.e-10 and
              max(w['peak'])<=score['peak']+1.e-8,'motion not aligned')
        if not code:
            check(abs(score['active']-sum(w['net_W'])*DT)<2.e-8,'terminal match')
    return code,w,log,score,trace


def release(wire,x,z,matrix,w,m,dt=100.e-9,horizon=.002):
    n=len(w['peak'])
    check(n>0 and m['cap']>0. and m['elapsed']>=DT*n-1.e-10,'no state')
    params=a.params(x,z,matrix,w,n)
    params.update({k:m[k] for k in ('q','u','angle','omega')},bus=m['cap'])
    path=post.Circuit(Cdc=wire.cap,esr=wire.esr)
    data,trace=post.study(STOP,params,dt,horizon,path)
    check(abs(data['initial_J']-m['flux'])<1.e-9,'field at removal')
    return data


def demo():
    print(library()['instrument'],flush=True)
    connect()
    with p.j.extended():
        for which in [('H',8,24.),('M83',12,24.)]:
            x,z,cmd,parts=prepare('development',10000,*which)
            k,v=p.evaluate(BASE,x,z,cmd)
            reason,replay,*_=evaluate(Wire(L=0.),x,z,cmd)
            check(reason==k and all(np.array_equal(replay[j],v[j])for j in v),'baseline drift')
            for pos in ['none','push','brake']:
                gap=int(pos=='brake')
                t=parts[pos][0]*DT+.003004 if pos!='none' else 2.
                wire=Wire(start=t,gap=gap)
                code,w,tape,m,_=evaluate(wire,x,z,cmd,2000)
                print(which,pos,code,len(w['q']),m,flush=True)
                if code:print(release(wire,x,z,cmd,w,m),flush=True)


if __name__=='__main__':demo()
