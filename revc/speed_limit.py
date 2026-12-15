"""Find where a driven joint loses current authority, even with a zero request.

Leave pulse width limits intact. The speed fixture supplies or absorbs any
mechanical work. The external power rail can also absorb all returned energy.
"""
import argparse
from contextlib import contextmanager
from dataclasses import dataclass,replace
from itertools import product
import math
import subprocess as sp
import numpy as np
from . import sample_time as s,native
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need
from .baseline import rounded,save,tab

link,dc,bench=s.link,s.dc,s.bench
AUDIT='index requested duty_counter speed volts energy shaft losses field'.split()
EXTRA=('m4/authority.h',)
POLICIES=('control','first','four','memory')
START=27
DT=.00005
VIEW=('fixed_24_control','fixed_24_four','fixed_30_four','step_24_control','step_24_four',
      'step_24_late','work_12_60_control','work_12_60_four')


def patch(wd):
    bench.patch(wd,'execute.hpp',('sizeof(Settings)==8264','sizeof(Settings)==8268'),
        ('sizeof(History)==60 && sizeof(Result)==72','sizeof(History)==64 && sizeof(Result)==76'))
    bench.patch(wd,'step.c',('#include "carry.h"','#include "carry.h"\n#include "authority.h"'),
        ('} Settings;','    unsigned response;\n} Settings;'),('} History;','    unsigned clipped;\n} History;'),
        ('} Result;','    float asked;\n} Result;'),
        ('    out->stop=0;','    out->stop=0; out->asked=0.f;'),
        ('    if(hi-lo>.84f) scale=.84f/(hi-lo);','''    out->asked=hi-lo;
    if(clipping(s->response,&h->clipped,hi-lo>.84f)) {
        h->fault|=AUTHORITY_STOP;out->stop=h->fault;return;
    }
    if(hi-lo>.84f) scale=.84f/(hi-lo);'''))
    bench.patch(wd,'live.cpp',
        ('    int active=0;','    int active=0; double imposed_acceleration=0.;'),
        ('        if(!coupling || coupling->imposed())motor.joint.w=speed*r;',
         '''        if(imposed_acceleration>0.) {
            double t=std::max(0.,(frame-27)*frame_s+local+.5*duration);
            motor.joint.w=std::copysign(std::min(std::abs(speed),t*imposed_acceleration),speed);
        } else if(!coupling || coupling->imposed())motor.joint.w=speed*r;'''))
    bench.patch(wd,'sample_time.cpp',
        ('struct Readout: Coupling {','''static std::ofstream history_log("authority.log");
struct Readout: Coupling {
    int change=0,delay=0;
    double target=0.;'''),
        ('    void prepared(Circuit& c) override{stream.setup(c,core);}', '''    void prepared(Circuit& c) override {
        stream.setup(c,core);
        require(bool(std::cin>>c.ctrl.cfg.response>>c.imposed_acceleration>>change>>target>>delay)
                && c.ctrl.cfg.response<=3u && c.imposed_acceleration>0. &&
                change>=0 && target>10. && delay>=0,"external acceleration");
        core.setup(c.ctrl.cfg);
    }'''),
        ('    void begin(Circuit& c,int j) override{stream.begin(c,j);}', '''    void begin(Circuit& c,int j) override {
        if(j==change)c.voltage=target;
        if(j==change+delay) {
            c.ctrl.cfg.inverse_bus=1./target;
            core.setup(c.ctrl.cfg);
        }
        stream.begin(c,j);
    }'''),
        ('    bool report(Circuit& c,int,double,double) override {', '''    bool report(Circuit& c,int j,double,double) override {
        auto& m=c.motor;
        history_log<<c.name<<" "<<j<<" "<<c.ctrl.next.asked<<" "<<c.ctrl.hist.clipped<<" "
          <<m.joint.w<<" "<<c.voltage<<" "<<m.e.dc<<" "<<m.e.shaft<<" "
          <<m.e.electric_losses()+m.e.floating<<" "<<m.field()<<"\\n";'''),
        ('    std::string name;','    history_log<<std::setprecision(17);\n    std::string name;'))


