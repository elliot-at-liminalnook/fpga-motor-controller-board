"""Which phase of contact can a sampled local hand sensor actually change?"""
import argparse
from dataclasses import dataclass,replace
import math
import numpy as np
from . import shaft_word as shaft
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need
from .baseline import rounded,save,tab

w,bench=shaft.w,shaft.bench
arm=w.arm
EXTRA=(*shaft.EXTRA,'plant/hand_stop.hpp')
LOG='index force seen latch h e'.split()
METHODS=('follow','stay','retreat')
PICTURES=('full_follow','full_stay','full_retreat','slow_retreat','slow_follow',
          'slow_early','slow_late','quiet_retreat','full_delay8','full_broken',
          'soft_retreat','soft_follow','creep_retreat','creep_follow')


@dataclass(frozen=True)
class Probe(shaft.Case):
    strategy:int=2
    scale:float=1.
    height_mm:float=24.
    trigger:float=2.
    multiplier:float=1.
    offset_N:float=0.
    full_N:float=50.
    delay:int=0
    retreat_mm:float=3.
    barrier:float=25000.
    fault:int=400
    dwell:int=500

    @property
    def frames(self):return self.fault+self.travel+self.dwell

    def line(self):
        need(self.strategy in (0,1,2) and 0.<self.scale<=1. and
             0.<self.height_mm<=60. and 0.<self.trigger<=self.full_N<=500. and
             0.<=self.multiplier<=2. and abs(self.offset_N)<10. and
             isinstance(self.delay,int) and 0<=self.delay<20 and 0.<=self.retreat_mm<=12.
             and self.barrier>0. and self.fault==400 and self.dwell==500 and
             self.delivered and self.sensor=='clean' and self.disturbance=='ok'
             and self.offset==self.play==self.stiffness==0.,'Contact stimulus')
        more=(self.strategy,self.scale,self.height_mm*.001,self.trigger,self.multiplier,
              self.offset_N,self.full_N,self.delay,self.retreat_mm*.001)
        return super().line().rstrip()+' '+' '.join(map(str,more))+'\n'


def patch(wd):
    shaft.patch(wd)
    bench.patch(wd,'arm_trial.cpp',
        ('#include "../plant/serial_arm.hpp"','''#include "../plant/serial_arm.hpp"
#include "../plant/hand_stop.hpp"
static std::ofstream impacts("contact.log");'''),
        ('    limb::Mechanism arm;', '    HandStop touch;\n    limb::Mechanism arm;'),
        ('        arm.barrier=.024;','        touch.setup(arm);'),
        ('        auto m=estimate.mass(std::cos(b.q));',
         '''        touch.update(j,arm,h.observer.load,e.observer.load,a,b);
        auto m=estimate.mass(std::cos(b.q));'''),
        ('            std::cout<<label<<" "<<j',
         '''            impacts<<std::setprecision(16)<<label;
            touch.emit(impacts,j);
            impacts<<"\\n";
            std::cout<<label<<" "<<j'''))


def fixture():return w.fixture(patch,EXTRA)


def cases():
    main=Probe('full')
    slow=replace(main,label='slow',travel=3000,scale=.67)
    quiet=replace(slow,label='quiet',scale=.635)
    for base in (main,slow,quiet,replace(main,label='soft',barrier=2500.),
                 replace(main,label='creep',travel=3000)):
        for k,what in enumerate(METHODS):
            yield replace(base,label=base.label+'_'+what,strategy=k)
    for item in (main,slow):
        for name,changes in (
              ('early',dict(height_mm=18.)),('late',dict(height_mm=30.)),
              ('broken',dict(multiplier=0.)),('over',dict(multiplier=1.5)),
              ('half',dict(multiplier=.5)),('clipped',dict(full_N=2.)),
              ('biased',dict(offset_N=2.1)),('loaded',dict(load=.25,model_load=0.)),
              ('high',dict(trigger=12.)),('fine',dict(steps=2)),
              ('rigid',dict(barrier=1.e5)),('soft',dict(barrier=2500.)),
              ('small',dict(retreat_mm=1.)),('large',dict(retreat_mm=8.))):
            if item==main and name=='soft':continue
            yield replace(item,label=item.label+'_'+name,**changes)
        for delay in (1,2,4,8):
            yield replace(item,label=item.label+'_delay'+str(delay),delay=delay)


