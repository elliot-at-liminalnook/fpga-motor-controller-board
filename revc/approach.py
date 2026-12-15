"""Reach any of five uncertain contact locations without relying on the wall position."""
import argparse
from dataclasses import dataclass
import math
import subprocess as sp

import numpy as np

from . import routed_arm as routed, native
from .held import HERE,need,digest
from .baseline import rounded

f=routed.f
arm,contact=f.arm,f.contact
SPEEDS={'fast':(1940,1.,0),'short':(3000,.67,0),'sweep':(1940,1.,4240),'slow':(1940,1.,6800)}
WALLS=(12,18,24,30,36)
SELECT=('fast_24','short_24','short_30','sweep_12','sweep_24','sweep_36','slow_24','slow_36',
        'sweep_slow_sensor','slow_slow_sensor','sweep_rigid','slow_rigid','sweep_missing')
HEADER='plant/search.hpp'


@dataclass(frozen=True)
class Run(routed.Run):
    profile:str='sweep'
    strategy:int=2

    @property
    def cruise(self):return SPEEDS[self.profile][2]

    @property
    def frames(self):return 400+(self.cruise or self.travel)+500

    def line(self):
        need(self.profile in SPEEDS and (self.travel,self.scale)==SPEEDS[self.profile][:2]
             and self.strategy in (0,1,2) and self.layout=='region' and self.cut<0,
             'Approach setup')
        return super().line().rstrip()+f' {self.cruise} {400 if self.cruise else 0}\n'


def make(tag,profile,height=24,**data):
    need(profile in SPEEDS,'Approach profile')
    travel,scale,duration=SPEEDS[profile]
    return Run(tag,profile=profile,travel=travel,scale=scale,height_mm=float(height),**data)


def cases():
    for profile in SPEEDS:
        for h in WALLS:
            yield make(f'{profile}_{h}',profile,h)
    for name in ('sweep','slow'):
        for key,kw in (('rigid',dict(barrier=1.e5)),('weight',dict(load=.25,model_load=0.)),
                       ('slow_sensor',dict(delay=8)),('missing',dict(multiplier=0.)),
                       ('both',dict(delay=8,barrier=1.e5)),('slack',dict(clearance=.15)),
                       ('soft_axis',dict(primary=12000.)),('fine',dict(steps=2)),
                       ('park',dict(strategy=1)),('high',dict(trigger=12.))):
            yield make(name+'_'+key,name,**kw)


def patch(wd):
    f.patch(wd)
    f.bench.patch(wd,'arm_trial.cpp',
        ('#include "../plant/flex_arm.hpp"','#include "../plant/flex_arm.hpp"\n#include "../plant/search.hpp"'),
        ('    HandStop touch;', '    Approach explore;\n    HandStop touch;'),
        ('        e.rate=h.rate;', '        explore.configure(std::cin);\n        e.rate=h.rate;'),
        ('        touch.update(j,arm,','        explore.update(j,a,b);\n        touch.update(j,arm,'))


def fixture():return f.w.fixture(patch,(*f.EXTRA,HEADER))


def analytical():
    exe,meta=native.compile_native('approach',HERE/'test/search.cpp',
                                      [HERE/HEADER,HERE/'plant/servo.hpp'])
    meta['reference']=sp.check_output([str(exe)],text=True).strip()
    need(meta['reference']=='12 integrated references','Profile reference')
    return meta


def planned(t):
    # Simpson's rule integrates each cubic velocity interval independently.
    if not t.cruise:return arm.reference(t.frames,.08*t.scale,t.travel)[0]
    n=np.arange(t.frames)-arm.START
    def v(k):
        x=np.minimum(k,t.cruise-k)/400.
        s=np.clip(x,0.,1.)
        return .08/((t.cruise-400)*arm.DT)*(3*s*s-2*s**3)
    return np.cumsum(arm.DT/6.*(v(n)+4.*v(n+.5)+v(n+1)))


