"""Compare sensed current with the actual model winding on the Arm drive."""
import argparse
import math
from dataclasses import dataclass,replace
from . import m4drive as m,m4run,ranges
from .baseline import save,tab,rounded
from .held import WORK,HERE,EVIDENCE,canonical,need,digest,data_hash

AMP=1.e9/(math.tau*1.1e6)
SHUNT={'P':.003,'arm':.001,'H':.0005}
HALL_LIMIT={'P':10.3,'arm':48.,'H':96.}
EXTRA=(*m.BASE,'m4/live.cpp','m4/front.hpp','plant/inline.hpp')
AUDIT=('edges holds skipped closer_3us during samples_total hold_error_A '
       'sensor_peak_A beyond_primary beyond_other cancellation_error_A active_frames backup_peak_A').split()


@dataclass(frozen=True)
class Test:
    run:m.Run
    mode:int=1
    wait:float=1000.
    rearm:float=3000.
    nH:float=0.
    tune:float=0.  # 1 = exact cancellation in the ideal input filter
    noise:float=0. # Fraction of estimated input noise
    witness:float=0.
    adc:float=0.   # RMS in ADC codes
    offset:float=0.
    gain:float=1.
    ref:float=1.
    follows:int=0
    seed:int=932514
    other_lag:float=0.
    other_density:float=130.e-6
    other_offset:float=0.
    other_gain:float=1.
    other_nH:float=0.
    other_tune:float=0.
    other_limit:float=0.
    conductor:float=0.

    @property
    def R(self):return SHUNT[self.run.motor]

    @property
    def pole(self):return self.tune*self.nH/self.R

    @property
    def scale(self):return self.R*50.*(1. if self.run.motor=='P' else .66)

    @property
    def primary_limit(self):
        # Use the smaller magnitude of the two limits for each path.
        return (1.45 if self.run.motor=='P' else 2.30)/(self.R*50.)

    @property
    def name(self):return self.run.name

    def sigmas(self):
        return (self.noise*39.e-9/self.R/math.sqrt(4.e-9*self.run.lag),
                self.witness*self.other_density/math.sqrt(4.e-9*(self.other_lag or 500.)))

    def line(self):
        line=self.run.line().split()
        part=self.run.motor
        need(self.run.test in ('ok','half','common','invert') and self.run.feed==2 and self.run.gain==1. and
             not (self.run.noise or self.run.inl or self.run.bias or any(self.run.zero)) and
             float(line[16])==ranges.PROF[part]['shunt'],'Fixture conflict')
        need(self.run.lag>0 and self.mode in (0,1,2) and self.nH>=0. and self.tune>=0.
             and self.rearm>self.wait>=0 and 0<self.seed<2**32 and self.follows in (0,1),
             'Invalid front end')
        need(self.other_lag>=0. and self.other_density>0. and self.other_gain>0. and
             self.other_nH>=0. and self.other_tune>=0. and self.conductor>=0.
             and (not self.other_nH or self.other_lag>0.),'Secondary scaling')
        line[15]=str(float(line[15])+self.conductor)
        line[16]=str(self.R)
        line.extend(map(str,[self.mode,self.wait,self.rearm,self.nH,self.pole,self.scale,
                       *self.sigmas(),self.adc,self.offset,self.gain,self.ref,self.primary_limit,
                       self.other_limit or HALL_LIMIT[part],self.follows,self.seed,self.other_lag,
                       self.other_offset,self.other_gain,self.other_nH,
                       self.other_nH*self.other_tune/self.R]))
        return ' '.join(line)+'\n'

    def summary(self,frames,raw):
        row=self.run.summary(frames)
        need(len(raw)==len(AUDIT),'Receiver audit fields')
        # Keep counts as integers, including 0. The state at stop and all
        # waveform values remain independently available in the trace.
        stats={k:float(x) if k.endswith('_A') else int(x) for k,x in zip(AUDIT,raw,strict=True)}
        need(stats['samples_total']==len(frames)*self.run.n*3 and
             stats['holds']+stats['skipped']==(stats['edges'] if self.mode else 0)
             and stats['active_frames']==row['last_on']+1,'ADC accounting')
        normal=row['stop_frame']<0 and row['analog_frame']<0
        linear=(not stats['beyond_primary'] and not stats['beyond_other'] and
                stats['sensor_peak_A']*self.gain+abs(self.offset)<self.primary_limit and
                stats['backup_peak_A']*self.other_gain+abs(self.other_offset)<
                (self.other_limit or HALL_LIMIT[self.run.motor]))
        amp,hall=self.sigmas()
        tol={'P':.002,'H':.02}.get(self.run.motor)
        result=('stop' if not normal else 'range' if not linear else
                'unscored' if tol is None else
                'mean-in' if abs(row['error_A'])<=tol+.005*abs(row['target_A']) else 'mean-out')
        return rounded(dict(**row,**stats,grade=result,shift_us=self.run.shift/168.,
                    angle_deg=self.run.angle,steps=self.run.steps,R_mohm=self.R*1000,
                    hold_model=self.mode,hold_ns=self.wait,rearm_ns=self.rearm,
                    transfer_nH=self.nH,compensation_ns=self.pole,mV_A=self.scale*1000.,
                    sigma_shunt_A=amp,sigma_other_A=hall,sigma_codes=self.adc,offset_A=self.offset,
                    gain=self.gain,ADC_ratio=self.ref,tracks=self.follows,seed=self.seed,
                    backup_lag_ns=self.other_lag or 500.,backup_gain=self.other_gain,
                    backup_offset_A=self.other_offset,backup_nH=self.other_nH,
                    backup_tune=self.other_tune,extra_mohm=self.conductor*1000.))


