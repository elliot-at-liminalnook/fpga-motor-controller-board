"""Challenge the current loop with a second measurement and explicit common failures."""
from dataclasses import dataclass,replace
import argparse
import math
from . import ranges,model
from .held import HERE,EVIDENCE,WORK,digest,canonical,need
from .variants import scratch,unique
from .ranges import Rig,BASE
from .baseline import rounded,save,tab

GUARD=HERE/'rtl/witness.sv'
PINS="""input wire [95:0] witness_word,
    input wire [2:0] witness_mask,
    input wire [15:0] witness_id,
    input wire [1:0] witness_valid,
    input wire witness_sum,
    output wire [7:0] witness_failure,
    output wire [33:0] witness_distance,
    output wire [1:0] witness_kcl,"""
LINK=""".witness_word(witness_word),.witness_mask(witness_mask),
    .witness_id(witness_id),.witness_valid(witness_valid),.witness_sum(witness_sum),
    .witness_failure(witness_failure),.witness_distance(witness_distance),.witness_kcl(witness_kcl),"""
CONNECT="""witness guard(.clk(clk),.reset(reset),.check(sample),.enabled(live[i]),
            .reference(witness_word[48*i+:48]),.channels(witness_mask),.use_sum(witness_sum),
            .valid(witness_valid[i]),.sequence_id(witness_id[8*i+:8]),
            .primary({amps[3*i+2],amps[3*i+1],amps[3*i]}),
            .fault(witness_failure[4*i+:4]),.suspect(),.severe(),
            .largest(witness_distance[17*i+:17]),.unbalanced(witness_kcl[i]));
        assign feedback_ok[i]=!(|witness_failure[4*i+:4]) && q_ok && out_ok && (&reading[i*3+:3]);"""


def design(spec=BASE):
    files=list(ranges.variant(spec))
    for j,p in enumerate(files):
        if p.name not in ('node.sv','machine.sv'):continue
        anchor='input wire trial_gear_ten,'
        s=unique(p.read_text(),anchor,anchor+'\n    '+PINS)
        if p.name=='machine.sv':
            arg='.trial_gear_ten(trial_gear_ten),'
            s=unique(s,arg,arg+LINK)
        else:
            s=unique(s,'assign feedback_ok[i]=q_ok && out_ok && (&reading[i*3+:3]);',CONNECT)
        files[j]=scratch(p,s)
    return (*files,GUARD)

@dataclass(frozen=True)
class Experiment:
    name:str
    fixture:Rig
    mode:str='ok'
    n:int=12
    mask:int=3
    check:int=1
    lag:float=500.
    gain:float=1.
    shift:float=0.
    angle:float=0.
    speed:float=0.
    demand:float=1.
    cycles:int=168
    event:int=50
    start:int=60
    ramp:int=10

    def line(self):
        need(self.mode in ('ok','half','leg','sign','common','over','pins','leads','lost',
                           'repeated','frozen','delay'),'Unknown fault')
        need(self.cycles>max(self.start+self.ramp,self.event)+20 and self.mask in range(8) and
             self.n>=1 and 1800%self.n==0 and self.event>=0,'Sampling interval')
        return ' '.join(map(str,(self.name,self.fixture.line(),self.n,self.mask,self.check,self.lag,
                                  self.gain,self.fixture.p['span']*self.shift,self.angle,self.speed,
                                  self.demand*self.fixture.p['continuous'],self.cycles,self.event,
                                  self.start,self.ramp,self.mode)))+'\n'


def tests(name):
    r=Rig(name)
    x=Experiment(name,r)
    speed=r.p['speed']
    for mask in (0,1,3,7):
        for mode in ('ok','half','leg','sign'):
            yield replace(x,name=f'{name}_base{mask}_{mode}',mask=mask,mode=mode)
    for mode in ('common','over','pins','leads','lost','repeated','frozen','half','leg'):
        yield replace(x,name=f'{name}_late_{mode}',mode=mode,event=102)
    for angle in (30.,90.,180.,270.):
        yield replace(x,name=f'{name}_angle{int(angle)}',angle=angle,mode='half',event=102)
    for us in (10,50,120):
        yield replace(x,name=f'{name}_age{us}',fixture=replace(r,delay=us),mode='delay')
    for n in (1,2,3,4,6,9,12,18):
        yield replace(x,name=f'{name}_speed{n}',speed=speed,n=n,cycles=280)
    # Deliberately poor matching at the edges of the assumed ranges.
    for lag in (150.,500.,900.):
        for sign in (-1,1):
            z=replace(r,factor=1.-sign*.005,bias=-sign*.001*r.p['span'],
                      noise=.001*r.p['span'])
            yield replace(x,name=f'{name}_mismatch{int(lag)}_{sign}',fixture=z,lag=lag,
                          gain=1.+sign*.015,shift=sign*.003,speed=speed,cycles=300)
    yield replace(x,name=name+'_rotating_half',speed=speed,mode='half',cycles=260,event=160)
    yield replace(x,name=name+'_rotating_leg',speed=speed,mode='leg',cycles=260,event=160)
    yield replace(x,name=name+'_rotating_sign',speed=speed,mode='sign',cycles=260,event=160)
    yield replace(x,name=name+'_rotating_delay',speed=speed,mode='delay',cycles=260,
                  event=160,fixture=replace(r,delay=120))
    yield replace(x,name=name+'_still',demand=0.,mode='frozen',event=102)
    yield replace(x,name=name+'_frozen_change',mode='frozen')
    yield replace(x,name=name+'_tilted_frozen',angle=90.,speed=speed,mode='frozen',
                  event=110,cycles=360)
    # The rotating data in this group run through the tag wrap.
    if name=='H':
        for n in (2,4,6,9,12,18):
            for severity in (False,True):
                z=replace(r,voltage=50.4,inductance=.55,factor=.995 if severity else 1.,
                          bias=-.08 if severity else 0.,noise=.08 if severity else 0.)
                yield replace(x,name=f'H_fast_{n}_{int(severity)}',fixture=z,speed=24.,n=n,
                              cycles=300,gain=1.015 if severity else 1.,shift=.003 if severity else 0.)

