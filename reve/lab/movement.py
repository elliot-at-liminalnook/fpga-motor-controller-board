"""Recognition of unseen counter failures using a voltage-derived increment."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass,replace
from itertools import product
import argparse
import ctypes as ct
import json

import numpy as np
from . import wheel_closed as v
from .wheel_closed import h,b,d,check,sc,EVIDENCE,receipt
from .records import ROOT,digest,OUT

SUPPORT='reve/lab/rolling.cpp'
CODE='reve/controller/rolling.h'
INPUTS=[*v.INPUTS,v.__file__,__file__,SUPPORT,CODE,
        'docs/rev-e/MOVEMENT-TEST.md',EVIDENCE/'wheel_counters.json']
CAUGHT=0x2000008
PLOTS=('true_rad','reported_rad','count','emf_rad_tick','word','torque_Nm','command_A','read_A')
SELECT=range(8490,8498)
CONFIRM=range(8510,8526)
BARRIER=(.050,.070,.100,.140,.200,.280)
TICK=(.00015,.00025,.0004,.0006,.0008,.0012,.0016)
SLOPE=(0.,.0001,.00025)


class Mode(ct.Structure):
    _fields_=[('boundary',ct.c_float),('offset',ct.c_float),('load',ct.c_float),('clear',ct.c_int)]


@dataclass(frozen=True)
class Effort:
    edge:float
    allowance:float
    slope:float
    reset:int

    def packed(self):return Mode(*vars(self).values())

    @property
    def code(self):
        return 'r%d_%d_%d_%d'%(self.reset,round(1e3*self.edge),
                            round(1.e6*self.allowance),round(1.e6*self.slope))


@dataclass(frozen=True)
class World:
    name:str
    fault:str='clean'
    onset:int=h.EVENT
    warm:float=1.
    load:float=20.
    stage:str='I'
    speed:float=1.
    parked:float=0.


def scenes(later):
    for fault in ('clean','both'):
        for name,warm,load,stage in [('base',1.,20.,'I'),('hot',1.24,20.,'I'),
                              ('switch',1.,20.,'S'),('bump',1.,40.,'I')]:
            yield World(name,fault,warm=warm,load=load,stage=stage)
    if later:
        yield World('count','count')
        yield World('hall','hall')
        yield World('cooled','both',warm=.82)
        yield World('cooled',warm=.82)
        yield World('late','both',onset=13500)
        yield World('early','both',onset=700)
        yield World('slow','both',onset=2400)
        yield World('shared','both',speed=0.)
        for case in (1.,1.28):yield World('locked',warm=case,parked=2.7)


def profiles():
    return [Effort(*x) for x in product(BARRIER,TICK,SLOPE,(0,1))]


def library():
    src,flags=h.generate(name='coupled_counter')
    name='rolling'
    folder=src.parent
    def inject(srcfile,edits,out):
        text=srcfile.read_text()
        for a,b in edits:
            check(text.count(a)==1,('expected injection',a))
            text=text.replace(a,b)
        out.write_text(text)
        flags[out.name]=digest(out)
    # Instrument the existing fixture without changing its source.
    # A separate case fixes the mechanical shaft to test an erroneous
    # veto under real static torque. It receives no balancing score.
    inject(folder/'rotary.hpp',[
         ('pulse->plan.p.cycle.tracker.phi=s.decoded.align;', '''
            if(watch_wheel::room.denied()){
                fault=0x02000000u+watch_wheel::room.history.reason;return report;
            }
            pulse->plan.p.cycle.tracker.phi=s.decoded.align;'''),
         ('contactless::probe->keep(servo,reference,report,*pulse);','''
            contactless::probe->keep(servo,reference,report,*pulse);
            auto& tap=*contactless::probe;
            auto& check_signal=watch_wheel::room;
            auto& emitted=pulse->state.h.observer.history[0];
            double scale_emf=servo>=check_signal.onset ? check_signal.loss : 1.;
            double actual_signal=double(emitted)*scale_emf;
            tap.trace[servo*contactless::length+16]=actual_signal;
            check_signal.observe(servo,tap.tune.encoder_sign,tap.prior_count,
                                float(actual_signal),float(report.read_q));''')],
         folder/'rolling_axis.hpp')
    main=folder/(name+'.cpp')
    inject(src,[('#include "track.h"','#include "track.h"\n#include "../../lab/rolling.cpp"'),
             ('#include "rotary.hpp"','#include "rolling_axis.hpp"'),
             ('auto measured=test.next(position,','''if(watch_wheel::room.static_A){
            next_speed=0.;accel=0.;position=0.;
            request=test.servo>=200?watch_wheel::room.static_A:0.;
        }
        auto measured=test.next(position,'''),
             ('fixture.tune=*learned;','fixture.in.onset=watch_wheel::room.onset;fixture.tune=*learned;')],
           main)
    lib,meta=h.build(name,[main],shared=True)
    encoder,wire=sc.wire.library()
    return (connect(lib),sc.wire.connect(encoder)),dict(program=meta,wire=wire,sources=flags)


def connect(lib=None):
    path=lib or OUT/'bin/rolling.so'
    native=ct.CDLL(str(path))
    task=h.connect(path)
    prepare=native.rolling_start
    prepare.argtypes=[ct.POINTER(Mode),ct.c_double,ct.c_double,ct.c_double]
    prepare.restype=None
    select=native.rolling_scores
    select.argtypes=[ct.POINTER(Mode),ct.c_int,ct.c_int,b.F64,ct.c_int,
                     np.ctypeslib.ndpointer(dtype='i4',flags=('C_CONTIGUOUS','ALIGNED'))]
    select.restype=ct.c_int
    return task,prepare,select


def observed(select,z,sign,items):
    signals=np.ascontiguousarray(np.column_stack([z[k] for k in ('count','emf_rad_tick','read_A')]))
    controls=(Mode*len(items))(*(x.packed() for x in items))
    result=np.empty(len(items),dtype='i4')
    check(select(controls,len(items),sign,signals,len(signals),result)==0,'input failure')
    return result


def options(index,lot,tools,controls,laws,later):
    (fn,prepare,select),read=tools
    m=b.sample(lot,index)
    noise=b.noise(lot,index)
    _,base=h.prepare(read,lot,index,m)
    sign=base[2].trained.encoder_sign
    results=[];traces=[]
    for name,law in laws.items():
        for w in scenes(later):
            if w.parked and name=='gyro':continue
            if later and index>=8518 and name=='gyro':continue
            fixture=(replace(base[0],b=replace(base[0].b,Rgain=base[0].b.Rgain*w.warm)),*base[1:])
            s=replace(m,push=w.load)
            def run(mode):
                prepare(ct.byref(mode) if mode is not None else None,w.parked,w.onset,w.speed)
                return h.run(fn,fixture,s,law,noise,'refine',w.fault,w.stage)
            q,t,z=run(None)
            n=int(t['n'])
            check(n>=200,'early drive error')
            slots=np.arange(n)
            phase=abs(h.hr.sectors.difference(z['reported_rad'],z['true_rad']))
            error=(phase>np.pi*.5)&(slots>=w.onset)
            danger=int(np.argmax(error)) if np.any(error) else -1
            torque=(abs(z['torque_Nm'])>.10)&(z['command_A']*z['torque_Nm']<0.)&(abs(z['command_A'])>1.)
            rotation=(np.max(abs(z['mechanical_rad'][w.onset:] - z['mechanical_rad'][w.onset-1]))
                      if n>w.onset else 0.)
            tag=dict(index=index,control=name,scenario=w.name,stage=w.stage,warm=w.warm,
                 fault=w.fault,onset=w.onset,parked=w.parked,emf_factor=w.speed,
                 angle_tick=danger,primary_flag=int(t['fault']),initial_ticks=n,
                 movement_deg=rotation/h.RAD,worst_deg=max(phase)/h.RAD,
                 opposite=int(sum(torque&error)))
            when=observed(select,z,sign,controls)
            post={}
            if later:
                check(len(controls)==1,'prospective implementation')
                now,end,z1=run(controls[0].packed())
                size=int(end['n']); at=int(when[0])
                check(size==(min(n,at) if at>=0 else n),'feedthrough')
                check(all(np.array_equal(z1[k],z[k][:size]) for k in h.TRACE),'prefix mismatch')
                check((int(end['fault'])==CAUGHT)==(at>=0 and at<n),
                      ('unexpected diagnostic',w,end['fault'],at,n))
                # Use physical reversal and lost motion separately.
                post=dict(applied=size,latched=int(end['fault']),exposed=int(n>w.onset),
                             remaining=int(sum(error[:size]&torque[:size])),
                             result=b.score(m,now,{})['outcome'] if not w.parked else 'fixed',
                             final_deg=float(abs(now['theta'][-1])/h.RAD) if not w.parked else '')
                if index<8512 and name=='tuned':
                    for j in range(0,n,60):
                        traces.append(dict(index=index,scenario=w.name,fault=w.fault,warm=w.warm,tick=j,
                                           **{k:round(z[k][j],10) for k in PLOTS}))
            for setting,point in zip(controls,when,strict=True):
                at=int(point)
                harmful=danger>=0
                active=(at>=0 and at<n)
                nuisance=active and (at<=w.onset or w.fault=='clean')
                missed=harmful and (not active or at>danger or at<=w.onset)
                failed=(w.fault!='clean' and rotation>2*h.RAD and
                          (not active or at<=w.onset) and not t['fault'])
                results.append(dict(**tag,method=setting.code,stop=at,
                      latency_ms=(at-w.onset)*.05 if active and not nuisance else '',
                      dangerous=int(harmful),early=int(nuisance),uncaught=int(missed),
                      absent=int(failed),**post))
    print(index,len(results),flush=True)
    return results,traces

def reduce(group):
    times=[r['latency_ms'] for r in group if r['latency_ms']!='']
    def add(k):return sum(x[k] for x in group)
    return dict(trials=len(group),early=add('early'),risks=add('dangerous'),
             late=add('uncaught'),missed=add('absent'),alarms=len(times),
             worst_ms=max(times,default=0.),total_ms=round(sum(times),6))


def ranked(data,items):
    group={x.code:[] for x in items}
    for r in data:group[r['method']].append(r)
    rows=[dict(method=x.code,**vars(x),**reduce(group[x.code])) for x in items]
    return sorted(rows,key=lambda v:(v['early'],v['late'],v['missed'],v['worst_ms'],
               v['total_ms'],v['slope']!=0.,v['reset']!=0,v['method']))


def sweep(phase,record=False,workers=1):
    check(1<=workers<=4,'worker count')
    family='wheel_check_'+phase
    later=phase=='confirmation'
    files=INPUTS.copy()
    items=profiles()
    if later:
        saved=EVIDENCE/'wheel_check_selection.json'
        winner=json.loads(saved.read_text())['results']['proposal']
        items=[x for x in items if x.code==winner]
        check(len(items)==1,'unchanged formula')
        files.append(saved)
    tools,meta=library()
    laws={a:x for a,x in v.laws().items() if a!='height'}
    indices=CONFIRM if later else SELECT
    with ThreadPoolExecutor(workers) as pool:
        results=list(pool.map(lambda i:options(i,phase,tools,items,laws,later),indices))
    values=sum((r for r,_ in results),[])
    traces=sum((u for _,u in results),[])
    rank=ranked(values,items)
    save=[('cases',values,True),('ranking',rank,False)]
    if later:
        summary=[dict(**tag,**reduce(batch)) for tag,batch in
                 b.cc.group(values,['control','scenario','fault','warm'])]
        save.extend([('signals',traces,True),('groups',summary,False)])
    print(rank[0])
    output=b.cc.write(family,save,record)
    receipt(family,files,dict(build=meta,proposal=rank[0]['method'],attempts=len(values),
       variants=len(items)),record,output)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('phase',choices=('selection','confirmation'))
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    sweep(**vars(cli.parse_args()))
