"""Cross-check the previous rotor word against a slower joint measurement.

The additional position sample is drawn from the same simulated motion.
Compliance is a measurement perturbation only. Source tags and the second
copy of the request have an explicit common-cause bypass.
"""
import argparse
import csv
from dataclasses import dataclass,replace
from itertools import product
import math
import subprocess as sp
import numpy as np
from . import arm_capture as capture,native,sample_time as sample
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need
from .baseline import rounded,save,tab

bench,arm,trip=capture.bench,capture.arm,capture.trip
EXTRA=('m4/load_check.h','m4/witness.hpp')
LOG='words simulated_offset_mrad max_residual first_residual'.split()
COLUMNS=[m+'_'+k for m in arm.AXES for k in LOG]
LOADS=('ok','missing','frozen','flipped','branch','quarter')
STANDARD=364*7


@dataclass(frozen=True)
class Trial(capture.Case):
    control:str='change'
    gate:str='high'
    monitor:bool=True
    inspect:bool=True
    improved:bool=True
    shared:bool=False
    offset:float=0.
    play:float=0.
    stiffness:float=0.
    tolerance:int=STANDARD
    disturbance:str='ok'

    def motor(self,job):
        v=super().motor(job)
        if not self.improved:return v
        size,shift=sample.STUDY[sample.NEXT[job][0]]
        return replace(v,case=replace(v.case,n=size,shift=shift))

    def line(self):
        need(self.control=='change' and self.path=='full' and self.disturbance in LOADS and
             abs(self.offset)<=8. and 0.<=self.play<=.3 and
             (self.stiffness==0. or 4000.<=self.stiffness<=100000.) and
             0<self.tolerance<=8192 and int(self.tolerance)==self.tolerance,
             'Invalid load agreement experiment')
        # Use original stream validation before changing only the group
        # count, phase and pulse delay for these comparison trials.
        original=replace(self,improved=False)
        row=capture.Case.line(original).split()
        need(len(row)==169,'Changed measurement layout')
        for job,at in zip(reversed(arm.AXES),(96,26),strict=True):
            q=self.motor(job)
            base=original.motor(job).line().split()
            items=q.line().split()
            need(row[at]==items[0] and all(base[i]==items[i] for i in range(len(items)) if i not in (5,6)),
                 'Unexpected timing change')
            row[at+5:at+7]=items[5:7]
            if self.improved:row[at+20]=str(float(items[20])+sample.NEXT[job][1]/.168)
            chosen=self.event_motor==job
            more=[int(self.inspect),self.tolerance,int(self.shared),self.offset*.001 if chosen else 0.,
                  math.radians(self.play) if chosen else 0.,self.stiffness if chosen else 0.,
                  self.disturbance if chosen else 'ok']
            row[at+70:at+70]=map(str,more)
        return ' '.join(row)+'\n'


def patch(wd):
    bench.patch(wd,'step.c',
        ('#include "carry.h"','#include "carry.h"\n#include "load_check.h"'),
        ('} Settings;','    unsigned review,ratio,tolerance;\n} Settings;'),
        ('} Measurements;','    unsigned load,start,source; int wanted;\n} Measurements;'),
        ('} History;','    unsigned slot;\n} History;'),
        ('    h->previous=in->sequence;', '''    h->previous=in->sequence;
    if(s->review) {
        unsigned last=h->positions[(h->observed+3u)&3u];
        h->fault|=cross_check(in->sequence,in->source,in->wanted,in->request_uA,h->slot,
            last,in->load,in->start,s->ratio,s->tolerance);
        h->slot=h->slot==9u?0u:h->slot+1u;
        if(h->fault) {out->stop=h->fault;return;}
    }'''))
    bench.patch(wd,'execute.hpp',
        ('sizeof(Settings)==8264 && sizeof(Measurements)==228','sizeof(Settings)==8276 && sizeof(Measurements)==244'),
        ('sizeof(History)==60','sizeof(History)==64'))
    bench.patch(wd,'arm_trial.cpp',
        ('#include "limb_capture.hpp"','#include "limb_capture.hpp"\n#include "witness.hpp"'),
        ('    LimbCapture stream;','    LimbCapture stream;\n    Witness observer;'),
        ('        stream.setup(c,cpu);','        stream.setup(c,cpu);\n        observer.setup(c,cpu);'),
        ('        stream.begin(c,frame);','        stream.begin(c,frame);\n        observer.begin(c,frame);'),
        ('        auto& previous=memory[in.sequence%2];',
         '''        observer.publish(rig,in.request_uA);
        auto& previous=memory[in.sequence%2];'''),
        ('            std::memcpy(in.raw,previous.raw,sizeof(in.raw));',
         '''            std::memcpy(in.raw,previous.raw,sizeof(in.raw));
            if(!observer.shared)in.source=previous.source;'''),
        ('        if(rig.broken && rig.test=="writer")in.request_uA=-in.request_uA;',
         '''        if(rig.broken && rig.test=="writer") {
            in.request_uA=-in.request_uA;
            if(observer.shared)in.wanted=in.request_uA;
        }'''),
        ('        stream.finish(c,cost);','        stream.finish(c,cost);\n        observer.finish(c,data);'),
        ('    std::ofstream adc("senses.log");','''    std::ofstream reads("load.log");
    reads<<std::setprecision(17);
    std::ofstream adc("senses.log");'''),
        ('        arm.h.stream.record(adc);','''        reads<<label;
        arm.h.observer.emit(reads);
        arm.e.observer.emit(reads);
        reads<<"\\n";
        arm.h.stream.record(adc);'''))


