"""Measure delivered torque at the far side of a simulated mechanism."""
from dataclasses import dataclass,replace
import math
import argparse
import subprocess as sp
from . import native,ranges,effort
from .elastic import Mechanics
from .held import HERE,EVIDENCE,WORK,need,canonical,digest,data_hash
from .baseline import tab,rounded,save

KINDS=('direct','soft_command','force','angle','rapid','deflection','inferred','inferred_ac')
OPTIONS={c.name:c for c in effort.choices() if c.name in KINDS}
FAULTS=('ok','gain','joint_gain','disconnect','invert','stuck','both_stuck','break')
SUMMARY=('peak_Nm max_link_Nm peak_A stretch_rad raw_Nm damping_Nm clipped first_clip clipped_late '
         'voltage_steps overrange_steps stale stop age_min age_max energy_error_J work_J resistive_J '
         'actuated_peak_Nm samples motion_tick observer_tick mismatch_ratio mismatch_Nm '
         'uncertainty_Nm limited_updates excess_Nm').split()
SIGNALS=('output','link','motor','request','measured')
TRACE='k demand_Nm command_Nm initial_A reaction_Nm link_Nm sensed_Nm estimated_Nm damper_Nm angle_rad output_rad age_s stop'.split()
FILES=tuple('plant/'+k+'.hpp' for k in ('effort','link','loadcell','servo','torque_guard'))


@dataclass(frozen=True)
class Trial:
    motor:str='H'
    method:str='direct'
    tag:str='model'
    bits:int=0
    drive_hz:float=1000.
    link_hz:float=175.
    damping:float=.12
    gap:float=0.
    fixture:float=0.
    load:float=1.
    rotor:float=1.
    friction:bool=False
    drag:float=0.
    noise:float=0.
    zero:float=0.
    force_gain:float=1.
    motor_gain:float=1.
    current_step:float=0.
    reaction:bool=False
    frequency:float=50.
    amplitude:float=.20
    weight:float=0.
    pull:float=0.
    steps:int=18
    fault:str='ok'
    trace:int=0
    guard:int=0
    window:int=18
    offset_budget:float=1.
    gain_budget:float=.01
    inertia_uncertainty:float=.1
    friction_budget:float=0.

    @property
    def name(self):return '_'.join((self.motor,self.method,self.tag))
    @property
    def p(self):return ranges.PROF[self.motor]
    @property
    def scale(self):return self.p['gear']*self.p['kt']*self.p['eff']
    @property
    def rating(self):return self.p['continuous']*self.scale
    @property
    def tiny(self):return ranges.TINY[self.motor]/self.p['continuous']
    def line(self):
        need(self.motor in ('P','arm','H') and self.method in KINDS and self.fault in FAULTS
             and self.name.isidentifier() and 0<=self.trace<=100,'Invalid effort case')
        d=self.p
        c=OPTIONS[self.method]
        p=c.mode
        # The arm uses a synthetic intermediate scale. The two other
        # scales match the previous contact-sensor comparison.
        span,sensitivity={'P':(1.,3000.),'arm':(15.,300.),'H':(50.,100.)}[self.motor]
        r=ranges.Rig(self.motor).params()
        resistance=r['R']+r['shunt']+r['wire']+r['Ron']
        noise_bound=6*.37/sensitivity
        flat=self.offset_budget*(noise_bound+.00025*d['span']*d['kt']*d['gear'])
        values=(self.name,KINDS.index(self.method),self.bits,d['inertia'],d['kt'],d['gear'],
                d['peak'],d['eff'] if self.friction else 1.,resistance,d['L'],d['bus'],
                self.drag*self.rating,self.drive_hz,self.link_hz,self.damping,math.radians(self.gap),
                self.fixture,self.load,self.rotor,span,sensitivity,self.noise,self.zero,
                p.kp,p.ki_hz,c.filter_hz or 90.,p.damper,p.velocity,p.bleed,
                self.force_gain,self.motor_gain,self.current_step,int(self.reaction),self.guard,self.window,
                d['eff'],flat,self.gain_budget,self.inertia_uncertainty,self.friction_budget,self.frequency,
                self.amplitude*self.rating,self.weight*self.rating,self.pull*self.rating,
                self.steps,self.fault,self.trace)
        return ' '.join(map(str,values))+'\n'

    def read(self,words):
        vals=list(map(float,words))
        need(len(vals)==len(SUMMARY)+5*len(SIGNALS) and all(map(math.isfinite,vals)),
             'Missing or invalid torque data '+self.name)
        diagnostics=dict(zip(SUMMARY,vals[:len(SUMMARY)],strict=True))
        demand=self.rating*self.amplitude
        row=dict(case=self.name,motor=self.motor,method=self.method,variation=self.tag,
                 fault=self.fault,guard=self.guard,window=self.window,bits=self.bits,tone_Hz=self.frequency,
                 amplitude_Nm=demand,load_Nm=self.weight*self.rating,
                 fixture_Hz=self.fixture,play_deg=self.gap,drag_Nm=self.drag*self.rating,
                 gear_loss=int(self.friction),steps=self.steps,**diagnostics)
        for index,label in enumerate(SIGNALS):
            where=len(SUMMARY)+index*5
            mean,a,b,power,peak=vals[where:where+5]
            swing=math.hypot(a,b)
            residual=power-mean**2-.5*swing**2
            need(residual>=-1.e-9*max(1.,power),'Tone energy')
            row[label+'_mean_Nm']=mean
            row[label+'_gain']=swing/demand
            row[label+'_phase_deg']=math.degrees(math.atan2(b,a)) if swing>1e-8*demand else ''
            row[label+'_other_rms_Nm']=math.sqrt(max(0.,residual))
            row[label+'_peak_Nm']=peak
        row['dc_error_Nm']=row['output_mean_Nm']-self.weight*self.rating
        row['error_rms_Nm']=math.hypot(row['dc_error_Nm'],row['output_other_rms_Nm'],
                         (vals[len(SUMMARY)+1]-demand)/math.sqrt(2.),vals[len(SUMMARY)+2]/math.sqrt(2.))
        row['other_fraction']=row['output_other_rms_Nm']/demand
        row['min_age_us']=1.e6*row.pop('age_min')
        row['max_age_us']=1.e6*row.pop('age_max')
        row['stop_ms']='' if row['stop']<0 else .05*row['stop']
        return rounded(row)


