"""Test a driven, geared shoulder and elbow with two support paths per joint."""
import argparse
import csv
from dataclasses import dataclass,replace
from itertools import product
import math
import subprocess as sp
import numpy as np
from . import contact_stop as contact,catch_path as catch,native
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need
from .baseline import rounded,save,tab

arm,bench,w=contact.arm,contact.bench,contact.w
EXTRA=(*contact.EXTRA,'plant/flex_arm.hpp')
BRANCHES=('mainH','mainE','backH','backE')
SIGNALS=('q','w','force','damping','heat','max_torque','max_speed')
COLUMNS=['index','time','removed']+[p+'_'+s for p in BRANCHES for s in SIGNALS]
BASE=(90,10)
LIGHT=(80,20)


@dataclass(frozen=True)
class Run(contact.Probe):
    height_mm:float=58.
    strategy:int=0
    primary:float=22000.
    reserve:float=4000.
    clearance:float=.05
    reserve_gap:float=.15
    damping:float=.1
    brake_hold:float=.7
    backup:tuple=BASE
    feed_delay:float=3.
    slow_factor:float=1.2
    cut:int=-1
    snapped:int=0
    failed:int=0
    timing:str='fast'
    rate:float=0.
    band_hz:float=12.
    rest:int=0

    @property
    def frames(self):return self.rest or self.end+800

    def units(self):
        return ((100,12),(70,8),self.backup,(60,8))

    def shaft(self,j):
        size,r=self.units()[j]
        f=catch.BRAKES[size]
        J=f['J_micro']*1.e-6*r*r+(.045,.005,0.,0.)[j]
        stiffness=(self.primary if j<2 else self.reserve)*(.25 if j&1 else 1.)
        gap=math.radians((self.clearance if j<2 else self.reserve_gap)*.5)
        damp=2.*math.sqrt(stiffness*J)*self.damping
        early,late=(('dc10_ms','dc90_ms') if self.timing=='fast' else ('slow10_ms','slow90_ms'))
        rise=(f[late]-f[early])*.001*self.slow_factor/.8
        wait=(self.feed_delay+f[early]*self.slow_factor)*.001-.1*rise
        reduction=0. if self.failed&(1<<j) else self.brake_hold
        return J,r,stiffness,gap,damp,reduction*.90*r*f['nominal_Nm'],wait,rise

    def line(self):
        need(self.backup in (BASE,LIGHT) and 4000.<=self.primary<=100000.
             and 1000.<=self.reserve<=24000. and 0.<=self.clearance<=.3
             and 0.<=self.reserve_gap<=.5 and 0.<=self.damping<=1.
             and .3<=self.brake_hold<=1. and 0.<=self.feed_delay<=80.
             and 1.<=self.slow_factor<=3. and self.timing in ('fast','slow')
             and (self.cut==-1 or 240<=self.cut<self.frames) and 0<=self.failed<16
             and 0<=self.snapped<16 and (self.cut>=0 or not (self.failed or self.snapped))
             and 0.<=self.rate<=1. and 3.<=self.band_hz<=30.
             and self.shoulder==self.elbow=='ok' and self.sag==1.,'Flexible drive inputs')
        data=super().line().split()
        need(len(data)==198,'Unexpected base inputs')
        # Rebuild both inertia matrices if a different rotor is fitted.
        for k in (1,8):
            a=self.body(k==8)
            m=arm.lb.model(a,self.backup)
            data[k:k+3]=map(str,(m['HH'],m['HE'],m['EE']))
        info=[self.cut,self.snapped,*(v for k in range(4) for v in self.shaft(k)),self.rate,self.band_hz]
        return ' '.join([*data,*map(str,info)])+'\n'


