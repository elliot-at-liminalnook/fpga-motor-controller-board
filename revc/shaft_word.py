"""Keep mechanical angle information until after the joint check."""
import argparse
from dataclasses import dataclass,replace
from itertools import product
import csv
import math
import subprocess as sp
from . import arm_witness as w,native
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need
from .baseline import rounded,save,tab

bench=w.bench
EXTRA=('m4/shaft_check.h',)
EFFECTS=('clean','shaft','turn','decode','at_start','pitch_start','count','single')


@dataclass(frozen=True)
class Case(w.Trial):
    keep:int=2
    sensor:str='clean'
    delivered:bool=True

    def line(self):
        need(self.keep in (0,1,2) and self.sensor in EFFECTS and self.inspect,
             'Shaft comparison conditions')
        values=super().line().split()
        need(len(values)==183 and values[103]==self.motor('arm').name,'Shaft stimulus offsets')
        for job,where in (('arm',180),('H',103)):
            values[where:where]=[str(self.keep),self.sensor if job==self.event_motor else 'clean',
                                 str(int(self.delivered))]
        return ' '.join(values)+'\n'


def patch(wd):
    bench.patch(wd,'step.c',('#include "load_check.h"','#include "load_check.h"\n#include "shaft_check.h"'),
        ('} Settings;','    unsigned keep;\n} Settings;'),
        ('} Measurements;','    unsigned rotor;\n} Measurements;'),
        ('} History;','    ShaftHistory shaft;\n} History;'),
        ('        h->slot=h->slot==9u?0u:h->slot+1u;',
         '''        h->fault|=shaft_check(&h->shaft,s->keep,h->slot,in->rotor,in->angle,
                              in->load,s->ratio,s->tolerance);
        h->slot=h->slot==9u?0u:h->slot+1u;'''))
    bench.patch(wd,'execute.hpp',
        ('sizeof(Settings)==8276 && sizeof(Measurements)==244','sizeof(Settings)==8280 && sizeof(Measurements)==248'),
        ('sizeof(History)==64','sizeof(History)==76'))
    bench.patch(wd,'witness.hpp',('    std::string disturbance;', '''    std::string disturbance,sensor;
    bool delivered=false;'''),
        ('        s.ratio=unsigned(c.motor.p.gear);','''        require(bool(std::cin>>s.keep>>sensor>>delivered) && s.keep<=2,"shaft input");
        s.ratio=unsigned(c.motor.p.gear);'''),
        ('        double point=c.motor.joint.q+extra;', '''        double point=c.motor.joint.q+extra;
        if(sensor=="pitch_start")point+=tau/(7u*c.ctrl.cfg.ratio);
        if((c.broken && sensor=="shaft") || sensor=="at_start")point+=tau/c.ctrl.cfg.ratio;
        if(c.broken && sensor=="turn")point+=tau;'''))
    bench.patch(wd,'arm_trial.cpp',
        ('        observer.publish(rig,in.request_uA);','''        observer.publish(rig,in.request_uA);
        in.rotor=stream.input.reader.tracker.last_count;
        if(rig.broken && observer.sensor=="count")in.rotor^=64;
        if(rig.broken && observer.sensor=="decode")in.angle^=16;
        if(rig.broken && observer.sensor=="single" && rig.ctrl.seq%10u==4u)in.angle^=16;'''),
        ('            in.angle=(0u-in.angle)&65535u;', '''            in.angle=(0u-in.angle)&65535u;
            in.rotor=(0u-in.rotor)&4095u;'''),
        ('        friction::update(servo,count,aim,width,g.efficiency);',
         '''        // The word requested at this 2 kHz instant has not arrived.
        // Use only the previous delivered word, as a real task could.
        if(observer.delivered && c.ctrl.seq)count=uint16_t(observer.load);
        friction::update(servo,count,aim,width,g.efficiency);'''))


def fixture():return w.fixture(patch,EXTRA)


