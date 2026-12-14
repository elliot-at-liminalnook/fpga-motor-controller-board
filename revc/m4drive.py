"""Feed real Thumb controller outputs back through a moving three-phase plant."""
from dataclasses import dataclass,replace
from statistics import fmean,pstdev
import argparse
import math
from . import m4run,ranges
from .held import WORK,HERE,EVIDENCE,need,canonical,digest,data_hash
from .baseline import rounded,tab,save

KEYS='frame q d squares dc peak sensed field instructions fault trip active request_uA a b c'.split()
PULSE=168.e6
TICKS=8400
ADC=42.e6
BASE=('plant/motor.hpp','plant/charge.hpp')
MODES=('ok','flip','step','reversal','freeze','half','common','invert','repeat','lost','disable','rail')


@dataclass(frozen=True)
class Run:
    motor:str='H'
    label:str='counts'
    request:float=30.
    speed:float=12.
    test:str='ok'
    n:int=12
    carrier:int=3
    shift:int=1344
    steps:int=1
    strength:float=.31
    angle:float=0.
    lag:float=150.
    noise:float=0.
    inl:float=0.
    bias:float=0.
    zero:tuple=(0.,0.,0.,0.,0.)
    gain:float=1.
    feed:int=1
    frames:int=460
    tail_n:int=260
    origin:int=120

    @property
    def name(self):return f'{self.motor}_{self.label}'
    def line(self):
        need(self.test in MODES and self.feed in (0,1,2) and self.origin+30<self.frames
             and 3<=self.n<=20 and TICKS%(self.n*4)==0 and self.shift%4==0 and
             self.shift>TICKS/(self.n*2) and self.carrier in (3,5),'Clock or test problem')
        need(len(self.zero)==5 and all(math.isfinite(y) for y in self.zero),'Calibration data')
        d=ranges.Rig(self.motor).params()
        need(abs(self.request)<=d['peak'] and abs(self.speed)<=50.,'Unsafe test command')
        inputs=[self.name,self.test,self.frames,self.origin,self.carrier,self.n,self.shift,
           self.steps,*(d[k] for k in 'volts R L_uH Kt gear eff J wire shunt Ron nF drop delay_ns span peak'.split()),
           self.speed,self.request,self.strength,self.angle,self.lag,self.noise,self.inl,self.bias,
           self.gain,self.feed,*self.zero]
        return ' '.join(map(str,inputs))+'\n'

    @property
    def slack(self):
        # The window ends on the last sample-and-hold event. Keep 13
        # converter clocks for 12.5 cycles of successive approximation.
        return TICKS-4*math.floor((self.n-.5)*TICKS/(self.n*4)+.5)+self.shift-13*4

    def summary(self,rows):
        need(len(rows)==self.frames and all(j==r['frame'] for j,r in enumerate(rows)),'Lost record')
        def failure(k):return next((int(r['frame']) for r in rows if r[k]),-1)
        tail=rows[max(self.frames-self.tail_n,self.origin+15):]
        q=[r['q'] for r in tail]
        seen=[r['sensed'] for r in tail]
        level=fmean(q)
        cost=max(int(r['instructions']) for r in rows)
        requested=tail[-1]['request_uA']/1.e6
        late=failure('fault')
        over=failure('trip')
        peak=max(r['peak'] for r in rows)
        overrun=max(abs(r['q']-r['request_uA']/1e6) for r in rows)
        rise=max(abs(r['q']) for r in rows[27:87])
        budget=self.slack
        # Ignore the step itself when reporting the time at which a sustained
        # result first reaches 90 percent. Only apply to a clean step.
        t90=overshoot=''
        if self.test=='step':
            section=rows[self.origin:]
            t90=next((50.*(j+1) for j,v in enumerate(section) if v['q']>=.9*self.request),'')
            overshoot=100*(max(v['q'] for v in section)/self.request-1.)
        return rounded(dict(case=self.name,motor=self.motor,test=self.test,target_A=requested,
            speed_rad_s=self.speed,carrier_kHz=self.carrier*20,samples=self.n,feed=self.feed,
            mean_A=level,error_A=level-requested,seen_A=fmean(seen),d_A=fmean(r['d'] for r in tail),
            lo_A=min(q),hi_A=max(q),ripple_pp_A=max(q)-min(q),frame_rms_A=pstdev(q),
            waveform_rms_A=math.sqrt(max(0.,fmean(r['squares'] for r in tail)-level**2)),
            dc_A=fmean(r['dc'] for r in tail),peak_A=peak,
            peak_late_A=max(r['peak'] for r in rows[self.origin:]),
            stop_frame=late,stop_flags=int(rows[-1]['fault']),analog_frame=over,
            rise_peak_q_A=rise,worst_q_error_A=overrun,step90_us=t90,overshoot_pct=overshoot,
            last_on=int(max(r['frame'] for r in rows if r['active'])),
            frame_count=len(rows),max_instructions=cost,budget_cycles=self.slack,
            raw_cycles_per_instruction=budget/cost,usable_CPI_at_300=(budget-300)/cost,
            current_midpoint_age_us=25.+self.shift/168.+self.lag/1000.))