def run(batch):
    source=HERE/'tools/effort.cpp'
    program,info=native.compile_native('effort',source,[HERE/p for p in FILES])
    inputs=''.join(t.line() for t in batch)
    need(len(set(t.name for t in batch))==len(batch),'Repeated torque test name')
    result=sp.check_output(['nice','-n','15',str(program)],cwd=program.parent,input=inputs,
                           text=True,timeout=300)
    data=iter(result.splitlines())
    rows=[]
    traces=[]
    for t in batch:
        if t.trace:
            for k in range(0,8000,t.trace):
                kind,label,*values=next(data).split()
                need(kind=='trace' and label==t.name and int(values[0])==k,'Trace order')
                traces.append(rounded(dict(case=t.name,**dict(zip(TRACE,map(float,values),strict=True)))))
        kind,label,*values=next(data).split()
        need(kind=='row' and label==t.name,'Force case order')
        rows.append(t.read(values))
    need(next(data,None) is None,'Unparsed force rows')
    info.update(stimulus=data_hash(inputs.encode()),raw=data_hash(result.encode()),
                profiles=digest(ranges.stage.PROFILES),
                scripts={f:digest(HERE/f) for f in ('effort.py','elastic.py','ranges.py','delivery.py')})
    return rows,traces,info

def trials():
    for method in KINDS:
        base=Trial(method=method)
        for f in (0.,25.,100.,250.):
            yield replace(base,tag='reference'+str(int(f)),fixture=f)
        for motor in ('P','arm','H'):
            rated=Trial(motor,method,'preload',bits=12,weight=.5,friction=True,noise=.37)
            yield rated
            yield replace(rated,tag='clearance',gap=.33)
            yield replace(rated,tag='alternating',weight=0.)
            yield replace(rated,tag='reversing',weight=0.,gap=.33)
            yield replace(rated,tag='gentle',amplitude=rated.tiny)
            # Vary resistance to motion on its own. This test makes no
            # inference from the assumed forward efficiency.
            if method in ('force','rapid','deflection','inferred_ac'):
                for j,drag in enumerate((0.,.00025,.0005,.001,.002,.005,.01)):
                    yield replace(rated,tag=f'friction{j}',friction=False,amplitude=rated.tiny,drag=drag)
        for bits in (12,16,20,23):
            if method in ('rapid','angle'):
                yield replace(base,tag='tiny'+str(bits),weight=.5,bits=bits,amplitude=base.tiny)
                yield replace(base,tag='torque'+str(bits),weight=.5,bits=bits)
    for motor in ('P','arm','H'):
        bench=Trial(motor,'force',bits=12,weight=.5,friction=True,noise=.37)
        for guard in (0,1,7):
            for fault in FAULTS:
                t=replace(bench,guard=guard,tag='fault'+str(guard)+'_'+fault,fault=fault)
                yield t
        for w in (9,18,36):
            for freq in (10.,50.,100.,150.):
                yield replace(bench,tag=f'window{w}f{int(freq)}',guard=7,window=w,frequency=freq)
            for fault in ('gain','stuck','both_stuck','joint_gain','invert','break'):
                yield replace(bench,tag=f'window{w}_{fault}',guard=7,window=w,fault=fault)
        for key,props in (
                ('unloaded',dict(weight=0.)),('gap',dict(gap=.33)),('reverse',dict(gap=.33,weight=0.)),
                ('medium',dict(fixture=100.)),('soft',dict(fixture=25.)),
                ('extra_mass',dict(rotor=1.5)),('less_mass',dict(rotor=.5)),
                ('drift',dict(force_gain=.99,motor_gain=1.01)),
                ('hot',dict(drive_hz=500.,motor_gain=1.1)),('loss',dict(drag=.01)),
                ('current',dict(current_step=bench.p['span']/1638.4)),
                ('noisy',dict(noise=3.7)),('coarse',dict(bits=10)),
                ('quiet',dict(amplitude=bench.tiny)),('fine',dict(bits=16)),
                ('fine_stuck',dict(bits=16,fault='stuck')),
                ('neg',dict(weight=-.5)),('neg_invert',dict(weight=-.5,fault='invert'))):
            yield replace(bench,tag='guard_'+key,guard=7,**props)
    for method in ('force','rapid','inferred_ac'):
        for key,props in (
             ('locked',{}),('drive',dict(weight=.5,friction=True,noise=.37,bits=12)),
             ('loose',dict(gap=.33,friction=True,noise=.37,bits=12)),
             ('softer',dict(fixture=25.,noise=.37,bits=12))):
            for n in (18,36,72):
                yield Trial('H',method,tag=f'mesh_{key}_{n}',steps=n,**props)