def packet(wd,tool,items):
    rows,entry=w.packet(wd,tool,items)
    content=(wd/'contact.log').read_text()
    lines=iter(content.splitlines())
    out=[]
    for trial,data in zip(items,rows,strict=True):
        trace=np.empty((trial.frames,len(LOG)))
        for i in range(trial.frames):
            keys=next(lines).split()
            need(keys[0]==trial.label and len(keys)==1+len(LOG),'Contact trace structure')
            trace[i]=keys[1:]
        need(np.isfinite(trace).all() and np.array_equal(trace[:,0],np.arange(trial.frames)),
             'Missing sample')
        out.append((*data,dict(zip(LOG,trace.T,strict=True))))
    need(next(lines,None) is None,'Extra samples')
    entry['touch']=data_hash(content.encode())
    return out,entry


def motion(item,t):
    a=item.body()
    h,e=t['H_q'],t['arm_q']
    _,z=arm.fingertip(h,e,a)
    je=(a.reach-a.upper)*np.cos(h+e)
    jh=je+a.upper*np.cos(h)
    v=jh*t['H_w']+je*t['arm_w']
    return z,v,jh,je


def apparent(item,h,e):
    # Apply a unit vertical force at the hand. The mass felt along that
    # direction is the inverse of acceleration in the same direction.
    a,b,c,_,g,u,v=arm.geometry(item.body())
    delta=g*u*(1.-math.cos(e))/9.80665
    J=np.array([u*math.cos(h)+v*math.cos(h+e),v*math.cos(h+e)])
    return float(1./(J @ np.linalg.solve([[a-2*delta,b-delta],[b-delta,c]],J)))


def validate(item,t,x,z,v):
    # Recreate the sampled sensor and the held commands using only past
    # positions from the 20 kHz trace and the known trajectory polynomial.
    idx=np.arange(item.frames)
    at=idx//10*10
    start=np.maximum(0,at-1)
    before=at>0
    depth=z[start]-item.height_mm*.001
    force=np.where(before & (depth>0.),item.barrier*depth+18.*np.maximum(0.,v[start]),0.)
    need(np.max(abs(force-x['force']))<2.e-6,'Sensor not sampled at task start')
    sent=np.floor(np.clip(force*item.multiplier+item.offset_N,0.,item.full_N)*20.+.5)*.05
    delayed=at-10*item.delay
    seen=np.where(delayed>=0,sent[delayed],0.)
    need(np.max(abs(seen-x['seen']))<1.e-6,'Force channel mismatch')
    first=arm.first(seen>=item.trigger) if item.strategy else -1
    locked=(idx>=first) & (first>=0)
    need(np.array_equal(x['latch'],np.where(locked,first,-1)),'Contact policy latch')
    for axis,name,angle in zip(arm.AXES,('h','e'),arm.STROKE,strict=True):
        plan=arm.reference(item.frames,angle,item.travel)[0]
        want=np.where(before,plan[start]*item.scale,0.)
        if first>=0:
            anchor=t[axis+'_q'][first-11] if first>=11 else 0.
            unit=2*math.pi/65536.
            shift=item.retreat_mm*.001 if item.strategy==2 else 0.
            ratio=angle/(.40*.08+.16*.04)
            want[locked]=round(anchor/unit)*unit-ratio*shift
        need(np.max(abs(x[name]-want))<1.e-10,'Unrealizable goal '+axis)
    return first


def score(item,t,veto,stream,obs,x):
    d=shaft.score(item,t,veto,stream,obs)
    z,v,_,_=motion(item,t)
    at=validate(item,t,x,z,v)
    hit=arm.first(t['force']>0.)
    peak=int(t['force'].argmax()) if hit>=0 else -1
    early=hit-1 if hit>0 else 0
    speed=float(v[early]) if hit>=0 else 0.
    mass=apparent(item,t['H_q'][early],t['arm_q'][early])
    final=t['force'][-100:]
    force_after=t['force'][at:] if at>=0 else np.array([0.])
    reaction=t['force'][:at] if at>0 else np.array([0.])
    return rounded(dict(case=item.label,response=METHODS[item.strategy],scale=item.scale,
             wall_mm=item.height_mm,threshold_N=item.trigger,gain=item.multiplier,
             bias_N=item.offset_N,maximum_N=item.full_N,delay_ms=item.delay*.5,
             pullback_mm=item.retreat_mm if item.strategy==2 else 0.,
             first_contact=hit,latch=at,peak=peak,
             wait_ms=(at-hit)*.05 if hit>=0 and at>=0 else '',speed_m_s=speed,mass_kg=mass,
             elastic_N=math.sqrt(mass*item.barrier)*speed,
             prior_N=float(reaction.max()),later_N=float(force_after.max()),
             observed_N=float(x['seen'].max()),last5_N=float(final.mean()),
             last5_max_N=float(final.max()),peak_time_ms=(peak-hit)*.05,
             loaded_ms=float(np.count_nonzero(t['force'])*.05),
             pulse_Ns=float(t['force'].sum()*arm.DT),
             **{k:d[k] for k in ('frames','rise_ms','payload_kg','assumed_kg','cap_A','steps',
             'wall_N_per_m','force_N','depth_mm','tip_top_mm','tip_z_mm','contact_J','net_J',
             'H_peak_A','arm_peak_A','H_spare','arm_spare','H_stop','arm_stop','balance_J')}))