@contextmanager
def fixture():
    with dc.build('sample_time.cpp',(*link.EXTRA,*EXTRA)) as (wd,tool,base):
        patch(wd)
        core=bench.guard(wd,tool,'change')
        cap=link.acquired.compile_collector(wd,tool,'m4/assemble.c')
        (wd/'collect.cost').write_text(link.earlier.table(tool('objdump','-d','collect.o')))
        cap['timing']=digest(wd/'collect.cost')
        tool(*dc.m4run.CXX,'m4/sample_time.cpp','-l:libunicorn.so.2','-o','simulation')
        inputs={p:digest(wd/p) for p in base['sources'] if digest(wd/p)!=digest(HERE/p)}
        yield wd,tool,dict(core=core,collector=cap,base=base,inputs=inputs)


@dataclass(frozen=True)
class Run(s.Run):
    policy:str='control'
    accel:float=300.
    change:int=0
    target:float=26.1
    delay:int=0

    def line(self):
        need(self.policy in POLICIES and 50.<=self.accel<=1000. and
             0<=self.change<=self.case.frames and 22.<=self.target<=self.supply and
             0<=self.delay<=5000 and self.case.motor=='H' and self.case.test=='ok',
             'Speed fixture')
        return super().line().rstrip()+f' {POLICIES.index(self.policy)} {self.accel} {self.change} {self.target} {self.delay}\n'


def make(tag,speed=24.,policy='control',request=0.,volts=26.1,source=None,L=8.8,
         gear=12,accel=300.,delay=0,steps=1,shift='original',seed=815335):
    top=START+math.ceil(abs(speed)/(accel*DT))
    change=top+200 if source is not None else 0
    total=top+600 if source is None else change+600
    need(total<=3500 and shift in ('original','hot') and abs(speed)<=38.,'Unsupported speed')
    r=s.experiment(tag,'H','middle6' if shift=='original' else 'slow6',speed,request,131.,
           source if source is not None else volts,L,steps=steps,frames=total,window=400,
           fraction=2 if shift=='original' else 0,seed=seed,block='external')
    return Run(**{**vars(r),'gear':gear},policy=policy,accel=accel,change=change,target=volts,delay=delay)


def packet(wd,tool,items):
    results,log=dc.packet(tool,wd,items)
    sensors,log['stream']=bench.extras(wd,'readout.log',link.AUDIT,items)
    text=(wd/'authority.log').read_text()
    lines=iter(text.splitlines())
    extra=[]
    for r in items:
        d=np.empty((r.case.frames,len(AUDIT)))
        for j in range(r.case.frames):
            parts=next(lines).split()
            need(parts[0]==r.name and len(parts)==len(AUDIT)+1,'Missing speed entry')
            d[j]=parts[1:]
        need(np.array_equal(d[:,0],np.arange(len(d))) and np.isfinite(d).all(),'Dropped frame')
        extra.append(dict(zip(AUDIT,d.T,strict=True)))
    need(next(lines,None) is None,'Extra speed trace')
    log.update(authority=data_hash(text.encode()),cases=[r.name for r in items])
    return list(zip(results,sensors,extra,strict=True)),log

def voltage(r,velocity):
    line=r.line().split()
    i=r.case.request
    resistance=sum(float(line[k]) for k in (9,15,16,17))
    volt_q=(2./3.)*float(line[11])*r.gear*velocity+resistance*i
    volt_d=7.*r.gear*velocity*r.inductance*1.e-6*i
    return math.sqrt(3.)*math.hypot(volt_q,volt_d)


def critical(r):
    v=.84*r.target
    x,y=0.,80.
    direction=math.copysign(1.,r.case.speed)
    need(voltage(r,0.)<=v<voltage(r,direction*y),'Unbracketed voltage limit')
    for i in range(60):
        m=.5*(x+y)
        if voltage(r,direction*m)<v:x=m
        else:y=m
    return y


def predicted(how,flags):
    # Compare the programmed recurrences against independent suffix tests.
    if how=='control':return -1
    for j,b in enumerate(flags):
        if not b:continue
        if how=='first':return j
        if how=='four' and j>=3 and all(flags[j-3:j+1]):return j
        if how=='memory':
            # A segment can contribute at most 3 per limited frame.
            # Use a prefix minimum to find any suffix reaching 12.
            prefix=np.r_[0,np.cumsum(np.where(flags,3,-1))]
            return link.arm.first(prefix[1:]-np.minimum.accumulate(prefix[:-1])>=12)
    return -1