def patch(wd):
    contact.patch(wd)
    bench.patch(wd,'witness.hpp',
        ('    unsigned load=','    double output=0.;\n    unsigned load='),
        ('        double point=c.motor.joint.q+extra;','        double point=output+extra;'))
    bench.patch(wd,'arm_trial.cpp',
        ('#include "../plant/hand_stop.hpp"','''#include "../plant/hand_stop.hpp"
#include "../plant/flex_arm.hpp"
static std::ofstream springs("springs.log");'''),
        ('    limb::Mechanism arm;','    flex::Arm arm;'),
        ('    bool saturated=false;', '''    bool saturated=false;
    double rate=0.,smooth=0.,output=0.,velocity=0.;
    unsigned center=0;'''),
        ('        touch.setup(arm);','''        touch.setup(arm);
        arm.configure(std::cin,frame_s);
        require(bool(std::cin>>h.rate>>h.servo.gains.bandwidth),"speed feedback");
        e.rate=h.rate;e.servo.gains.bandwidth=h.servo.gains.bandwidth;'''),
        ('        friction::update(servo,count,aim,width,g.efficiency);',
         '''        friction::update(servo,count,aim,width,g.efficiency);
        // Use only the last rotor word collected by the sample task.
        unsigned now=stream.input.reader.tracker.last_count;
        int change=int((now-center+2048u)&4095u)-2048;
        center=now;
        double velocity=change*(tau/4096.)/(servo::interval*c.motor.p.gear);
        smooth+=-std::expm1(-tau*g.cutoff*servo::interval)*(velocity-smooth);
        servo.request+=rate*g.drag()*(servo.w-smooth);'''),
        ('        if(frame>=release) {','        {'),
        ('            arm.advance(effort,eta,{bias,extra},dt);',
         '            arm.move(effort,eta,{bias,extra},dt,frame<release);'),
        ('            left.joint.w=arm.w.h;right.joint.w=arm.w.e;',
         '            left.joint.w=arm.path[0].w;right.joint.w=arm.path[1].w;'),
        ('            h.prepare(j,fault);e.prepare(j,fault);',
         '''            h.observer.output=arm.q.h;e.observer.output=arm.q.e;
            h.prepare(j,fault);e.prepare(j,fault);
            if(arm.cut>=0 && j>=arm.cut)for(auto a:{&h,&e}) {
                a->c.active=false;
                a->c.gate=0;
                a->c.test="disable";
                a->c.broken=true;
            }'''),
        ('        std::cout<<" "<<end.q<<" "<<end.w<<" "<<m.joint.q<<" "<<m.joint.w',
         '        std::cout<<" "<<end.q<<" "<<end.w<<" "<<output<<" "<<velocity'),
        ('std::abs(arm.q.h-h.c.motor.joint.q)','std::abs(arm.path[0].q-h.c.motor.joint.q)'),
        ('std::abs(arm.q.e-e.c.motor.joint.q)','std::abs(arm.path[1].q-e.c.motor.joint.q)'),
        ('            impacts<<std::setprecision(16)<<label;', '''            h.output=arm.q.h;e.output=arm.q.e;
            h.velocity=arm.w.h;e.velocity=arm.w.e;
            springs<<std::setprecision(16)<<label;
            arm.emit(springs,j);
            springs<<"\\n";
            impacts<<std::setprecision(16)<<label;'''))


def fixture():return w.fixture(patch,EXTRA)


def packet(wd,tool,items):
    rows,entry=contact.packet(wd,tool,items)
    content=(wd/'springs.log').read_text()
    lines=iter(content.splitlines())
    signals=[]
    for trial,values in zip(items,rows,strict=True):
        trace=np.empty((trial.frames,len(COLUMNS)))
        for i in range(trial.frames):
            keys=next(lines).split()
            need(keys[0]==trial.label and len(keys)==1+len(COLUMNS),'Mechanical samples')
            trace[i]=keys[1:]
        need(np.isfinite(trace).all() and np.array_equal(trace[:,0],np.arange(trial.frames)) and
             np.max(abs(trace[:,1]-arm.DT*np.arange(1,trial.frames+1)))<5.e-10,'Drive clock drift')
        signals.append((*values,dict(zip(COLUMNS,trace.T,strict=True))))
    need(next(lines,None) is None,'Extra shaft data')
    entry['mechanical']=data_hash(content.encode())
    return signals,entry


