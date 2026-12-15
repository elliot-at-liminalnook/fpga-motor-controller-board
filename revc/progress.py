"""Can delivered positions detect a blocked hand when the force channel is silent?"""
import argparse
from dataclasses import dataclass,replace
import csv
import math
import subprocess as sp

import numpy as np

from . import approach as a,native
from .held import HERE,EVIDENCE,digest,need
from .baseline import rounded

f,arm=a.f,a.arm
HEADER='plant/progress.hpp'
SELECT=('slow_blind','slow_old','slow_seen','slow_end','slow_clear','slow_soft','sweep_blind',
        'sweep_seen','sweep_old','slow_loaded','slow_free_load','fast_blind','slow_blind_70','slow_loaded_70','sweep_blind_70','slow_free_heavy_70')


@dataclass(frozen=True)
class Run(a.Run):
    check_motion:bool=True
    percent:int=25

    def line(self):
        need(type(self.check_motion) is bool and self.strategy==2 and self.percent in (25,70),'Progress stimulus')
        return super().line().rstrip()+f' {int(self.check_motion)} {self.percent}\n'


def make(tag,speed,wall=24,**options):
    t=a.make(speed+'_'+tag,speed,wall,**options)
    return Run(**vars(t),check_motion=tag!='old')


def original():
    for speed in ('slow','sweep','fast'):
        for tag in ('old','blind','seen'):
            yield make(tag,speed,multiplier=float(tag=='seen'))
    for speed in ('slow','sweep'):
        for h in a.WALLS:
            if h!=24:yield make('blind'+str(h),speed,h,multiplier=0.)
        for key,wall,kw in (
            ('loaded',24,dict(load=.25,model_load=0.)),
            ('late',24,dict(multiplier=1.,delay=8)),
            ('fine',24,dict(steps=2)),
            ('rigid',24,dict(barrier=1.e5)),
            ('soft',24,dict(barrier=2500.)),
            ('end',38,dict()),('early',1,dict()),('clear',58,dict()),
            ('free_load',58,dict(load=.25,model_load=0.)),
            ('free_heavy',58,dict(load=.75,model_load=0.)),
            ('free_more',58,dict(load=1.5,model_load=0.)),
            ('free_play',58,dict(clearance=.15)),
            ('free_soft',58,dict(primary=12000.)),
            ('free_weak',58,dict(band_hz=8.)),
            ('free_lower',58,dict(band_hz=6.)),
            ('free_model',58,dict(fingers=1,model_fingers=4))):
            yield make(key,speed,wall,**{'multiplier':0.,**kw})
    yield make('blind','short',multiplier=0.)
    yield make('clear','short',58,multiplier=0.)
    yield make('clear','fast',58,multiplier=0.)


def cases():
    yield from original()
    for item in original():
        if item.check_motion and item.profile in ('slow','sweep'):
            yield replace(item,label=item.label+'_70',percent=70)


def patch(wd):
    a.patch(wd)
    # Patch only the host side of the disposable fixture. The two motor
    # programs do not change. Inputs match the serviced 2 kHz position task.
    f.bench.patch(wd,'../plant/hand_stop.hpp',
        ('#include <array>', '#include <array>\n#include "progress.hpp"'),
        ('struct HandStop {','struct HandStop {\n    Progress progress;\n    bool inspect=false;'),
        ('        if(policy && at<0 && seen>=threshold) {',
         '''        const bool jam=inspect && at<0 &&
            progress.blocked(h_word,e_word,scale*a.q,scale*b.q);
        if(policy && at<0 && (seen>=threshold || jam)) {'''))
    f.bench.patch(wd,'arm_trial.cpp',
        ('        explore.configure(std::cin);','''        explore.configure(std::cin);
        require(bool(std::cin>>touch.inspect>>touch.progress.percent) &&
                (touch.progress.percent==25 || touch.progress.percent==70),"progress switch");'''))


def fixture():
    return f.w.fixture(patch,(*f.EXTRA,a.HEADER,HEADER))


def analytic():
    exe,log=native.compile_native('progress',HERE/'test/progress.cpp',[HERE/HEADER])
    log['reference']=sp.check_output([str(exe)],text=True).strip()
    need(log['reference']=='2150 counter histories and static holds','Progress reference')
    return log


def reconstruct(held,plan,percent=25):
    # Rebuild each 4 ms comparison by differencing the unwrapped positions.
    # The independent observer knows no wall setting, load or force sample.
    need(len(held)==len(plan) and len(plan)>8,'Motion record')
    expected=plan[8:]-plan[:-8]
    actual=held[8:]-held[:-8]
    hit=(plan[8:]>=1.)&(expected>=.30)&(actual<=expected*(percent/100.))
    return np.r_[np.zeros(8,bool),hit]


