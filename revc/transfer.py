"""Compare time-based and sensor-confirmed preload in the controlled two-body joint."""
from dataclasses import dataclass,replace
import argparse
import math
from . import joint,support
from .baseline import tab,save,rounded
from .held import HERE,WORK,EVIDENCE,digest,need,canonical

FIELDS=('frame live disagreement backup fixture off error asked opened abort goal target accepted iq '
        'peak_A brake torque reaction seat_adc torque_adc steady release_Nm residual_Nm peak_Nm seated_Nm '
        'motor speed q w peak_q open_q held_q rotor_w speed_q post mechanical exchange electrical dc copper '
        'brake_work spring held_until').split()
MODES=('early','timer','end_only','continuous')
FAULTS={'ok','power','break','lost','lost_power','seat_zero','link_high','collusion','payload'}
EXTRA=(*joint.EXTRA,'plant/loadcell.hpp','plant/transfer.hpp')
TICKS_MS=36000

@dataclass(frozen=True)
class Hold(joint.Trial):
    label:str='initial'
    task:str='hold'
    periods:int=2400
    stride:int=5
    gap_deg:float=.33
    protection:int=3
    ramp_ms:int=50
    release_ms:float=5.
    payload:float=17.28
    after:float=17.28
    seat:float=1.
    link:float=1.
    problem:str='ok'
    change_ms:float=80.
    weight:float=1.
    delay_scale:float=1.
    support_size:int=140
    degraded:float=1.
    minimum_ms:int=0
    carry_ms:int=0
    contact:int=0

    @property
    def clamp(self):
        return support.Case(size=self.support_size,gravity=self.payload,
                            output=True,hot=.9*self.degraded,time_scale=self.delay_scale)
    def line(self):
        need(self.problem in FAULTS and self.fault=='ok' and self.profile=='H' and self.protection in range(4)
             and self.task=='hold' and 0<=self.minimum_ms<=self.carry_ms and self.ramp_ms>=1 and self.release_ms>=0 and self.weight>0,
             'Unsupported preload trial')
        case=self.clamp
        _,capacity,delay,ramp,_=case.capacities()
        # Give the output body the brake's reflected inertia.
        mass=self.weight+case.f['J_micro']*1.e-6/.18
        values=(self.protection,self.ramp_ms*TICKS_MS,round(self.release_ms*TICKS_MS),
                capacity,delay,ramp,self.payload,self.after,self.seat,self.link,self.problem,
                round(self.change_ms*TICKS_MS),self.carry_ms*TICKS_MS,self.contact,self.minimum_ms*TICKS_MS)
        return joint.Trial.line(replace(self,mass=mass)).strip()+' '+' '.join(map(str,values))+'\n'


def pilot():
    good=Hold()
    yield replace(good,label='early',protection=0,ramp_ms=8,release_ms=0)
    yield replace(good,label='timer_fast',protection=1,ramp_ms=8)
    yield replace(good,label='timer',protection=1)
    yield replace(good,label='timer_unloaded',protection=1,payload=8.)
    yield good
    yield replace(good,label='light',payload=8.)
    yield replace(good,label='no_play',gap_deg=0.)
    yield replace(good,label='too_wide',gap_deg=.60)
    yield replace(good,label='removed',problem='payload',change_ms=58.,after=0.)


def batch(cases):
    raw,info=joint.exercise(cases,label='transfer',bench='tools/transfer.cpp',extra=EXTRA)
    info.update(table=FIELDS,simulator=digest(HERE/'transfer.py'),
                clamp=digest(HERE/'support.py'),brakes=digest(support.TABLE))
    return raw,info


def analyze(c,rows):
    f=rows[-1]
    ms=joint.ms
    deg=math.degrees
    need(abs(f['mechanical'])<2.e-7 and abs(f['electrical'])<2.e-6 and
         abs(f['exchange'])<1.e-4,c.key+' energy residual')
    need(f['held_q']<=f['peak_q'] and f['open_q']<=f['peak_q'],'Travel ordering')
    if f['opened']>=0:
        need(f['asked']>=0. and abs(f['opened']-f['asked']-round(c.release_ms*TICKS_MS))<.5,
             c.key+' unauthorized opening time')
        if c.protection>=2:
            need(f['steady']>=11 and f['asked']>=(4+c.ramp_ms+5)*TICKS_MS,
                 c.key+' missing settlement')
    else:need(f['open_q']==0.,'No preload opening')
    return rounded(dict(case=c.key,policy=MODES[c.protection],fault=c.problem,load_Nm=c.payload,
        gap_deg=c.gap_deg,stiffness_Nm_rad=c.K,ramp_ms=c.ramp_ms,release_delay_ms=c.release_ms,
        first_request_ms=ms(f['asked']),opening_ms=ms(f['opened']),abort_ms=ms(f['abort']),
        carry_ms=c.carry_ms,minimum_ms=c.minimum_ms,contact=c.contact,close_scale=c.delay_scale,last_hold_ms=ms(f['held_until']),reason=int(f['error']),off_ms=ms(f['off']),disagree=int(f['disagreement']),
        live=int(f['live']),support_Nm=c.clamp.capacities()[1],
        weighed_Nm=f['goal'],release_link_Nm=f['release_Nm'] if f['opened']>=0 else '',
        residual_Nm=f['residual_Nm'] if f['opened']>=0 else '',peak_held_link_Nm=f['seated_Nm'],
        peak_link_Nm=f['peak_Nm'],peak_held_deg=deg(f['held_q']),peak_open_before_event_deg=deg(f['open_q']),
        peak_deg=deg(f['peak_q']),after_event_deg=deg(f['post']),terminal_deg=deg(f['q']),
        terminal_rad_s=f['w'],rotor_peak_at_joint_rad_s=f['rotor_w'],output_peak_rad_s=f['speed_q'],
        peak_phase_A=f['peak_A'],net_J=f['dc'],coil_J=f['copper'],braking_J=f['brake_work'],
        released_J=f['spring'],mechanical_J=f['mechanical'],electrical_J=f['electrical'],
        exchange_J=f['exchange']))