def assess(r,t,a,x):
    c=r.case
    base=s.evaluate(r,t,a)
    index=np.arange(c.frames)
    tail=slice(-c.tail_n,None)
    plateau=START+math.ceil(abs(c.speed)/(r.accel*DT))
    power=x['volts']*t['dc']
    limited=x['requested']>float(np.float32(.84))
    balance=x['energy']-x['losses']-x['shaft']-x['field']
    before=link.arm.first(limited)
    stop=base['first_stop']
    speed_peak=np.abs(x['speed'])
    expected=np.minimum(abs(c.speed),np.maximum(0.,(index+1.-START)*DT*r.accel))
    need(np.max(abs(speed_peak-expected))<=r.accel*DT/1800.+1.e-8 and
         np.all(x['volts']==np.where(index<r.change,r.supply,r.target)) and
         np.max(abs(balance))<2.e-6 and np.max(abs(np.cumsum(power)*DT-x['energy']))<1.e-7,
         'Wrong trajectory, supply or energy balance')
    intended=predicted(r.policy,limited)
    need((base['flags']==8192)==(intended>=0) and (intended<0 or stop==intended),
         'Unexplained saturation action')
    if stop>=0:need(not t['active'][stop+1:].any(),'Drive resumed')
    after=(index>=max(r.change,plateau)) if r.change else (index>=START)
    reverse=(x['speed']*t['q']<0.) & after
    neg=np.where(reverse,np.abs(t['q']),0.)
    phases=np.hypot(t['q'],t['d'])
    ceiling=critical(r)
    voltage_use=voltage(r,c.speed)/(.84*r.target)
    return rounded(dict(tag=c.label,policy=r.policy,at_step=r.change,stale_frames=r.delay,
           supply_start=r.supply,supply_end=r.target,ramp_rad_s2=r.accel,speed=c.speed,gear=r.gear,
           amp=c.request,uH=r.inductance,step=c.steps,frames=c.frames,limit_rad_s=ceiling,
           required_span_V=voltage(r,c.speed),available_span_V=.84*r.target,
           use_fraction=voltage_use,passive_start=math.sqrt(3.)*(2./3.)*.08*r.gear*abs(c.speed),
           first_clip=before,speed_at_clip=abs(float(x['speed'][before])) if before>=0 else '',
           max_fraction=float(x['requested'].max()),clips=int(limited.sum()),
           end_clips=int(limited[tail].sum()),first_stop=stop,flags=base['flags'],
           delay_us=(stop-before)*50 if stop>=0 and before>=0 else '',
           speed_at_stop=abs(float(x['speed'][stop])) if stop>=0 else '',
           trip=base['analog'],min_spare=a['spare'],max_phase_A=base['peak_A'],
           peak_vector_A=float(phases.max()),max_reverse_A=float(neg.max()),
           last_q_A=base['mean_A'],last_d_A=float(t['d'][tail].mean()),last_seen_A=base['seen_A'],
           last_phase_A=float(t['peak'][tail].max()),last_1ms_mA=base['max_1ms_mA'],
           last_source_W=float(power[tail].mean()),last_electric_loss_W=float(np.diff(x['losses'])[-c.tail_n:].mean()/DT),
           last_mechanical_W=float(np.diff(x['shaft'])[-c.tail_n:].mean()/DT),
           worst_return_W=float(max(0.,-power[after].min())),return_J=float(np.maximum(-power[after],0.).sum()*DT),
           loss_J=float(x['losses'][-1]),balance_J=float(np.max(abs(balance)))))


def display(r,t,a,x):
    for k in range(r.case.frames):
        if k%5 and not(abs(k-r.change)<=5 or (t['fault'][k] and not t['fault'][k-1])):continue
        yield rounded(dict(case=r.case.label,ms=(k+1)*.05,speed=float(x['speed'][k]),
              volts=float(x['volts'][k]),span=float(x['requested'][k]),requested_A=r.case.request,
              winding_A=float(t['q'][k]),reported_A=float(t['sensed'][k]),
              source_W=float(t['dc'][k]*x['volts'][k]),peak_A=float(t['peak'][k]),
              stop=int(t['fault'][k]),enabled=int(t['active'][k])))