def audit(item,t,x,z,v):
    jj=np.arange(0,item.frames,10)
    read=np.maximum(jj-1,0)
    depth=z[read]-item.height_mm*.001
    impact=np.where((jj>0)&(depth>0.),item.barrier*depth+18.*np.maximum(0.,v[read]),0.)
    repeated=lambda x:np.repeat(x,10)[:item.frames]
    need(np.max(abs(repeated(impact)-x['force']))<2.e-6,'Force sample')
    sense=np.floor(np.clip(impact*item.multiplier+item.offset_N,0.,item.full_N)*20.+.5)/20.
    report=np.r_[np.zeros(item.delay),sense][:len(jj)]
    need(np.max(abs(repeated(report)-x['seen']))<1.e-6,'Delayed force sample')
    first=arm.first(report>=item.trigger)
    plan=np.r_[0.,a.planned(item)[9::10]][:len(jj)]
    quantum=math.tau/65536.
    words=[]
    for joint in arm.AXES:
        # At task j read the word generated at j-10, before that electrical update.
        q=t[joint+'_q']
        words.append(np.rint(np.where(jj>=11,q[np.maximum(jj-11,0)],0.)/quantum)*quantum)
    hand=400.*words[0]+160.*words[1]
    blockage=arm.first(reconstruct(hand,plan*480.,item.percent)) if item.check_motion else -1
    decision=min((n for n in (blockage,first) if n>=0),default=-1)
    reason='none' if decision<0 else ('force' if first==decision else 'motion')
    k=decision*10 if decision>=0 else -1
    need(np.array_equal(x['latch'],np.where(np.arange(item.frames)>=k,k,-1)),
         f'Progress time {item.label} expected {k} observed {x["latch"][-1]}')
    for key,q,ratio in zip(('h','e'),words,(1.,.5),strict=True):
        goal=ratio*plan
        if k>=0:goal[decision:]=q[decision]-item.retreat_mm*ratio/480.
        need(np.max(abs(repeated(goal)-x[key]))<1.e-10,'Withdrawal command')
    return k,reason


def score(item,t,veto,stream,obs,x,u):
    r=a.contact.shaft.score(item,t,veto,stream,obs)
    z,v,_,_=a.contact.motion(item,t)
    stop,reason=audit(item,t,x,z,v)
    begin=arm.first(t['force']>0.)
    peak=int(t['force'].argmax()) if begin>=0 else -1
    gap,drag=f.verify_energy(item,t,u)
    return rounded(dict(case=item.label,profile=item.profile,check_motion=int(item.check_motion),
        percent=item.percent,wall_mm=item.height_mm,stiffness_N_m=item.barrier,load_kg=item.load,delay_ms=.5*item.delay,
        gain=item.multiplier,clearance_deg=item.clearance,primary_Nm_rad=item.primary,band_Hz=item.band_hz,
        fingers=item.fingers,model_fingers=item.body(True).fingers,steps=item.steps,frames=item.frames,
        approach_ms=(item.frames-900)*.05,contact=begin,latch=stop,reason=reason,peak=peak,
        lag_ms=(stop-begin)*.05 if begin>=0 and stop>=0 else '',peak_ms=(peak-begin)*.05 if peak>=0 else '',
        reported_N=float(x['seen'].max()),pulse_Ns=float(np.sum(t['force']))*arm.DT,
        late_N=float(np.mean(t['force'][-100:])),balance_check_J=gap,friction_J=drag,
        **{k:r[k] for k in ('H_peak_A','arm_peak_A','H_stop','arm_stop','H_flags','arm_flags',
        'H_max_residual','arm_max_residual','force_N','depth_mm','net_J','balance_J','tip_top_mm','tip_z_mm')}))


def check(rows):
    lookup={r['case']:r for r in rows}
    need(len(rows)==len(lookup) and list(lookup)==[t.label for t in cases()],'Progress inventory')
    with (EVIDENCE/'approach-results.csv').open() as source:
        old={r['case']:r for r in csv.DictReader(source)}
    for speed in ('slow','sweep'):
        for test,key in (('old','missing'),('seen','24')):
            current,prior=lookup[speed+'_'+test],old[speed+'_'+key]
            need(all(abs(current[k]-float(prior[k]))<1.e-6 for k in
                ('contact','latch','H_stop','arm_stop','force_N','late_N','pulse_Ns','net_J')),
                 'Original approach changed')
        need(lookup[speed+'_blind']['reason']=='motion','Failed to see obstruction')
        need(lookup[speed+'_clear']['latch']==-1,'False indication in nominal motion')
    need(all(r['balance_check_J']<2.e-8 and r['balance_J']<2.e-4 for r in rows),'Energy balance')


def verify(record=False):
    suite=list(cases())
    notes=dict(packets=[],inputs={k:digest(HERE/k) for k in ('progress.py','approach.py','routed_arm.py',
           'flex_arm.py','contact_stop.py','evidence/approach-results.csv')},reference=analytic())
    rows,series=[],[]
    with fixture() as (wd,tool,build):
        notes['build']=build
        for i in range(0,len(suite),3):
            batch=suite[i:i+3]
            signals,entry=f.packet(wd,tool,batch)
            notes['packets'].append(entry)
            for item,values in zip(batch,signals,strict=True):
                row=score(item,*values)
                rows.append(row)
                if item.label in SELECT:
                    for z in f.display(item,*values):
                        z.pop('H_target')
                        z.pop('arm_target')
                        series.append(z)
                print(item.label,*(row[k] for k in ('contact','reason','lag_ms','H_stop','arm_stop',
                      'force_N','late_N','pulse_Ns')),flush=True)
    check(rows)
    need({r['case'] for r in series}==set(SELECT),'Progress traces')
    notes.update(cases=len(suite),calls=sum(t.frames*4 for t in suite))
    f.write('progress',record,notes,results=rows,traces=series)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(**vars(p.parse_args()))