def execute(batch):
    data=''.join(c.line() for c in batch)
    with m4run.test_program('live.cpp',BASE) as (wd,tool,info):
        (wd/'cases').write_text(data)
        raw=tool('bash','-ec','exec ./simulation <cases')
    lines=iter(raw.splitlines())
    traces={}
    for case in batch:
        frames=[]
        need(case.name not in traces,'Duplicate test '+case.name)
        for _ in range(case.frames):
            label,*v=next(lines).split()
            need(label==case.name and len(v)==len(KEYS),'Trace changed')
            frames.append(dict(zip(KEYS,map(float,v),strict=True)))
        traces[case.name]=frames
    need(next(lines,None) is None,'Unexpected rows')
    info.update(stimulus=data_hash(data.encode()),raw=data_hash(raw.encode()),
                recipe=digest(HERE/'m4drive.py'),regimes=digest(ranges.stage.PROFILES))
    return traces,info,raw


def trials():
    yield Run()
    yield Run(label='timed',feed=2)
    yield Run(label='basic',feed=0)
    for m in ('P','arm','H'):
        p=ranges.PROF[m]
        span=p['speed']*p['gear']*7*50.e-6
        size=round(math.tau/span)
        speed=p['speed']*(math.tau/(span*size))
        regular=Run(m,'normal',request=p['continuous'],speed=speed,feed=2,
                    frames=200+size,tail_n=size)
        yield regular
        yield replace(regular,label='maximum',request=p['peak'])
        yield replace(regular,label='locked',speed=0.)
        tiny=ranges.TINY[m]
        for label,demand in [('gentle',tiny),('back',-tiny),('zero',0.)]:
            yield replace(regular,label=label,request=demand)
            yield replace(regular,label=label+'_still',speed=0.,request=demand)
        for feed in (0,1,2):
            yield replace(regular,label='turn'+str(feed),feed=feed,test='reversal',request=0.)
        yield replace(regular,label='flip',test='flip')
        yield replace(regular,label='step',test='step',speed=0.)
        yield replace(regular,label='freeze',test='freeze',request=0.)
        for key,attrs in [('bias',dict(bias=1)),('gain',dict(gain=.995)),
                          ('distorted',dict(inl=1.7)),('noise',dict(noise=1.5)),
                          ('slow',dict(lag=800.))]:
            yield replace(regular,label=key,request=tiny,**attrs)
        for n in (6,7,10,12,14,15,20):
            yield replace(regular,label=f'low{n}',request=tiny,n=n,angle=38.)
    for test in ('half','common','invert','repeat','lost','rail','disable'):
        yield Run(label=test,feed=2,test=test,request=15.)
    for carrier in (3,5):
        for n in (4,5,6,7,10,12,14,15,20):
            yield Run(label=f'load{carrier}_{n}',request=30.,n=n,feed=2,carrier=carrier)
    for shift in (1024,1344,1680,2100):
        yield Run(label=f'phase{shift}',feed=2,shift=shift,request=0.)
    yield Run(label='timed_fine',feed=2,steps=4)
    yield Run(label='full',feed=2,request=60.)
    yield Run(label='full_fine',feed=2,request=60.,steps=4)


def validate(rows):
    by={r['case']:r for r in rows}
    need(len(by)==len(rows)==len(list(trials())),'Incomplete Arm cases')
    need(by['H_counts']['ripple_pp_A']>3.0 and by['H_timed']['ripple_pp_A']<.5,
         'Velocity quantization regression')
    for key in ('H_half','H_invert','H_lost','H_repeat','H_rail','H_disable','H_freeze'):
        row=by[key]
        need(120<=row['stop_frame']<=122 and row['last_on']==row['stop_frame'],
             'Missing digital stop '+key)
    need(by['H_common']['stop_frame']==-1 and by['H_common']['mean_A']>27.,
         'Revisit shared current failure')
    for m in ('P','arm','H'):
        r=by[m+'_locked']
        need(r['stop_frame']==-1 and abs(r['error_A'])<=.0025*abs(r['target_A']),
             'Stationary current balance '+m)
    for name in ('H_timed','H_full'):
        need(abs(by[name]['mean_A']-by[name+'_fine']['mean_A'])<.01 and
             abs(by[name]['peak_A']-by[name+'_fine']['peak_A'])<.2,
             'Check convergence '+name)


def verify(record=False):
    batch=list(trials())
    traces,info,raw=execute(batch)
    (WORK/'m4trace.txt').write_text(raw)
    rows=[x.summary(traces[x.name]) for x in batch]
    (WORK/'m4summary.csv').write_text(tab(rows))
    print('Arm replay',len(rows),'cases',sum(v['frame_count'] for v in rows),'calls',
          'highest count',max(v['max_instructions'] for v in rows),
          'digital stops',[r['case'] for r in rows if r['stop_frame']!=-1],flush=True)
    validate(rows)
    table=tab(rows)
    info.update(report=data_hash(table.encode()),kernel_runner=digest(HERE/'m4run.py'))
    save(EVIDENCE/'m4drive.csv',table,record)
    save(EVIDENCE/'m4drive.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