def execute(batch,tag='front'):
    # Bound each simulation's log and timeout. Keep a separate hash for
    # every input and result. Only the summary belongs in version control.
    rows=[]
    logs=[]
    with m4run.test_program('inline.cpp',EXTRA) as (wd,tool,info):
        for start in range(0,len(batch),60):
            chunk=batch[start:start+60]
            data=''.join(t.line() for t in chunk)
            (wd/'cases').write_text(data)
            raw=tool('bash','-ec','exec ./simulation <cases')
            lines=iter(raw.splitlines())
            for t in chunk:
                frames=[]
                for _ in range(t.run.frames):
                    label,*v=next(lines).split()
                    need(label==t.name and len(v)==len(m.KEYS),'Frame identity')
                    frames.append(dict(zip(m.KEYS,map(float,v),strict=True)))
                label,*v=next(lines).split()
                need(label==t.name,'Lost case')
                rows.append(t.summary(frames,v))
            need(next(lines,None) is None,'Unexpected output')
            logs.append(dict(begin=start,count=len(chunk),stimulus=data_hash(data.encode()),
                             response=data_hash(raw.encode())))
            (WORK/f'{tag}-{start}.txt').write_text(raw)
            (WORK/f'{tag}.csv').write_text(tab(rows))
            print(tag,len(rows),'cases',sum(r['grade']=='stop' for r in rows),'stops',flush=True)
    info.update(logs=logs,recipe={k:digest(HERE/k) for k in
                    ('frontend.py','m4run.py','m4drive.py','ranges.py','stage.py')},
                    jobs=digest(ranges.stage.PROFILES))
    return rows,info


def drive(motor,label,carrier,kind,option='spread',speed=1.,angle=38.,steps=1):
    p=ranges.PROF[motor]
    request={'pos':ranges.TINY[motor],'neg':-ranges.TINY[motor],'zero':0.,
             'work':p['continuous'],'peak':p['peak']}[kind]
    step=m.PULSE/m.TICKS
    size=round(math.tau*step/(p['speed']*abs(speed)*7*p['gear'])) if speed else 260
    velocity=math.copysign(math.tau*step/(size*7*p['gear']),speed) if speed else 0.
    n,shift={'spread':(7,1680),'middle':(carrier*2,2100),
             'later':(carrier*2,2076),'earlier':(carrier*2,2124)}[option]
    return m.Run(motor,label,request,velocity,n=n,carrier=carrier,shift=shift,steps=steps,
                 frames=200+size,tail_n=size,angle=angle,feed=2,lag=AMP)