def analytic():
    exe,meta=native.compile_native('flex_arm',HERE/'test/flex_arm.cpp',
                 [HERE/name for name in ('plant/flex_arm.hpp',*arm.MECHANICS)])
    meta['reference']=sp.check_output([str(exe)],text=True).strip()
    need(meta['reference']=='501 matrix states, spring step, braking work and separated shaft',
         'Independent mechanical checks')
    return meta


def verify_energy(item,t,u):
    # Recompose from the bare links and absolute rotor velocities,
    # without using the assembled mass matrix or its reduction.
    a=item.body()
    _,_,x,y,j,c,l=arm.lb.body(a)
    h,e=t['H_q'],t['arm_q']
    v,r=t['H_w'],t['arm_w']
    energy=.5*(j*v*v+l*r*r)+c*v*r-y*a.upper*(1.-np.cos(e))*v*(v+r)
    energy+=arm.lb.G*((x-y)*np.sin(h)+y*np.sin(h+e))
    z=arm.fingertip(h,e,a)[1]
    energy+=.5*item.barrier*np.maximum(0.,z-item.height_mm*.001)**2
    sign=np.arange(item.frames)>=item.cut
    accounted=np.zeros(item.frames)
    for i,name in enumerate(BRANCHES):
        J,g,K,pad,_,torque,delay,rise=item.shaft(i)
        own=u[name+'_w']
        speed=own+v/g if i&1 else own
        delta=u[name+'_q']-(e if i&1 else h)
        live=~sign if item.snapped&(1<<i) else 1.
        energy+=.5*(J*speed**2+K*np.maximum(0.,np.abs(delta)-pad)**2*live)
        for key in ('damping','heat','max_torque','max_speed'):
            need((np.diff(u[name+'_'+key])>=-1.e-11).all(),'Negative increment '+key)
        known=u[name+'_damping']+u[name+'_heat']
        accounted+=known
        need(np.all(np.abs(own)<=u[name+'_max_speed']+1.e-9),'Rotor speed peak')
        heat=u[name+'_heat']
        if item.cut<0 or not torque:need(not heat.any(),'Brake activated')
        else:need(not heat[:item.cut+int(delay/arm.DT)].any(),'Early brake work')
    need(np.max(abs(t['stored']-energy))<2.e-8,'Inconsistent mechanical energy')
    missing=t['loss']-accounted-u['removed']
    need(np.min(missing)>-1.e-8 and np.min(np.diff(missing))>-1.e-8,'Mechanical dissipation')
    if item.cut>=0:
        for job in arm.AXES:
            need(not t[job+'_active'][item.cut:].any(),'Drive enabled after cut')
    return float(np.max(abs(energy-t['stored']))),float(missing[-1])