def fixture(adapt=None,extra=()):
    def change(wd):
        patch(wd)
        if adapt:adapt(wd)
    return capture.fixture('change',change,(*EXTRA,*extra))


def packet(wd,tool,batch):
    results,entry=capture.packet(wd,tool,batch)
    observations,entry['load']=bench.extras(wd,'load.log',COLUMNS,batch)
    return [(*row,obs) for row,obs in zip(results,observations,strict=True)],entry


def score(t,data,veto,stream,obs):
    # Validate time and shutdown against a separate copy of each sampled
    # input. The processor checks the angle seen one update in the past.
    a=arm.score(t,data)
    need(abs(a['H_peak_A']-veto['peak'])<1.e-5,'Different winding maximum')
    for job in arm.AXES:
        m=job+'_'
        c=t.motor(job).case
        need(stream[m+'samples']==3*c.n*t.frames and stream[m+'last']==8400-4200//c.n-c.shift and
             stream[m+'total']==t.frames==sum(stream[m+k] for k in ('wait','ok','slow','failures')) and
             (stream[m+'late']<0)==(stream[m+'spare']>=0) and
             0<=obs[m+'words']<=math.ceil(t.frames/10.) and
             (obs[m+'first_residual']<0)==(obs[m+'max_residual']<=t.tolerance),'Observation count')
        if t.inspect and obs[m+'first_residual']>=0:
            need(a[m+'stop']==obs[m+'first_residual'] and a[m+'flags']!=0,'No position veto')
        if a[m+'flags']&512:
            need(t.inspect and obs[m+'first_residual']==a[m+'stop'],'Wrong disagreement')
        if stream[m+'late']>=0 and t.monitor:
            need(0<=a[m+'trip']<=stream[m+'late'],'Missing timer inhibit')
    return rounded(dict(case=t.label,extra=t.disturbance,side=t.event_motor,controller=int(t.inspect),
        timing=int(t.improved),common=int(t.shared),offset_mrad=t.offset,play_deg=t.play,
        stiffness_Nm_rad=t.stiffness,threshold=t.tolerance,stall=t.stall,deadline=int(t.monitor),
        **{k:v for k,v in a.items() if k!='case'},**obs,**stream))

def fault(t,job,event):
    return replace(t,event_motor=job,**{'shoulder' if job=='H' else 'elbow':event})