def display(item,t,veto,stream,obs,x):
    z,v,_,_=motion(item,t)
    _,a=arm.fingertip(x['h'],x['e'],item.body())
    f=t['force']
    keyframes=(int(x['latch'][-1]),int(f.argmax()),arm.first(f>0.))
    for k in range(item.frames):
        if k%5 and k not in keyframes:continue
        yield rounded(dict(case=item.label,ms=(k+1)*.05,wall_mm=item.height_mm,
             z_mm=float(z[k])*1000.,goal_mm=float(a[k])*1000.,velocity=float(v[k]),
             force_N=float(f[k]),seen_N=float(x['seen'][k]),latch=int(x['latch'][k]),
             **{m+'_'+key:float(t[m+'_'+key][k]) for m in arm.AXES
                for key in ('q','w','mean','request_uA','peak','target','dc','active')}))


def check(rows):
    d={r['case']:r for r in rows}
    need(len(rows)==len(d) and list(d)==[i.label for i in cases()],'Contact coverage')
    for label in ('slow','full'):
        hands=d[label+'_follow']
        dead=d[label+'_broken']
        fast=d[label+'_retreat']
        for key in ('force_N','first_contact','depth_mm','net_J','last5_N','tip_z_mm'):
            need(hands[key]==dead[key],'A broken sensor changed the response')
        need(hands['first_contact']==fast['first_contact']>=0 and
             fast['first_contact']<=fast['latch'] and
             hands['latch']==dead['latch']==-1 and d[label+'_biased']['latch']==0,
             'Broken contact timing')
        fine=d[label+'_fine']
        need(abs(fine['force_N']-fast['force_N'])<1. and
             abs(fine['first_contact']-fast['first_contact'])<=2,'Contact resolution')
    for r in rows:
        need(r['H_stop']==r['arm_stop']==-1 and r['balance_J']<2.e-4 and
             0.<=r['observed_N']<=r['maximum_N']+.05,'Contact health')
        if r['first_contact']<0:
            need(r['force_N']==0. and r['depth_mm']==0. and r['peak']==-1,'False penetration')


def verify(record=False):
    suite=list(cases())
    rows,series=[],[]
    notes=dict(packets=[],inputs={k:digest(HERE/k) for k in
           ('contact_stop.py','shaft_word.py','arm_witness.py','arm_trial.py')})
    with fixture() as (wd,tool,build):
        notes['build']=build
        for pos in range(0,len(suite),4):
            batch=suite[pos:pos+4]
            signals,entry=packet(wd,tool,batch)
            notes['packets'].append(entry)
            for item,values in zip(batch,signals,strict=True):
                r=score(item,*values)
                rows.append(r)
                if item.label in PICTURES:series.extend(display(item,*values))
                print(item.label,*(r[k] for k in ('first_contact','latch','force_N','last5_N',
                      'depth_mm','net_J','H_stop','arm_stop')),flush=True)
    check(rows)
    need({r['case'] for r in series}==set(PICTURES),'Missing contact view')
    for key,lines in (('results',rows),('traces',series)):
        body=tab(lines)
        notes[key]=dict(length=len(lines),sha256=data_hash(body.encode()))
        save(EVIDENCE/f'contact-stop-{key}.csv',body,record)
    notes.update(cases=len(rows),calls=sum(4*t.frames for t in suite))
    save(EVIDENCE/'contact-stop.json',canonical(notes),record)
    print(notes['cases'],'contact cases',notes['calls'],'emulated calls')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(**vars(p.parse_args()))