def independent(item,t,x,z,v):
    # Validate the input impulse, quantization, delay, latching and measured
    # fallback exactly as in contact_stop. Use an independent integrated plan.
    n=item.frames
    at=np.arange(n)//10*10
    prior=np.maximum(0,at-1)
    depth=z[prior]-item.height_mm*.001
    mag=np.where((at>0)&(depth>0.),item.barrier*depth+18.*np.maximum(0.,v[prior]),0.)
    need(np.max(abs(mag-x['force']))<2.e-6,'Force time')
    raw=np.floor(np.clip(mag*item.multiplier+item.offset_N,0.,item.full_N)*20.+.5)/20.
    k=at-10*item.delay
    seen=np.where(k>=0,raw[k],0.)
    need(np.max(abs(seen-x['seen']))<1.e-6,'Force transfer')
    latch=arm.first(seen>=item.trigger) if item.strategy else -1
    active=(at>=latch)&(latch>=0)
    need(np.array_equal(np.where(active,latch,-1),x['latch']),'Unexpected contact response')
    aim=planned(item)
    for key,tag,scale in [('H','h',1.),('arm','e',.5)]:
        ref=np.where(at>0,aim[prior]*scale,0.)
        if latch>=0:
            q=t[key+'_q'][latch-11] if latch>=11 else 0.
            units=math.tau/65536.
            retreat=item.retreat_mm*.001/.48 if item.strategy==2 else 0.
            ref[active]=round(q/units)*units-retreat*scale
        need(np.max(abs(x[tag]-ref))<1.e-10,'Unexpected motion target')
    return latch


def score(item,t,veto,stream,obs,x,u):
    base=contact.shaft.score(item,t,veto,stream,obs)
    z,v,_,_=contact.motion(item,t)
    at=independent(item,t,x,z,v)
    hit=arm.first(t['force']>0.)
    gap,drag=f.verify_energy(item,t,u)
    peak=int(t['force'].argmax()) if hit>=0 else -1
    return rounded(dict(case=item.label,profile=item.profile,reach_ms=(item.frames-900)*.05,
        frames=item.frames,step=item.steps,wall_mm=item.height_mm,wall_N_m=item.barrier,
        weight_kg=item.load,primary_Nm_rad=item.primary,clearance_deg=item.clearance,
        delay_ms=item.delay*.5,threshold_N=item.trigger,gain=item.multiplier,approach_max_m_s=float(v.max()),
        contact=hit,latch=at,hit_ms=(hit-400)*.05 if hit>=0 else '',
        arrival_m_s=float(v[hit-1]) if hit>0 else '',peak=peak,reported_N=float(x['seen'].max()),
        peak_ms=(peak-hit)*.05 if peak>=0 else '',pulse_Ns=float(np.sum(t['force']))*arm.DT,
        late_N=float(np.mean(t['force'][-100:])),balance_check_J=gap,friction_J=drag,
        **{k:base[k] for k in ('H_peak_A','arm_peak_A','H_stop','arm_stop','H_flags','arm_flags',
        'H_max_residual','arm_max_residual','H_spare','arm_spare','force_N','depth_mm','net_J',
        'balance_J','tip_top_mm','tip_z_mm')}))


def check(rows):
    d={r['case']:r for r in rows}
    need(len(rows)==len(d) and list(d)==[t.label for t in cases()],'Coverage')
    for speed in ('sweep','slow'):
        need(d[speed+'_missing']['latch']==-1 and d[speed+'_missing']['force_N']>0.,
             'Unseen wall')
        for mm in WALLS:
            r=d[f'{speed}_{mm}']
            need(0<=r['contact']<=r['latch'],'Missed wall')
        a,b=d[speed+'_24'],d[speed+'_fine']
        need(abs(a['force_N']-b['force_N'])<2.,'Check impact resolution')
    need(d['short_36']['contact']==-1,'Unreachable wall')


def verify(record=False):
    suite=list(cases())
    notes=dict(packets=[],inputs={k:digest(HERE/k) for k in ('routed_arm.py','flex_arm.py','approach.py',
         'contact_stop.py','arm_witness.py','shaft_word.py','arm_trial.py')},reference=analytical())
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
                        # The arm rig also carries an unused fixed trajectory
                        # for checking time alignment. Omit it from the view.
                        z.pop('H_target')
                        z.pop('arm_target')
                        series.append(z)
                print(item.label,*(row[k] for k in ('contact','latch','H_stop','arm_stop',
                      'force_N','reported_N','late_N','net_J')),flush=True)
    check(rows)
    need({r['case'] for r in series}==set(SELECT),'Approach traces')
    notes.update(cases=len(suite),calls=sum(4*r.frames for r in suite))
    f.write('approach',record,notes,results=rows,traces=series)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(**vars(p.parse_args()))