def trials():
    basis=Trial('base')
    yield replace(basis,label='old',improved=False,inspect=False,monitor=False)
    yield replace(basis,label='old_checked',improved=False,monitor=False)
    yield replace(basis,label='old_capped',improved=False)
    yield replace(basis,label='timing',inspect=False)
    yield basis
    yield replace(basis,label='future',law=1)
    yield replace(basis,label='fast',travel=1360,limit=60.,gate='first')
    yield replace(basis,label='coast',shoulder='disable',after=500)
    yield replace(basis,label='touch',barrier=25000.)
    for n in (400,480,630,960,1320,1930):
        for check in (False,True):
            yield Trial(f'reverse{int(check)}_{n}',shoulder='backward',fault=n,after=1600,inspect=check)
    for job in arm.AXES:
        for event in ('writer','lag','common','freeze','invert'):
            t=fault(Trial(f'{job}_{event}',after=500),job,event)
            yield t
            if event in ('writer','lag'):
                yield replace(t,label=t.label+'_shared',shared=True)
        for effect in LOADS[1:]:
            yield Trial(job+'_'+effect,event_motor=job,disturbance=effect,after=500)
        yield fault(Trial(job+'_double_flip',disturbance='flipped',fault=400,after=1600),job,'backward')
        for clocks in (64,256,480,640):
            yield Trial(job+'_stall'+str(clocks),stall=clocks,event_motor=job,after=240)
        for mm in (2.5,3.,4.,4.5):
            yield Trial(job+'_drift'+str(mm),offset=mm,event_motor=job,after=500)
        for speed,(gap,spring) in product((1940,1360),((0.,12000),(.05,22000),
                                 (.15,22000),(.15,12000),(.15,5000))):
            tag=f'{job}_motion{speed}_{int(gap*100)}_{spring}'
            yield Trial(tag,event_motor=job,travel=speed,play=gap,stiffness=spring,
                        limit=40. if speed==1940 else 60.,gate='first')
    for limit in (1400,STANDARD,4000):
        for j,kind in enumerate(('freeze','backward')):
            yield Trial(f'early{j}_{limit}',shoulder=kind,fault=400,after=1600,tolerance=limit)
    yield replace(basis,label='refined',steps=2)
    yield Trial('inductive',coupling_nH=.4,after=500)
    yield Trial('loss_start',disturbance='missing',fault=400,after=500)


def analytic():
    inputs=[HERE/'m4/load_check.h']
    p,info=native.compile_native('load_check',HERE/'test/load_check.cpp',inputs)
    info['result']=sp.check_output([str(p)],text=True).strip()
    need(info['result']=='2621440 circular comparisons, timestamp wrap, range and simultaneous faults',
         'Load check boundaries')
    return info


def check(rows):
    d={r['case']:r for r in rows}
    need(len(d)==len(rows) and list(d)==[t.label for t in trials()],'Input coverage')
    with (EVIDENCE/'arm-capture-results.csv').open() as f:base=next(r for r in csv.DictReader(f) if r['case']=='change_base')
    need(all(d['old'][k]==float(base[k]) for k in ('H_peak_A','arm_peak_A','H_stop','arm_stop',
         'arm_first_long','tip_peak_mm','tip_rms_mm','net_J','H_held','arm_held')),'Changed baseline')
    for r in ('timing','base','future','fast','refined'):
        need(d[r]['H_stop']==d[r]['arm_stop']==-1,'Unplanned shutdown in '+r)
    for job,event in product(arm.AXES,('writer','lag','missing','quarter')):
        r=d[job+'_'+event]
        expected={'writer':2048,'lag':4096,'missing':1024,'quarter':512}[event]
        need(r[job+'_flags']==expected and r[job+'_stop']==960+(event in ('missing','quarter')),
             'Lost independent check for '+event)


VIEW=('old','base','future','fast','reverse0_400','reverse1_400','H_double_flip',
      'H_writer','H_writer_shared','H_lag_shared','H_common','touch')


def verify(record=False):
    cases=list(trials())
    info=dict(test=analytic(),inputs={k:digest(HERE/k) for k in ('arm_witness.py','sample_time.py',
        'arm_capture.py','arm_trip.py','arm_trial.py','arm_bench.py','evidence/arm-capture-results.csv',
        'evidence/sample-time.json')},files={},packets=[])
    notes,series=[],[]
    with fixture() as (wd,tool,build):
        info['build']=build
        for j in range(0,len(cases),2):
            batch=cases[j:j+2]
            results,entry=packet(wd,tool,batch)
            info['packets'].append(entry)
            for t,all_data in zip(batch,results,strict=True):
                r=score(t,*all_data)
                if t.label in VIEW:series.extend(arm.samples(t,all_data[0]))
                notes.append(r)
                print(t.label,*(r[k] for k in ('H_stop','arm_stop','H_flags','arm_flags',
                    'H_spare','arm_spare','tip_peak_mm')),flush=True)
    check(notes)
    need({row['case'] for row in series}==set(VIEW),'Missing selected trace')
    for suffix,table in (('results',notes),('samples',series)):
        data=tab(table)
        info['files'][suffix]=dict(rows=len(table),sha256=data_hash(data.encode()))
        save(EVIDENCE/f'arm-witness-{suffix}.csv',data,record)
    info.update(count=len(cases),calls=sum(4*t.frames for t in cases))
    save(EVIDENCE/'arm-witness.json',canonical(info),record)
    print(info['count'],'coupled runs,',info['calls'],'emulated updates')


if __name__=='__main__':
    flags=argparse.ArgumentParser(description=__doc__)
    flags.add_argument('--record',action='store_true')
    verify(**vars(flags.parse_args()))
