"""Move two independently encoded simulated loads through the real controller."""
from dataclasses import dataclass,replace,asdict
import argparse
import math
from . import ranges,witness
from .held import EVIDENCE,HERE,WORK,canonical,data_hash,digest,need
from .baseline import rounded,tab,save

HEAD='frame live lease valid stop fixture hit contact_max contact absorbed spring released'.split()
FIELDS=('sensor speed command limited accepted indicated iq id phase peak motor velocity output w '
        'transmitted load_peak resistance damping drive external stored residual electrical coupling '
        'dc regen coil losses gear drag started off last bad flags u v z').split()
KEYS=HEAD+[a+'_'+k for a in 'ab' for k in FIELDS]
EXTRA=('tools/movement.hpp','plant/link.hpp','plant/servo.hpp','plant/articulation.hpp','plant/witness.hpp')
QUANTUM=math.tau/65536
RATE=20000
FAULTS={'ok','offset','frozen','power','rotor','crc','stop','lost','broken'}
OUTPUT=WORK/'motion'

@dataclass(frozen=True)
class Trial:
    profile:str='H'
    label:str='free'
    task:str='move'
    fault:str='ok'
    periods:int=4560
    event:int=623
    lag:int=0
    stride:int=1
    T:float=.068
    acceleration:float=1.
    gravity:float=0.
    bump:float=0.
    resonance:float=175.
    zeta:float=.12
    gap_deg:float=0.
    drag:float=0.
    mass:float=1.
    stop:float=.65
    wall:float=25.
    damping:float=.25
    bandwidth:float=12.
    velocity:float=75.
    accel_ff:float=1.
    gravity_ff:float=1.
    steps:int=1
    noise:float=0.
    bias:float=0.
    heat:float=1.

    @property
    def key(self):return self.profile+'_'+self.label
    @property
    def rig(self):
        return ranges.Rig(self.profile,steps=self.steps,noise=self.noise,bias=self.bias,
                          resistance=self.heat,matched=self.heat==1.)
    @property
    def p(self):return self.rig.p
    @property
    def rating(self):
        p=self.p
        return p['gear']*p['kt']*p['eff']*p['continuous']
    @property
    def K(self):return .09*self.p['inertia']*(math.tau*self.resonance)**2
    @property
    def C(self):return .18*self.p['inertia']*self.zeta*math.tau*self.resonance
    @property
    def excursion(self):
        return 0. if self.task=='hold' else self.acceleration*self.p['accel']*self.T**2/(10*math.sqrt(3)/3)

    def line(self):
        need(self.fault in FAULTS and self.task in ('move','wall','hold') and self.key.isidentifier(),
             'Unknown motion case')
        need(100<self.periods<=40000 and self.periods%self.stride==0 and 0<=self.event<self.periods
             and self.T>0 and self.resonance>0 and self.zeta>=0 and 0<=self.lag<=600,
             'Invalid travel')
        values=[self.key,self.rig.line(),self.task,self.fault,self.periods,self.event,self.lag,
                self.stride,self.acceleration*self.p['accel'],self.T,self.gravity*self.rating,
                self.bump*self.rating,self.K,self.C,math.radians(self.gap_deg),self.drag*self.rating,
                self.mass,self.stop,self.wall,self.damping,self.bandwidth,self.velocity,self.accel_ff,
                self.gravity_ff]
        return ' '.join(map(str,values))+'\n'

    def target(self,t):
        # Independent fifth-degree polynomial evaluated at the scoring instant.
        x=(t-.012)/self.T
        u=min(1.,max(0.,x))
        v=min(1.,max(0.,x-1.-.025/self.T))
        def fraction(x):return 10*x**3-15*x**4+6*x**5
        return self.excursion*(fraction(u)-fraction(v))