def score(item,t,veto,stream,obs,x,u):
    base=contact.shaft.score(item,t,veto,stream,obs)
    z,v,_,_=contact.motion(item,t)
    at=contact.validate(item,t,x,z,v)
    hit=arm.first(t['force']>0.)
    gap,drag=verify_energy(item,t,u)
    out=dict(case=item.label,layout=item.layout,rate_weight=item.rate,band_Hz=item.band_hz,
             correction=item.law,clearance_deg=item.clearance,primary_Nm_rad=item.primary,
             reserve_Nm_rad=item.reserve,damping=item.damping,check=item.tolerance,
             backup='x'.join(map(str,item.backup)),timing=item.timing,frames=item.frames,
             supply_V=item.supply,steps=item.steps,payload_kg=item.load,cap_A=item.limit,
             cut=item.cut,separated=item.snapped,failed=item.failed,command_ms=item.feed_delay,
             support=item.brake_hold,rise_ms=item.travel*.05,hand_scale=item.scale,
             contact_response=contact.METHODS[item.strategy],height_mm=item.height_mm,
             first_contact=hit,latch=at,velocity_m_s=float(v[hit-1]) if hit>=1 else '',
             last5_N=float(np.mean(t['force'][-100:])),balance_check_J=gap,friction_J=drag,
             **{k:base[k] for k in ('net_J','in_J','back_J','tip_peak_mm','tip_rms_mm','tip_end_mm',
                 'tip_low_mm','force_N','depth_mm','balance_J','peak_in_W','peak_back_W','contact_J')})
    for i,job in enumerate(arm.AXES):
        key=job+'_'
        out.update({key+k:base[key+k] for k in
                   ('stop','trip','flags','peak_A','spare','max_residual','loss_J')})
        main=BRANCHES[i]+'_'
        out[key+'twist_deg']=math.degrees(float(abs(u[main+'q']-t[key+'q']).max()))
        out[key+'swing_rad_s']=float(abs(u[main+'w']-t[key+'w']).max())
        out[key+'last_mean_A']=float(t[key+'mean'][-200:].mean())
        out[key+'last_rms_A']=float(np.sqrt(np.mean(t[key+'mean'][-200:]**2)))
        out[key+'clips']=int(t[key+'clipped'].sum())
        out[key+'reverse']=int(np.sum(np.diff(np.sign(t[key+'request_uA']))!=0))
    for i,br in enumerate(BRANCHES):
        key=br+'_'
        out[key+'Nm']=float(u[key+'max_torque'][-1])
        out[key+'rpm']=float(u[key+'max_speed'][-1])*item.shaft(i)[1]*60./math.tau
        out[key+'heat_J']=float(u[key+'heat'][-1])
        out[key+'damper_J']=float(u[key+'damping'][-1])
        out[key+'end_rad_s']=float(u[key+'w'][-1])
    return rounded(out)


def display(item,t,veto,stream,obs,x,u):
    z,v,_,_=contact.motion(item,t)
    _,target=arm.fingertip(x['h'],x['e'],item.body())
    contact_at=int(x['latch'][-1])
    hit=arm.first(t['force']>0.)
    highlight={contact_at,hit,int(t['force'].argmax()),item.cut,
               arm.first(t['H_stop']),arm.first(t['arm_stop']),item.frames-1}
    for k in range(item.frames):
        if k%5 and k not in highlight:continue
        yield rounded(dict(case=item.label,ms=(k+1)*.05,z_mm=float(z[k])*1000.,
             goal_mm=float(target[k])*1000.,velocity=float(v[k]),force_N=float(t['force'][k]),
             seen_N=float(x['seen'][k]),latch=int(x['latch'][k]),stored_J=float(t['stored'][k]),
             **{m+'_'+key:float(t[m+'_'+key][k]) for m in arm.AXES
                for key in ('q','w','mean','request_uA','peak','target','dc','active','stop')},
             **{p+'_'+key:float(u[p+'_'+key][k]) for p in BRANCHES
                for key in ('q','w','force','heat')}))


SELECT=('standard','blend','rotor','rotor_quick','blend_soft','rotor_release','rotor_hit',
        'rotor_close','standard_remote','standard_local','standard_plan','standard_light',
        'standard_quick','standard_hit','standard_release','standard_close')