FIELDS='alarm reason stopped last b_off legacy fixture live flags phase q_peak before max_a max_b kcl q b seen'.split()


def summarize(c,r):
    bad=r['stopped']>=0 or r['b_off']>=0
    alarm=r['alarm']>=0
    use=0 if c.mode=='ok' else c.event
    if c.mode in ('sign','half','leg','over','delay','common') and not c.speed:
        use=max(use,c.start)
    def when(k):
        return r[k]/36.-50.*use if r[k]>=0 else ''
    if alarm:
        need(r['reason']>0 and r['flags'] and r['stopped']>=0 and
             r['last']<=r['alarm']+2,'Witness failed to inhibit output')
    if c.mode=='ok':
        outcome='unnecessary stop' if bad else 'continued'
    elif bad:
        outcome='interrupted before stimulus' if when('stopped')!='' and when('stopped')<0 else (
            'witness stopped' if alarm else 'other stop')
    else:
        outcome='undetected'
    return rounded(dict(case=c.name,profile=c.fixture.name,stimulus=c.mode,mask=c.mask,sum_check=c.check,
        n=c.n,window_ms=c.event*.05,origin_ms=use*.05,angle_deg=c.angle,joint_rad_s=c.speed,reference_ns=c.lag,ref_gain=c.gain,ref_shift=c.shift,
        lag_us=c.fixture.delay,demand_A=c.fixture.p['continuous']*c.demand,
        outcome=outcome,reason=int(r['reason']),alarm_us=when('alarm'),live_off_us=when('stopped'),
        last_conducting_us=when('last') if r['stopped']>=0 else '',other_off_us=when('b_off'),
        phase_trip_us=when('legacy'),fixture_tick=int(r['fixture']),live=int(r['live']),flags=int(r['flags']),
        peak_A=r['phase'],max_q_A=r['q_peak'],peak_pre_trip_A=r['before'],
        max_gap_A=r['max_a'],other_gap_A=r['max_b'],unbalanced_frames=int(r['kcl']),
        final_A=r['q'],final_B_A=r['b'],final_seen_A=r['seen']))


def run(batch):
    stimuli=''.join(c.line() for c in batch)
    raw,info=ranges.execute('wit','tools/witness.cpp',stimuli,extra=('plant/witness.hpp',),rtl=design())
    jobs={c.name:c for c in batch}
    need(len(jobs)==len(batch),'Repeat experiment')
    result=[]
    for line in raw.splitlines():
        name,*values=line.split()
        r=dict(zip(FIELDS,map(float,values),strict=True))
        need(all(math.isfinite(v) for v in r.values()),'Unbounded result')
        result.append(summarize(jobs.pop(name),r))
    need(not jobs,'Incomplete tests')
    return result,info


def verify_cases(rows):
    lookup={r['case']:r for r in rows}
    need(len(lookup)==len(rows),'Duplicate profile name')
    for n in ('P','arm','H'):
        def get(k): return lookup[f'{n}_{k}']
        for key in ('base0_half','base1_half','late_common','late_leads','late_frozen','still'):
            need(get(key)['outcome']=='undetected','Review changed blind spot')
        for key in ('base3_half','base7_half','late_half','base3_sign','late_lost','late_repeated',
                    'rotating_half','frozen_change'):
            r=get(key)
            need(r['outcome']=='witness stopped' and r['live']==2 and r['alarm_us']>=0,
                 'Lost coverage or isolated stop '+r['case'])
        need(get('base3_half')['max_q_A']<get('base1_half')['max_q_A']*.35,'No early mitigation')
        need(get('speed12')['outcome']=='continued','Nuisance stop')
    need(lookup['H_speed1']['outcome']=='unnecessary stop','Revisit one-sample aliasing')
    need(lookup['H_fast_6_1']['outcome']=='unnecessary stop' and
         lookup['H_fast_12_1']['outcome']=='continued','Recheck sampling alignment')


def verify(record=False):
    model.check_sources()
    results=[]
    info=dict(driver=digest(HERE/'witness.py'))
    for profile in ('P','arm','H'):
        cases=list(tests(profile))
        rows,info[profile]=run(cases)
        results.extend(rows)
        print(profile,len(rows),'cases',sum(r['outcome']=='unnecessary stop' for r in rows),
              'unnecessary stops,',sum(r['outcome']=='undetected' for r in rows),'misses',flush=True)
        (WORK/f'witness-{profile}.csv').write_text(tab(rows))
    verify_cases(results)
    save(EVIDENCE/'witness.csv',tab(results),record)
    save(EVIDENCE/'witness.json',canonical(info),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