def exercise(cases,design=None,label='joint',bench='tools/joint.cpp',extra=EXTRA):
    need(len(set(c.key for c in cases))==len(cases) and len(cases)>0,'Empty or repeated trial')
    ident=design if design is not None else witness.design()
    text=''.join(c.line() for c in cases)
    raw,info=ranges.execute(label,bench,text,extra=extra,rtl=ident,timeout=max(450,sum(c.periods for c in cases)//150))
    info.update(runner=digest(HERE/'joint.py'),table=KEYS,cases=[asdict(c) for c in cases])
    return raw,info


def split(cases,raw,keys=KEYS):
    # Stream one exercise, verify its length and all numeric fields.
    lines=iter(raw.splitlines())
    for c in cases:
        data=[]
        for i in range(c.stride,c.periods+1,c.stride):
            parts=next(lines,'').split()
            need(len(parts)==len(keys)+1 and parts[0]==c.key and int(parts[1])==i,c.key+' trace order')
            r=dict(zip(keys,map(float,parts[1:]),strict=True))
            need(all(math.isfinite(v) for v in r.values()),'Invalid numeric signal')
            data.append(r)
        yield c,data
    need(next(lines,None) is None,'Excess samples')


def ms(tick):
    return tick/36000 if tick>=0 else ''


def rms(xs):
    return math.sqrt(sum(a*a for a in xs)/len(xs))


def suffix_settle(data,metric,limit,when):
    frames=[r['frame'] for r in data if r['frame']/RATE>=when and metric(r)>limit]
    last=max(frames) if frames else when*RATE
    # Report only if held for at least 10 ms after the last excursion.
    if (data[-1]['frame']-last)/RATE<.01:return ''
    return 1000.*max(0.,(last+(data[0]['frame'] if frames else 0.))/RATE-when)


def score(c,rows,a):
    final=rows[-1]
    prefix=a+'_'
    sign=1 if a=='a' else -1
    k=lambda name:prefix+name
    p=lambda name:final[k(name)]
    tilt=[r[k('output')]-sign*c.target(r['frame']/RATE) for r in rows]
    late=rows[-max(1,round(.01*RATE/c.stride)):]
    dwell=[r for r in rows if .012+c.T+.015<=r['frame']/RATE<=.012+c.T+.025]
    end=.012+2*c.T+.025
    legal=bool(int(final['live'])&(1 if a=='a' else 2)) and p('off')<0
    t_event=c.event*1000./RATE
    peak=max(sign*r[k('output')] for r in rows)
    released=final['released'] if a=='a' else 0.
    need(abs(p('stored')+p('resistance')+p('damping')+released-p('drive')-p('external'))
         <2.e-8*max(1.,abs(p('drive'))),c.key+' final mechanical work')
    need(p('residual')<2.e-8*max(1.,abs(p('drive'))) and
         abs(p('electrical'))<2.e-6*max(1.,abs(p('dc'))) and
         abs(p('coupling'))<1.e-5*max(1.,abs(p('drive'))),c.key+' energy balance')
    need(p('resistance')>=0 and p('damping')>=-1.e-8 and p('losses')>=0 and
         min(r['absorbed']-r['spring'] for r in rows)>=-1.e-6,c.key+' passive load')
    need(p('started')>=0 and p('started')<10*1800,c.key+' startup')
    if c.task!='hold' and c.periods/RATE>end:
        settle=suffix_settle(rows,lambda r:abs(r[k('output')]),max(2*QUANTUM,.02*c.excursion),end)
    else:settle=''
    return rounded(dict(trial=c.key,axis=a.upper(),task=c.task,fault=c.fault,
        profile=c.profile,stroke_rad=c.excursion,stiffness_Nm_rad=c.K,loss_Nms_rad=c.C,
        gap_deg=c.gap_deg,gravity_Nm=c.gravity*c.rating,bump_Nm=(c.bump*c.rating if a=='a' else 0.),
        duration_ms=final['frame']/20.,live=int(legal),flags=int(p('flags')),
        bad_ms=ms(p('bad')),off_ms=ms(p('off')),stop_ms=ms(final['stop']),
        after_event_ms=ms(p('off'))-t_event if p('off')>=0 and c.fault!='ok' else '',
        peak_output_rad=peak,peak_speed_rad_s=max(abs(r[k('w')]) for r in rows),
        reverse_rad_s=min(sign*r[k('w')] for r in rows),end_rad=p('output'),end_rad_s=p('w'),
        rms_mrad=1000*rms(tilt),peak_error_mrad=1000*max(map(abs,tilt)),
        extension_mrad=1000*max(abs(r[k('motor')]-r[k('output')]) for r in rows),
        overshoot_percent=100*max(0.,peak/c.excursion-1.) if c.excursion and legal else '',
        settled_ms=settle if legal else '',end_rms_mrad=1000*rms([r[k('output')] for r in late]),
        torque_peak_Nm=p('load_peak'),iq_peak_avg_A=max(abs(r[k('iq')]) for r in rows),
        winding_peak_A=p('peak'),limited_ms=sum(r[k('limited')] for r in rows)*c.stride/20.,
        hit_ms=final['hit']*1000 if final['hit']>=0. and a=='a' else '',
        contact_peak_Nm=final['contact_max'] if a=='a' else 0.,
        contact_plateau_Nm=sum(r['contact'] for r in dwell)/len(dwell) if dwell and a=='a' else '',
        net_J=p('dc'),returned_J=p('regen'),electrical_loss_J=p('losses'),winding_J=p('coil'),
        gear_J=p('resistance'),spring_loss_J=p('damping'),load_J=-p('external'),stored_J=p('stored'),
        released_J=released,err_mechanical_J=p('residual'),err_electrical_J=p('electrical'),
        err_coupling_J=p('coupling')))

def response(cases,groups):
    # Two deterministic replays differ only by the unannounced torque step.
    # A difference in duty alone can also be a direct current-loop response.
    rows=[]
    for key,base in cases:
        active,quiet=groups[key],groups[base]
        b,u=active[0],quiet[0]
        need(replace(b,label=u.label,bump=u.bump)==u and b.bump!=0. and not u.bump and
             b.stride==1 and u.fault=='ok','Unmatched disturbance control')
        paired=list(zip(active[1],quiet[1],strict=True))
        need(all(s==t for s,t in paired[:b.event]),'States differ before the load change')
        out=dict(trial=key,baseline=base,applied_ms=b.event/20.,step_Nm=b.bump*b.rating)
        for name,keys in [('readout',['sensor']),('issued',['command']),('accepted',['accepted']),
                          ('duty',['u','v','z'])]:
            first=next((s['frame'] for s,t in paired[b.event:]
                        if any(s['a_'+k]!=t['a_'+k] for k in keys)),None)
            out[name+'_by_us']=(first-b.event)*50 if first else ''
        diff=[s['a_output']-t['a_output'] for s,t in paired]
        out.update(peak_mrad=1000*max(map(abs,diff)),
                   end_mrad=1000*diff[-1],live=int(paired[-1][0]['live']))
        rows.append(rounded(out))
    return rows


def jobs():
    for profile in ('P','arm','H'):
        t=Trial(profile)
        yield t
        yield replace(t,label='play',gap_deg=.33)
        yield replace(t,label='soft',resonance=75.,zeta=.118)
        yield replace(t,label='wall',task='wall')
        yield replace(t,label='loaded',gravity=1.)
        h=replace(t,label='still',task='hold',periods=2400)
        yield h
        yield replace(h,label='step',bump=.20)
    t=Trial('H')
    yield replace(t,label='load_play',gap_deg=.33,gravity=1.)
    yield replace(t,label='load_soft',resonance=75.,zeta=.118,gravity=1.)
    yield replace(t,label='heavy',mass=2.,gravity=1.)
    yield replace(t,label='passive',accel_ff=0.)
    yield replace(t,label='heated',heat=1.4,noise=.02,bias=.02)
    yield replace(t,label='lagged',lag=600)
    yield replace(t,label='slip',drag=.05)
    yield replace(t,label='rigid_contact',task='wall',wall=100.)
    yield replace(t,label='soft_contact',task='wall',wall=100.,resonance=75.,zeta=.118)
    for failure in sorted(FAULTS-{'ok'}):
        yield replace(t,label=failure,fault=failure,periods=2200,gravity=.5)
    # Check numerical convergence on the approach and first motion.
    yield replace(t,label='coarse',periods=900)
    yield replace(t,label='fine',periods=900,steps=4)


def save_trace(c,rows):
    OUTPUT.mkdir(parents=True,exist_ok=True)
    text=tab(rows)
    (OUTPUT/(c.key+'.csv')).write_text(text)
    return data_hash(text.encode())


def verify(record=False):
    results=[];info=[];checks={};groups={};pairs=[];samples={}
    for profile in ('P','arm','H'):
        cases=[c for c in jobs() if c.profile==profile]
        print('Moving',len(cases),'pairs for',profile,flush=True)
        raw,identity=exercise(cases)
        info.append(identity)
        for c,data in split(cases,raw):
            checks[c.key]=save_trace(c,data)
            for a in 'ab':
                result=score(c,data,a)
                results.append(result)
                print(c.key,a,result['live'],result['flags'],result['peak_error_mrad'],
                      result['winding_peak_A'],flush=True)
                if c.label=='free':
                    need(result['live'] and result['peak_output_rad']>.65*c.excursion and
                         result['reverse_rad_s']<-.1,c.key+' missing motion')
                if c.label in ('coarse','fine') and a=='a':samples[c.label]=result
            if c.label in ('step','still'):groups[c.key]=(c,data)
        pairs.append((profile+'_step',profile+'_still'))
    latency=response(pairs,groups)
    change={k:abs(samples['coarse'][k]-samples['fine'][k])
             for k in ('peak_output_rad','peak_speed_rad_s','winding_peak_A','net_J')}
    need(change['peak_output_rad']<.00025 and change['peak_speed_rad_s']<.05 and
         change['winding_peak_A']<.25 and change['net_J']<.01,'Time-step sensitivity')
    save(EVIDENCE/'motion.csv',tab(results),record)
    save(EVIDENCE/'disturbance.csv',tab(latency),record)
    save(EVIDENCE/'motion.json',canonical(dict(groups=info,hashes=checks,refinement=change)),record)
    print(len(results),'axes.',sum(r['live'] for r in results),'remained energized in the trial.')
    print(tab(latency))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