def cases():
    for tag,weight in (('standard',0.),('blend',.5),('rotor',1.)):
        r=Run(tag,rate=weight)
        yield r
        for mark,changes in (('plan',dict(law=1)),('alone',dict(law=0)),
                             ('local',dict(layout='local')),
                             ('remote',dict(layout='central-mcu')),
                             ('quick',dict(travel=1360,limit=60.)),
                             ('soft',dict(primary=12000.)),
                             ('stiff',dict(primary=40000.)),
                             ('slack',dict(clearance=.15)),
                             ('tight',dict(clearance=0.)),
                             ('dry',dict(damping=0.)),
                             ('damped',dict(damping=.3)),
                             ('weight',dict(load=.25,model_load=0.)),
                             ('light',dict(backup=LIGHT)),
                             ('hit',dict(height_mm=24.,rest=2840)),
                             ('release',dict(height_mm=24.,strategy=2,rest=2840)),
                             ('close',dict(height_mm=24.,strategy=2,rest=3900,travel=3000,scale=.67)),
                             ('fine',dict(steps=2))):
            yield replace(r,label=tag+'_'+mark,**changes)
    for mode,band in product((0.,1.),(6.,9.,15.,18.)):
        yield Run(f'gain{int(mode)}_{int(band)}',band_hz=band,rate=mode)
    for name,tol,gap,k in product(('normal','quick'),(2548,4700),(.05,.15),(12000.,22000.)):
        if name=='normal' and tol==2548 and (gap==.05 or k==22000.):continue
        if name=='quick' and tol==2548 and gap==.05 and k==22000.:continue
        yield Run(f'{name}_g{tol}_{int(gap*100)}_{int(k)}',rate=1.,tolerance=tol,
                  clearance=gap,primary=k,travel=1360 if name=='quick' else 1940,
                  limit=60. if name=='quick' else 40.)


def execute(suite,chosen,score_case,observer=None):
    rows,series=[],[]
    notes=dict(reference=analytic(),packets=[],inputs={k:digest(HERE/k) for k in
           ('contact_stop.py','shaft_word.py','arm_witness.py','arm_trial.py','flex_arm.py',
            'limb_budget.py','catch_path.py','support.py')})
    notes['brakes']=dict(parameters=digest(catch.co.support.TABLE),source=catch.PAPER,
        document=catch.co.support.SOURCES['mayr-8981'],pages=[3,15,16,18])
    with fixture() as (wd,tool,build):
        notes['build']=build
        for pos in range(0,len(suite),3):
            batch=suite[pos:pos+3]
            signals,entry=packet(wd,tool,batch)
            notes['packets'].append(entry)
            for item,values in zip(batch,signals,strict=True):
                r=score_case(item,*values)
                rows.append(r)
                if item.label in chosen:series.extend(display(item,*values))
                if observer:observer(item,r,*values)
                print(item.label,*(r[k] for k in ('H_stop','arm_stop','H_flags','arm_flags',
                      'H_peak_A','arm_peak_A','tip_peak_mm','net_J','force_N')),flush=True)
    need({r['case'] for r in series}==set(chosen),'Missing mechanical view')
    notes.update(cases=len(rows),calls=sum(4*t.frames for t in suite))
    return rows,series,notes


def write(stem,record,notes,**tables):
    for key,values in tables.items():
        data=tab(values)
        notes[key]=dict(length=len(values),sha256=data_hash(data.encode()))
        save(EVIDENCE/f'{stem}-{key}.csv',data,record)
    save(EVIDENCE/f'{stem}.json',canonical(notes),record)
    print(notes['cases'],'runs with',notes['calls'],'emulated functions')


def check(rows):
    d={r['case']:r for r in rows}
    need(len(rows)==len(d) and list(d)==[i.label for i in cases()],'Spring test inventory')
    for tag in ('standard','blend','rotor'):
        for label in (tag,tag+'_fine'):
            r=d[label]
            need(r['balance_check_J']<2.e-8 and r['balance_J']<2.e-4,'Mechanical accounting')
        need(d[tag]['steps']==1 and d[tag+'_fine']['steps']==2,'Wrong refinement')
    need(all(r['cut']==-1 and r['separated']==0 and r['failed']==0 and
             all(r[n+'_heat_J']==0. for n in BRANCHES) for r in rows),'Unexpected brake during motion')


def verify(record=False):
    rows,series,notes=execute(list(cases()),SELECT,score)
    check(rows)
    write('flex-arm',record,notes,results=rows,traces=series)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(**vars(p.parse_args()))
