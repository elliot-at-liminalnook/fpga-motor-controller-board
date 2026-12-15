"""Run both outputs through the ratio check, switching fixture and compliant load.

The older motion experiment remains replayable. The new trial keeps the same
physical rotor and output, independent of the reduction and controller setting.
"""
import argparse
import math
from functools import lru_cache
from dataclasses import dataclass,replace
from . import ranges, witness, joint, tactile, tune, drive_heat, rail_choice
from .held import HERE,EVIDENCE,need,digest,canonical,data_hash
from .baseline import rounded,tab,save
from .variants import unique,scratch

RATIO=HERE/'rtl/ratio.sv'
BASE=8
REF_J=.2


def design():
    files=list(witness.design())
    for j,p in enumerate(files):
        body=p.read_text()
        if p.name in ('machine.sv','node.sv'):
            body=unique(body,'input wire trial_gear_ten,','input wire trial_gear_ten,trial_twelve,')
            if p.name=='machine.sv':
                a='.trial_gear_ten(trial_gear_ten),'
                body=unique(body,a,a+'.trial_twelve(trial_twelve),')
            else:
                a='.gear_ten(trial_gear_ten),'
                body=unique(body,a,a+'.gear_twelve(trial_twelve),')
        elif p.name=='serial.sv':
            body=unique(body,'input wire gear_ten,','input wire gear_ten,gear_twelve,')
            i=body.index('    // The experiment uses an 8:1')
            n=body.index('    wire bad = stale',i)
            need('wire apart = rotor_aligned' in body[i:n] and body[i:n].count('wire ')==2,
                 'Serial comparator moved')
            body=body[:i]+"""    wire apart;
    ratio_check relation(.rotor(rotor),.position(word_next[31:16]),.ten(gear_ten),
        .twelve(gear_twelve),.aligned(rotor_aligned),.apart(apart));
"""+body[n:]
        else:continue
        files[j]=scratch(p,body)
    return (*files,RATIO)


def bench():
    # Extend a disposable copy of the original motion bench. All clocks,
    # serial packets, sensor paths, load reactions and veto logic are retained.
    fixture=HERE/'tools/tactile.cpp'
    code=(HERE/'tools/movement.hpp').read_text().removeprefix('#pragma once\n')
    content=unique(fixture.read_text(),'#include "movement.hpp"',code)
    content=content.replace('#include "../plant/','#include "../../../plant/')
    content=unique(content,'    Lab x;p.init(x,drive::Spec::DYNO);',"""    unsigned actual,selected;
    bool match_inertia;
    if(!(std::cin>>actual>>selected>>match_inertia) || (actual!=8 && actual!=12)
        || (selected!=8 && selected!=10 && selected!=12) || p.gear!=8)
        throw std::logic_error("ratio fixture");
    p.gear=actual;p.ten=(selected==10);
    Lab x;p.init(x,drive::Spec::DYNO);
    x.m.trial_twelve=(selected==12);""")
    content=unique(content,'    y.prepare(x,p,servo);',"""    y.prepare(x,p,servo);
    for (unsigned a=0;a<2;++a) {
        auto& m=y.body[a];
        m.Jr*=double(actual*actual)/64.;
        if(match_inertia)servo[a].gains.J=m.Jr+.9*p.J;
    }""")
    return scratch(fixture,content)


@dataclass(frozen=True)
class Model(ranges.Rig):
    actual:int=8
    selected:int=8
    matched_mass:bool=True
    current_cap:float=60.
    efficiency:float=.9
    phase_extra:float=.003

    def params(self):
        d=super().params()
        need(self.name=='H' and self.actual in (8,12) and self.selected in (8,10,12) and
             0.<self.efficiency<=1. and 0.<self.current_cap<=60. and
             d['gear']==BASE and d['J']==REF_J,'Heavy rig')
        d.update(wire=self.phase_extra,peak=self.current_cap,eff=self.efficiency)
        d['kp'],d['ki']=tune.coefficients(d['volts']*80./d['span'],
                self.p['R'],self.p['L']*1.e6,self.strength,extra=d['Ron']+d['wire']+d['shunt'])
        return d

    def line(self,spec=ranges.BASE):
        return super().line(spec)+f' {self.actual} {self.selected} {int(self.matched_mass)}'


@dataclass(frozen=True)
class Move(tactile.Touch):
    task:str='move'
    periods:int=4400
    bump:float=0.
    gain:float=0.
    actual:int=8
    select:int=0
    known:bool=True
    voltage:float=26.1
    efficiency:float=.9
    amp_limit:float=0.

    @property
    def rig(self):
        return Model('H',steps=self.steps,noise=self.noise,bias=self.bias,
            resistance=self.heat,actual=self.actual,selected=self.select or self.actual,
            matched_mass=self.known,voltage=self.voltage,efficiency=self.efficiency,
            current_cap=self.amp_limit or 480./self.actual,phase_extra=phase_path(self.actual))

    @property
    def p(self):
        return ranges.PROF['H']

    @property
    def key(self):
        return f'g{self.actual}_{self.label}'

    @property
    def rotor(self):return .1*REF_J*(self.actual/BASE)**2

    @property
    def inertia(self):return self.rotor+.9*REF_J*self.mass

    @property
    def natural(self):
        return math.sqrt(self.K*(1./self.rotor+1./(.9*REF_J*self.mass)))/math.tau