def agreement(batch,rows):
    # Independent linear computation predicts frequency, not friction or
    # coherent sample jitter. Compare the direct cases more tightly.
    for t,r in zip(batch,rows,strict=True):
        if not t.tag.startswith('reference'):continue
        linear=effort.metrics(OPTIONS[t.method],Mechanics(fixture=t.fixture))
        if not linear['stable'] or r['stop_ms']!='' or r['clipped'] or r['voltage_steps']:
            yield dict(case=t.name,status='outside model',linear_gain=linear['gain50'],
                       output_gain=r['output_gain'],linear_deg=linear['phase50_deg'],
                       output_deg=r['output_phase_deg'],gap_gain='',gap_deg='')
            continue
        dm=r['output_gain']-linear['gain50']
        dp=math.remainder(r['output_phase_deg']-linear['phase50_deg'],360.)
        close=abs(dm)<.025 and abs(dp)<1.
        if t.method in ('direct','soft_command'):
            need(abs(dm)<.001 and abs(dp)<.1,'Independent mechanical response '+t.name)
        yield rounded(dict(case=t.name,status='close' if close else 'disagreement',
                           linear_gain=linear['gain50'],output_gain=r['output_gain'],
                           linear_deg=linear['phase50_deg'],output_deg=r['output_phase_deg'],
                           gap_gain=dm,gap_deg=dp))