def challenges():
    yield from pilot()
    b=Hold()
    yield replace(b,label='soft',resonance=75.,zeta=.118)
    yield replace(b,label='reduced',weight=.4)
    yield replace(b,label='too_large',payload=22.)
    yield replace(b,label='no_weight',payload=0.)
    yield replace(b,label='fast',ramp_ms=8)
    yield replace(b,label='more_time',ramp_ms=70)
    yield replace(b,label='short_release',release_ms=1.)
    yield replace(b,label='seat_error',seat=.8)
    yield replace(b,label='torque_error',link=.8)
    yield replace(b,label='common_gain',seat=.8,link=.8)
    yield replace(b,label='weak',degraded=.25)
    for failure in ('seat_zero','link_high','lost','power','break'):
        yield replace(b,label=failure+'_pre',problem=failure,change_ms=20.)
    yield replace(b,label='aborted',problem='lost',change_ms=61.)
    yield replace(b,label='early_removal',problem='payload',change_ms=61.,after=0.)
    yield replace(b,label='late_removal',problem='payload',change_ms=63.95,after=0.)
    yield replace(b,label='paired_lie',problem='collusion',change_ms=55.,seat=.7)
    for fault in ('lost','power','break'):
        yield replace(b,label=fault+'_after',problem=fault,periods=4400)
    for pin in (-1,0,1):
        yield replace(b,label='catch_'+str(pin+1),problem='lost',periods=4400,carry_ms=105,contact=pin)
    yield replace(b,label='catch_stop',problem='lost_power',periods=4400,carry_ms=105)
    for z in (replace(b,label='seat_end',problem='seat_zero',change_ms=20.),
              replace(b,label='link_end',problem='link_high',change_ms=20.),
              replace(b,label='lie_end',problem='collusion',change_ms=55.,seat=.7),
              replace(b,label='accepted_end')):
        yield replace(z,protection=2)
    yield replace(b,label='catch_slow',problem='lost',periods=4400,delay_scale=1.2,carry_ms=105)
    yield replace(b,label='catch_slowest',problem='lost',periods=6200,delay_scale=1.6,carry_ms=105)
    yield replace(b,label='catch_weak',problem='lost',periods=4400,carry_ms=105,weight=.55,payload=8.)
    for label,contact,slow,fault in [('guarded',0,1.,'lost'),('early_switch',1,1.2,'lost'),
                                   ('absent_switch',-1,1.2,'lost'),('late_brake',1,2.,'lost'),
                                   ('hard_stop',1,1.2,'lost_power')]:
        yield replace(b,label=label,contact=contact,delay_scale=slow,minimum_ms=115,
                      carry_ms=130,problem=fault,periods=6000)
    yield replace(b,label='refined',periods=1500,steps=3)


def runset(cases,folder=WORK/'transfer'):
    raw,info=batch(cases)
    folder.mkdir(exist_ok=True,parents=True)
    results=[]
    for c,rows in joint.split(cases,raw,FIELDS):
        (folder/(c.key+'.csv')).write_text(tab(rows))
        r=analyze(c,rows)
        results.append(r)
        print(c.key,*[r[k] for k in ['opening_ms','reason','peak_deg','off_ms','last_hold_ms']],flush=True)
    return results,info

def verify(record=False):
    entries=[];sets=[]
    cases=list(challenges())
    need(len({c.key for c in cases})==len(cases),'Repeated hold test')
    for i in range(0,len(cases),9):
        observations,meta=runset(cases[i:i+9])
        entries.extend(observations)
        sets.append(meta)
    byname={r['case'][2:]:r for r in entries}
    for k in ('initial','light','reduced','no_play','short_release','more_time'):
        x=byname[k]
        need(x['opening_ms']!='' and x['peak_deg']<.01 and x['reason']==0,k+' failed to transfer')
    for k in ('early_removal','aborted','seat_zero_pre','link_high_pre','paired_lie','seat_error',
              'torque_error','power_pre','lost_pre','break_pre','fast','soft','no_weight','too_large',
              'too_wide','weak'):
        x=byname[k]
        need(x['opening_ms']=='' and x['reason']!=0,k+' missed interlock')
    for k in ('seat_end','link_end','lie_end','late_removal','common_gain'):
        need(byname[k]['opening_ms']!='',k+' baseline escape changed')
    for k in ('lost_after','power_after','break_after','catch_2','catch_stop','hard_stop'):
        need(byname[k]['peak_deg']>5.,k+' unsupported motion not reproduced')
    for k in ('guarded','early_switch','absent_switch','catch_1'):
        r=byname[k]
        need(r['peak_deg']<.01 and r['last_hold_ms']+.5<=r['abort_ms']+r['carry_ms'],
             k+' support interval')
    need(abs(byname['initial']['release_link_Nm']-byname['refined']['release_link_Nm'])<.2
         and abs(byname['initial']['peak_held_link_Nm']-byname['refined']['peak_held_link_Nm'])<.2,
         'Load numerical refinement')
    need(byname['hard_stop']['off_ms']<90.001 and byname['hard_stop']['last_hold_ms']<=90.,
         'Carry overrode the physical veto')
    save(EVIDENCE/'transfer.csv',tab(entries),record)
    save(EVIDENCE/'transfer.json',canonical(dict(groups=sets,reference=digest(HERE/'reference/load-sources.csv'))),record)
    print(len(entries),'preload and failure tests,',sum(t['opening_ms']!='' for t in entries),'openings.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