@lru_cache(maxsize=2)
def phase_path(g):
    s=rail_choice.Loadout('region',24,rail_choice.LIMITS['9'],g)
    leads=rail_choice.harness.groups(s.plan.layout,s.wire)[2]
    return leads[0].R(s.wire)+drive_heat.TRACE+drive_heat.SENSE['H']-ranges.PROF['H']['shunt']


def batch(cases):
    raw,meta=joint.exercise(cases,design(),label='gearbox',bench=bench(),
                           extra=(*tactile.EXTRA,'tools/tactile.cpp'))
    meta['runner_extra']=digest(HERE/'tactile.py')
    meta['table']=tactile.KEYS
    return joint.split(cases,raw,tactile.KEYS),meta

def jobs():
    for g in (8,12):
        t=Move(actual=g)
        yield t
        yield replace(t,label='full',voltage=37.8)
        yield replace(t,label='low',voltage=24.795)
        yield replace(t,label='gravity',gravity=1.)
        yield replace(t,label='loaded_slow',gravity=1.,acceleration=.49,T=.068/.7,periods=5550)
        yield replace(t,label='drag',drag=.05,efficiency=.8)
        yield replace(t,label='hot',heat=1.4,noise=.02,bias=.02)
        yield replace(t,label='wall',task='wall',gain=-.8,cap=.9)
        yield replace(t,label='hard',task='wall',wall=100.,gain=-.8,cap=.9)
        yield replace(t,label='disturbance',task='hold',gain=.8,bump=.2,periods=2400)
        yield replace(t,label='disturbance_no_feedback',task='hold',bump=.2,periods=2400)
        yield replace(t,label='disconnect',fault='broken',periods=2000,gravity=.50)
        yield replace(t,label='power',fault='power',periods=2000,gravity=.50)
        yield replace(t,label='wrong',select=20-g,periods=1450)
        yield replace(t,label='tiny',acceleration=.05)
        yield replace(t,label='tiny_wrong',select=20-g,acceleration=.05)
        yield replace(t,label='approach',periods=1000)
        yield replace(t,label='fine',periods=1000,steps=4)
        for gap in (.05,.10,.15,.20,.25,.33):
            yield replace(t,label='play'+str(round(gap*100)),gap_deg=gap,periods=2250)
        if g==12:
            yield replace(t,label='unchanged_gains',known=False)
            yield replace(t,label='larger_drive',amp_limit=60.,gravity=1.)
            yield replace(t,label='slow_wall',task='wall',gain=-.8,cap=.9,
                          T=.136,acceleration=.25,periods=7200,bandwidth=6.)


def exercise():
    """Keep all virtual oscilloscope records locally with content identity."""
    out=HERE/'out'/'gearbox'
    out.mkdir(exist_ok=True,parents=True)
    cases=list(jobs())
    groups=[]
    for j in range(0,len(cases),4):
        current=cases[j:j+4]
        measured,meta=batch(current)
        hashes={}
        for t,rows in measured:
            body=tab(rows)
            path=out/(t.key+'.csv')
            path.write_text(body)
            hashes[t.key]=digest(path)
        groups.append(dict(record=meta,traces=hashes))
        print('gearbox',*hashes,flush=True)
    save(out/'sets.json',canonical(groups),True)
    return groups

def budget(c):
    # The output encoder reads a position at the start of its serial
    # frame. This is a diagnostic fit calculation at rest, excluding
    # quantization, alignment, travel during a frame and control ripple.
    moment=c.rating
    trip=364.*math.tau/65536.
    half=math.radians(c.gap_deg)/2.
    space=trip/c.actual-half
    possible=max(0.,space*c.K)
    acceleration=c.acceleration*c.p['accel']
    demand=c.inertia*acceleration+c.gravity*moment+c.drag*moment
    qmax=c.rig.current_cap*c.rig.efficiency*c.rig.p['kt']*c.actual
    return rounded(dict(ratio=c.actual,estimate=c.key,plateau_Nm=moment,
         rotor_joint_kgm2=c.rotor,output_kgm2=c.inertia-c.rotor,
         motor_kgm2=c.rotor/c.actual**2,natural_Hz=c.natural,
         phase_command_cap_A=c.rig.current_cap,max_steady_Nm=qmax,
         acceleration_need_Nm=demand,room_at_peak_Nm=qmax-demand,
         comfortable_accel_rad_s2=(qmax-moment*(c.gravity+c.drag))/c.inertia,
         fit_angle_deg=math.degrees(trip)/c.actual,backlash_deg=c.gap_deg,
         absolute_max_gap_for_hold_deg=2.*math.degrees(trip/c.actual-moment/c.K),
         static_max_Nm=possible,hold_fit=int(moment<=possible)))