def trials():
    for m in (0,1,2):
        yield Case(f'history{m}',keep=m,delivered=False)
        for label,change in (('fresh',{}),('forecast',dict(law=1)),('quick',dict(travel=1360,limit=60.))):
            yield Case(label+str(m),keep=m,**change)
        for job in w.arm.AXES:
            p=Case(job+str(m),keep=m,event_motor=job,after=500)
            for fault in EFFECTS[1:]:
                yield replace(p,label=p.label+'_'+fault,sensor=fault)
            for fault in ('branch','quarter','frozen','missing'):
                yield replace(p,label=p.label+'_'+fault,disturbance=fault)
            yield w.fault(replace(p,label=p.label+'_shared',fault=400,after=1600,disturbance='flipped'),
                          job,'backward')
    for name in ('lag','writer','freeze','backward'):
        yield Case(name,shoulder=name,fault=400 if name=='backward' else 960,
                   after=1600 if name=='backward' else 500)
    for job,d in product(w.arm.AXES,(64,256,480)):
        yield Case(job+'cost'+str(d),stall=d,event_motor=job,after=300)
    for speed,gap in product((1940,1360),(.05,.15)):
        yield Case(f'deflect{speed}_{int(gap*100)}',play=gap,stiffness=22000.,
                   travel=speed,limit=60. if speed==1360 else 40.)


def test_guard():
    exe,meta=native.compile_native('shaft_check',HERE/'test/shaft_check.cpp',[HERE/k for k in EXTRA])
    meta['result']=sp.check_output([str(exe)],text=True).strip()
    need(meta['result']=='655360 shaft pairs, 4096 mappings and four jump boundaries','Shaft test')
    return meta


def score(t,*result):
    d=w.score(t,*result)
    return dict(**d,keep=t.keep,fault_type=t.sensor,use_previous=int(t.delivered))


def check(rows):
    d={r['case']:r for r in rows}
    need(len(rows)==len(d) and list(d)==[t.label for t in trials()],'Shaft comparison coverage')
    with (EVIDENCE/'arm-witness-results.csv').open() as fi:old=next(r for r in csv.DictReader(fi) if r['case']=='base')
    for k in ('H_stop','arm_stop','H_peak_A','arm_peak_A','tip_peak_mm','net_J'):
        need(d['history0'][k]==float(old[k]),'Mechanical bypass differs')
    for job in w.arm.AXES:
        ref=job+'2_'
        for fault,mask in (('decode',16384),('count',16384),('single',16384),
                           ('branch',32768),('pitch_start',32768),('shaft',65536)):
            need(d[ref+fault][job+'_flags']&mask,'Undetected position record '+job+' '+fault)
        need(d[job+'0_branch'][job+'_stop']==-1 and d[job+'1_shaft'][job+'_stop']==-1,
             'Lost the original angle ambiguity')


def verify(record=False):
    suite=list(trials())
    rows=[]
    notes=dict(tests=test_guard(),packets=[],inputs={k:digest(HERE/k) for k in ('shaft_word.py',
       'arm_witness.py','arm_capture.py','arm_bench.py','evidence/arm-witness-results.csv')})
    with fixture() as (wd,tool,build):
        notes['build']=build
        for i in range(0,len(suite),4):
            batch=suite[i:i+4]
            signals,entry=w.packet(wd,tool,batch)
            notes['packets'].append(entry)
            for item,values in zip(batch,signals,strict=True):
                r=score(item,*values)
                rows.append(r)
                print(item.label,*(r[k] for k in ('H_stop','arm_stop','H_flags','arm_flags',
                      'H_spare','arm_spare','tip_peak_mm')),flush=True)
    check(rows)
    txt=tab(rows)
    notes.update(cases=len(rows),calls=sum(4*t.frames for t in suite),sha256=data_hash(txt.encode()))
    save(EVIDENCE/'shaft-word.csv',txt,record)
    save(EVIDENCE/'shaft-word.json',canonical(notes),record)
    print(notes['cases'],'shaft cases',notes['calls'],'emulated functions')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(**vars(p.parse_args()))