def refinement(rows):
    by={r['case']:r for r in rows}
    for r in rows:
        if not r['case'].endswith('_18'):continue
        head=r['case'][:-2]
        fine=by[head+'36'];refined=by[head+'72']
        gap1=abs(r['output_gain']-fine['output_gain'])
        gap2=abs(fine['output_gain']-refined['output_gain'])
        dpeak=abs(fine['peak_Nm']-refined['peak_Nm'])
        yield rounded(dict(case=head[:-1],gain_18=r['output_gain'],gain_36=fine['output_gain'],
                      gain_72=refined['output_gain'],first_change=gap1,second_change=gap2,
                      last_peak_change_Nm=dpeak,converged=int(gap2<=.01 and dpeak<=.05)))


def concise(rows):
    for r in rows:
        if not r['variation'].startswith('fault'):continue
        ms=r['stop_ms']
        yield rounded(dict(case=r['case'],fault=r['fault'],guard=r['guard'],
             outcome=('premature' if ms!='' and ms<150. else 'stop' if ms!='' else
                      'running' if r['fault']=='ok' else 'escaped'),
             delay_ms=ms-150. if ms!='' else '',peak_A=r['peak_A'],peak_Nm=r['peak_Nm'],
             output_mean_Nm=r['output_mean_Nm'],reduced=r['limited_updates'],
             motion_ms=r['motion_tick']*.05-150. if r['motion_tick']>=0 else '',
             observer_ms=r['observer_tick']*.05-150. if r['observer_tick']>=0 else '',
             command_outside_Nm=r['excess_Nm']))


def verify(record=False):
    batch=list(trials())
    rows,traces,info=run(batch)
    paired=list(agreement(batch,rows))
    checks=list(refinement(rows))
    issues=list(concise(rows))
    print('Simulated',len(rows),'paired',len(paired),'refinements',len(checks),flush=True)
    print('Compare',[(r['case'],r['status']) for r in paired if r['status']!='close'],flush=True)
    print(tab(checks),flush=True)
    print(tab([r for r in issues if r['case'].startswith('H_')]),flush=True)
    need(len(paired)==32 and len(checks)==12 and len(issues)==72,'Coverage of torque trials')
    for r in rows:
        if r['guard']&1:need(r['excess_Nm']<1e-10,'Torque bound missed '+r['case'])
        need(0<=r['max_age_us']<500 and r['samples']>1000,'Force age')
    by={r['case']:r for r in issues}
    for motor in ('P','arm','H'):
        initial=motor+'_force_fault'
        need(by[initial+'7_ok']['outcome']=='running','Healthy torque test stopped')
        for name in ('gain','invert','break','disconnect','stuck'):
            need(by[initial+'7_'+name]['outcome']=='stop','Recheck observation '+motor+' '+name)
    need(by['H_force_fault0_invert']['peak_A']>=59. and
         by['H_force_fault7_invert']['peak_A']<25.,'Revisit reversed torque sensor')
    need(by['H_force_fault7_joint_gain']['outcome']=='escaped','Shared gain case changed')
    tables={'delivery':rows,'delivery-linear':paired,'delivery-mesh':checks,'delivery-fault':issues}
    info.update(reports={k:data_hash(tab(v).encode()) for k,v in tables.items()})
    for k,v in tables.items():save(EVIDENCE/(k+'.csv'),tab(v),record)
    save(EVIDENCE/'delivery.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