def cases():
    for speed,policy in product((12,18,20,21,24,30,34),POLICIES):
        yield make(f'fixed_{speed}_{policy}',speed,policy)
    for speed,request,policy in product((12,16,18),(-20,20,40,60),('control','four')):
        yield make(f'work_{speed}_{request}_{policy}',speed,policy,request)
    for speed,policy in product((12,18,24),POLICIES):
        yield make(f'step_{speed}_{policy}',speed,policy,source=37.8)
    for delay in (1,4,20,5000):
        for speed in (12,24):
            label=f'step_{speed}_late' if delay==20 else f'step_{speed}_age{delay}'
            yield make(label,speed,'four',source=37.8,delay=delay)
    for j,(gear,volts,policy) in enumerate(product((8,10,12),(24.795,29.,33.3,37.8),('control','four'))):
        yield make('joint'+str(j),24.,policy,gear=gear,volts=volts)
    for j,(volts,request,L) in enumerate(product((24.795,26.1,37.8),(-20.,0.,20.,60.),(8.8,16.))):
        yield make('nominal'+str(j),12.,'four',request,volts,L=L,accel=100.)
    for j,(L,v,speed) in enumerate(product((8.8,16.),(26.1,37.8),(-24.,24.))):
        yield make('reflect'+str(j),speed,'four',volts=v,L=L)
    for j,(v,req,ratio) in enumerate(product((24.795,26.1,37.8),(0.,20.,60.),(.95,.99,1.01))):
        example=make('bound',12.,'four',req,volts=v)
        yield make('bound'+str(j),ratio*critical(example),'four',req,volts=v)
    yield make('fine24',24.,'four',steps=2)
    yield make('fine30',30.,'four',steps=2)
    yield make('slower',24.,'four',accel=200.)
    yield make('quicker',24.,'four',accel=600.)
    yield make('other_phase',24.,'four',shift='hot')
    yield make('other_seed',24.,'four',seed=430183)


def check(rows):
    d={r['tag']:r for r in rows}
    need(len(d)==len(rows) and list(d)==[r.case.label for r in cases()],'Speed case coverage')
    need(d['fixed_24_control']['last_q_A']< -30. and d['fixed_24_control']['first_stop']==-1,
         'Missing forced-speed failure')
    for speed in (24,30):
        a,b=d[f'fixed_{speed}_four'],d['fine'+str(speed)]
        need(a['flags']==b['flags']==8192 and abs(a['first_stop']-b['first_stop'])<=12,
             'Inconsistent clipping decision')
    need(d['fixed_30_four']['last_source_W']< -50. and
         abs(d['fixed_24_four']['last_q_A'])<.1,'Passive generation changed')


def verify(record=False):
    jobs=list(cases())
    exe,unit=native.compile_native('authority',HERE/'test/authority.cpp',[HERE/'m4/authority.h'])
    unit['observed']=sp.check_output([str(exe)],text=True).strip()
    need(unit['observed']=='65536 clipping histories and invalid settings','Clipping test')
    info=dict(unit=unit,inputs={k:digest(HERE/k) for k in ('speed_limit.py','sample_time.py','arm_capture.py',
            'arm_bench.py','evidence/sample-time-trials.csv')},files={},packets=[])
    rows,series=[],[]
    with fixture() as (wd,tool,build):
        info['build']=build
        for i in range(0,len(jobs),4):
            batch=jobs[i:i+4]
            signals,entry=packet(wd,tool,batch)
            info['packets'].append(entry)
            for r,wave in zip(batch,signals,strict=True):
                row=assess(r,*wave)
                rows.append(row)
                if r.case.label in VIEW:series.extend(display(r,*wave))
                print(r.case.label,row['first_clip'],row['first_stop'],row['flags'],
                      row['last_q_A'],row['last_source_W'],flush=True)
    check(rows)
    need({r['case'] for r in series}==set(VIEW),'Missing view')
    for tag,values in (('results',rows),('traces',series)):
        text=tab(values)
        info['files'][tag]=dict(rows=len(values),sha256=data_hash(text.encode()))
        save(EVIDENCE/f'speed-limit-{tag}.csv',text,record)
    info.update(cases=len(jobs),updates=sum(2*r.case.frames for r in jobs))
    save(EVIDENCE/'speed-limit.json',canonical(info),record)
    print(info['cases'],'trials,',info['updates'],'emulated calls')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(**vars(p.parse_args()))