def records(c,path):
    import csv
    with path.open() as stream:
        reader=csv.reader(stream)
        need(next(reader)==tactile.KEYS,'Unexpected motion signals')
        rows=[dict(zip(tactile.KEYS,map(float,r),strict=True)) for r in reader]
    need(len(rows)==c.periods//c.stride and
         all(r['frame']==(i+1)*c.stride for i,r in enumerate(rows)),'Gearbox trace lost a sample')
    return rows


def summarize(c,r,a):
    result=joint.score(c,r,a)
    def signals(key):return [x[a+'_'+key] for x in r]
    peak_velocity=max(abs(v) for v in signals('velocity'))
    ratio=c.select or c.actual
    true=[c.actual*(m-u) for m,u in zip(signals('motor'),signals('output'))]
    believed=[c.actual*m-ratio*u for m,u in zip(signals('motor'),signals('output'))]
    def worst(data):
        return math.degrees(max(abs(math.remainder(v,math.tau)) for v in data))
    d=budget(c)
    turn=max(abs(v) for v in signals('output'))
    turnoff=result['off_ms']
    loss=r[-1][a+'_off']
    at=max(0,int(loss)//1800)
    after=signals('output')[at:]
    sensor=r[-1]['failed'] if a=='a' else -1
    q2=sum(v**2 for v in signals('iq'))/len(r)
    link_energy=.5*c.inertia*max(abs(x) for x in signals('w'))**2
    return rounded(dict(label=c.label,actual=c.actual,selected=ratio,voltage_V=c.voltage,
            task_scale=c.acceleration,known_inertia=int(c.known),drive_limit_A=c.rig.current_cap,
            estimate_room_Nm=d['room_at_peak_Nm'],**result,actual_peak_position_deg=math.degrees(turn),
            motor_peak_rad_s=peak_velocity*c.actual,
            max_relative_motor_deg=worst(true),max_config_error_deg=worst(believed),
            rms_frame_q_A=math.sqrt(q2),equivalent_motion_J=link_energy,
            force_channel_failed_ms=sensor/36000 if sensor>=0. else '',
            post_trip_deg=math.degrees(abs(after[-1]-after[0])) if turnoff!='' else '',
            peak_after_deg=max(math.degrees(abs(x-after[0])) for x in after) if turnoff!='' else ''))


def analyze(groups):
    root=HERE/'out/gearbox'
    trials=list(jobs())
    hashes={k:v for part in groups for k,v in part['traces'].items()}
    need(len(trials)==len(hashes)==51 and len(groups)==13,'Gearbox coverage')
    results=[]
    bounds=[]
    for c in trials:
        path=root/(c.key+'.csv')
        need(hashes[c.key]==digest(path),'Stale motion trace')
        r=records(c,path)
        bounds.append(budget(c))
        for a in ('a','b'):
            results.append(summarize(c,r,a))
    marked={(x['actual'],x['label'],x['axis']):x for x in results}
    for g in (8,12):
        for a in ('A','B'):
            def check(label):return marked[g,label,a]
            need(check('free')['live'] and check('free')['settled_ms']!='','Ordinary motion')
            need(check('wrong')['flags']&1 and not check('wrong')['live'],'Missed large ratio mismatch')
            need(check('tiny_wrong')['live'] and check('tiny_wrong')['flags']==0 and
                 check('tiny_wrong')['net_J']==check('tiny')['net_J'],'Small move blind interval changed')
            need(not check('power')['live'] and check('power')['post_trip_deg']>0.,'After power cut')
            need(check('disconnect')['live']==int(a=='B'),'Shaft break containment')
            for field,tol in [('net_J',.01),('winding_peak_A',.15),('end_rad',.0001)]:
                need(abs(check('approach')[field]-check('fine')[field])<=tol,
                     'Gearbox refinement '+field)
    return results,bounds


def verify(record=False):
    groups=exercise()
    results,bounds=analyze(groups)
    export(groups,results,bounds,record)


def export(groups,results,bounds,record):
    doc=dict(sources={k:digest(HERE/k) for k in ('gearbox.py','rail_choice.py','harness.py',
             'drive_heat.py','witness.py','variants.py','tactile.py','joint.py','tune.py',
             'reference/conductors.csv','evidence/formal-ratio.json')},groups=groups,tables={})
    for name,data in [('motion',results),('limits',bounds)]:
        body=tab(data)
        doc['tables'][name]=data_hash(body.encode())
        save(EVIDENCE/f'gearbox-{name}.csv',body,record)
    save(EVIDENCE/'gearbox.json',canonical(doc),record)
    print(len(results),'axis traces,',len(bounds),'load cases,',
          sum(x['live'] for x in results),'remained active. Two small moves missed wrong gear settings.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(p.parse_args().record)