def trials():
    for c in (3,5):
        for k in ('zero','pos','neg','work','peak'):
            for s in ('spread','middle','later'):
                name=f'{c}_{k}_{s}'
                for mode in (0,1,2):
                    yield Test(drive('H',f'timing_{name}_{mode}',c,k,s),mode)
                yield Test(drive('H',f'rearm_{name}',c,k,s),rearm=4000.)
                if k in ('work','pos'):
                    for speed in (.5,2.,0.,-1.):
                        yield Test(drive('H',f'speed_{name}_{speed}',c,k,s,speed))
            for s in ('spread','middle'):
                for value in (.1,.5,1.,2.9):
                    for ratio in (0.,.8,1.,1.2):
                        if k not in ('pos','work') and (ratio!=0. or value not in (.5,2.9)):continue
                        label=f'L_{c}_{k}_{s}_{value}_{ratio}'
                        yield Test(drive('H',label,c,k,s),nH=value,tune=ratio)
                if k in ('work','pos','peak'):
                    yield Test(drive('H',f'fine_{c}_{k}_{s}',c,k,s,steps=4))
    for part in SHUNT:
        r=SHUNT[part]
        for k in ('pos','work','zero'):
            for speed in (0.,1.):
                for key,args in [
                      ('nominal',{}),('offset',dict(offset=10.e-6/r)),
                      ('hot',dict(offset=6.e-6/r,gain=1.00006+(.0045 if part=='P' else .006))),
                      ('ref',dict(ref=.99)),('tracking',dict(ref=.99,follows=1)),
                      ('noise',dict(noise=1.,witness=1.,adc=.5)),
                      ('quiet',dict(noise=1.,adc=.5)),
                      ('witness',dict(witness=1.))]:
                    t=drive(part,f'accuracy_{key}_{k}_{speed}',3,k,speed=speed)
                    yield Test(t,**args)


def verify(record=False):
    tests=list(trials())
    need(len(tests)==len({t.name for t in tests}),'Repeated ADC experiment')
    rows,info=execute(tests)
    need(len(rows)==len(tests),'Dropped front end')
    for x,r in zip(tests,rows,strict=True):
        if x.tune==1. or x.nH==0.:
            if x.mode!=2:
                need(r['cancellation_error_A']<1.e-8,'Ideal cancellation '+x.name)
    by={r['case']:r for r in rows}
    checked=0
    for r in rows:
        name=r['case']
        if '_fine_' not in name:continue
        coarse=by[name.replace('_fine_','_timing_')+'_1']
        need(coarse['grade']==r['grade'] and coarse['stop_frame']==r['stop_frame'] and
             abs(coarse['mean_A']-r['mean_A'])<.005 and abs(coarse['peak_A']-r['peak_A'])<.15,
             'Receiver mesh '+name)
        checked+=1
    need(checked==12 and len(rows)==476,'Receiver case count')
    for c in (3,5):
        prefix=f'H_timing_{c}_'
        a=by[prefix+'pos_spread_0']
        b=by[prefix+'pos_spread_1']
        need(a['grade']=='mean-in' and b['grade']=='mean-out' and abs(b['error_A'])>.07
             and a['during']==0 and b['during']>500,'Review stale reading')
        need(by[prefix+'neg_spread_1']['mean_A']>0. and by[prefix+'pos_middle_1']['mean_A']<0.,
             'Review reversal challenges')
    table=tab(rows)
    info.update(report=data_hash(table.encode()))
    save(EVIDENCE/'frontend.csv',table,record)
    save(EVIDENCE/'frontend.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
