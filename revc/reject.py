"""Connect the active two-axis FPGA experiment to a bus that can open."""
import argparse
from dataclasses import asdict,dataclass,replace
import shutil
import subprocess as sp
import math
from .trials import PLANT,build,model,analog,HDL,HERE,EVIDENCE,canonical,need
from .baseline import save,rounded,tab
from .held import digest

RESULT='''initial_live prior_A prior_B prior_speed pre_max_V at_open_V line_A prior_line_A prior_W
        min_V max_V end_V sense_us reason trip_us drop_us last_us limit_us external_J motor_J dump_J change_J
        bulk_J max_error_J exchange_J port_difference_J bulk_peak_A line_peak_A post_bulk_A
        stored_swing_J peak_phase_A requests end_A end_B live grant feedback observed_us first_live_us
        over_tick index_error disagree before_rms_A after_rms_A steady_high_V steady_low_V
        steady_bulk_peak_A after_exchange_J prior_pulses after_bulk_J health_us cause before_veto_use_us'''.split()
TRACE='''us V bulk_V bulk_A line_A sense_V conductance_S veto grant live gates
         q_A q_B phase_A_U phase_B_U dump_J port_J'''.split()


@dataclass(frozen=True)
class Event:
    name:str
    A:float=-25.
    B:float=-25.
    speed:float=12.
    mask:int=3
    when:int=4000
    duration:int=2700
    sample:int=0
    angle:float=0.
    supply:float=33.6
    fast_uF:float=20.
    bulk_uF:float=940.
    esr_mohm:float=5.
    esl_nH:float=5.
    line_mohm:float=20.
    line_uH:float=.65
    dump:float=0.
    high:float=35.
    low:float=34.
    delay:float=3.
    ov:float=38.
    uv:float=20.
    veto_us:float=5.
    tau:float=.5
    veto:bool=True
    clock:bool=False
    refinement:int=1
    contact_us:int=-1
    contact_mask:int=3
    monitor:bool=False
    failed:bool=False
    reserve_us:float=0.

    def line(self):
        items=[self.name,self.mask,self.when,self.duration,self.sample,self.A,self.B,self.speed,
               self.angle,self.supply,self.fast_uF*1.e-6,self.bulk_uF*1.e-6,
               self.esr_mohm*.001,self.esl_nH*1.e-9,self.line_mohm*.001,self.line_uH*1.e-6,
               self.dump,self.high,self.low,self.delay*1.e-6,self.ov,self.uv,
               self.veto_us*1.e-6,self.tau*1.e-6,int(self.veto),int(self.clock),self.refinement,
               self.contact_us,self.contact_mask,int(self.monitor),int(self.failed),self.reserve_us*1.e-6]
        return ' '.join(map(str,items))+'\n'


def prepare():
    model.check_sources()
    analog.verify()
    trial=model.target('tools/reject.cpp',extra=(*PLANT,'plant/supply.hpp'))
    exe=build.compile_top('reject',trial)
    shutil.copyfile(HDL[-1],exe.parent/HDL[-1].name)
    return exe,dict(inputs=build.inputs(trial),tools=build.versions(),flags=trial.flags)


def execute(events):
    exe,info=prepare()
    by_name={e.name:e for e in events}
    need(len(events)==len(by_name),'Case names')
    output=sp.check_output(['nice','-n','12',str(exe)],input=''.join(e.line() for e in events),
                           text=True,cwd=exe.parent,env=build.environment(),timeout=240)
    rows=[]
    samples=[]
    for line in output.splitlines():
        kind,name,*raw=line.split()
        fields=TRACE if kind=='T' else RESULT
        d=dict(zip(fields,map(float,raw),strict=True))
        need(all(map(math.isfinite,d.values())) and kind in ('R','T'),'Numerics')
        if kind=='T':
            samples.append(rounded(dict(case=name,**d)))
        else:
            rows.append(rounded(dict(**asdict(by_name[name]),**d)))
    need([r['name'] for r in rows]==list(by_name),'Missing or extra data')
    return rows,samples,info


def jobs():
    for name,params in (
        ('passive',dict(sample=36)),('shunt',dict(dump=2.,sample=36)),
        ('absent',dict(veto=False,sample=36)),('weak',dict(dump=5.,sample=72)),
        ('welded',dict(dump=-2.,duration=6000)),('drive',dict(A=25.,B=25.,sample=36)),
        ('zero',dict(A=0.,B=0.)),('exchange',dict(A=25.,B=-25.)),
        ('one',dict(mask=1)),('other',dict(mask=2)),('command_max',dict(A=-30.,B=-30.)),
        ('stopped_clock',dict(clock=True,sample=36)),
        ('clock_only',dict(clock=True,veto=False)),('clock_shunt',dict(clock=True,dump=2.)),
        ('shunt_delay',dict(dump=2.,delay=400.)),('monitor_late',dict(veto_us=500.)),
        ('software_speed',dict(veto_us=2000.)),('reduced_storage',dict(bulk_uF=220.,fast_uF=5.)),
        ('low_shunt',dict(dump=2.,supply=23.2)),('low_rail',dict(supply=23.2)),
        ('ESR',dict(esr_mohm=20.)),('loop',dict(esl_nH=25.)),
        ('aged',dict(bulk_uF=752.,fast_uF=10.,esl_nH=20.,esr_mohm=12.)),
        ('sag',dict(supply=23.2,A=25.,B=25.)),
        ('ripple_filter',dict(tau=5.)),('bare_sensor',dict(tau=.01)),
        ('pilot',dict(contact_us=0,dump=2.,monitor=True,sample=72)),
        ('reported',dict(contact_us=100,dump=2.,monitor=True)),
        ('lost_contact_A',dict(contact_us=0,contact_mask=1)),
        ('lost_contact_B',dict(contact_us=0,contact_mask=2)),
        ('blind',dict(contact_us=0,contact_mask=0,dump=2.,monitor=True)),
        ('unreported_interruption',dict(dump=2.,monitor=True,sample=72)),
        ('shunt_welded',dict(dump=-2.,monitor=True,duration=900,sample=36)),
        ('shunt_sensor_failed',dict(dump=-2.,monitor=True,failed=True)),
        ('shunt_unplugged',dict(dump=0.,monitor=True)),
        ('shunt_sense_open',dict(dump=2.,monitor=True,failed=True)),
        ('reserve',dict(dump=2.,high=36.5,low=35.5,monitor=True,reserve_us=150.,sample=36)),
        ('reserve_only',dict(dump=2.,high=36.5,low=35.5,reserve_us=150.,veto=False)),
        ('reserve_failed',dict(dump=2.,high=36.5,low=35.5,reserve_us=150.,failed=True)),
        ('reserve_exchange',dict(A=25.,B=-25.,dump=2.,high=36.5,low=35.5,monitor=True,reserve_us=150.)),
        ('zero_settled',dict(A=0.,B=0.,when=20000,sample=144)),
        ('braking_settled',dict(when=20000,sample=144)),
        ('driving_settled',dict(A=25.,B=25.,when=20000,sample=144)),
        ('zero_reversed',dict(A=0.,B=0.,speed=-12.,when=20000)),
        ('two_empty',dict(mask=3,A=0.,B=0.,speed=0.))):
        yield Event(name,**params)
    for offset in [9,17,25,33,42]:
        yield Event(f'phase{offset}',when=4000+offset)
    for angle in (30.,60.,90.,120.):
        yield Event(f'rotor{int(angle)}',angle=angle)
    for level in [2,4]:
        yield Event(f'passive{level}',refinement=level)
        yield Event(f'shunt{level}',refinement=level,dump=2.)


def verify(record=False):
    rows,traces,info=execute(list(jobs()))
    names={r['name']:r for r in rows}
    for x in rows:
        k=x['name']
        need(x['initial_live']==x['mask'] and x['observed_us']==x['duration'] and not x['over_tick'],
             'Failed to establish initial or final state '+k)
        need(x['max_error_J']<1.e-9 and abs(x['port_difference_J'])<1.e-10 and
             abs(x['after_exchange_J'])<1.e-4,'Power mismatch '+k)
        residual=x['external_J']+x['motor_J']+x['dump_J']+x['change_J']+x['after_bulk_J']
        need(abs(residual)<5.e-7,'Balance after disconnection '+k)
        if x['drop_us']>=0.:
            need(x['grant']==0. and x['last_us']<x['drop_us']+2.,'Unexpected active drive '+k)
            x['observation']='wired stop'
        elif x['max_V']>46.:
            x['observation']='over budget with drive'
        elif k in ('blind','unreported_interruption','shunt_sensor_failed','reserve_failed','welded'):
            x['observation']='missed physical fault'
        else:
            x['observation']='still granted'
        if x['max_V']>46.:
            x['observation']+=' above voltage budget' if x['drop_us']>=0. else ''
    need(names['passive']['max_V']<39. and names['shunt']['max_V']<36. and
         names['absent']['max_V']>52. and names['software_speed']['max_V']>50.,
         'Voltage fault controls')
    need(names['drive']['reason']==-1. and names['sag']['drop_us']<150.,
         'Loss under motoring')
    for k in ('pilot','lost_contact_A','lost_contact_B','reported'):
        x=names[k]
        need(0<=x['drop_us']-x['contact_us']<6.,'Independent feed indication')
    for k,why in [('shunt_welded',2),('shunt_unplugged',3),('shunt_sense_open',3),
                  ('reserve',4),('reserve_only',4)]:
        need(names[k]['cause']==why and names[k]['drop_us']>0.,'Sink fault '+k)
    for k in ('stopped_clock','clock_shunt','clock_only'):
        x=names[k]
        need(x['live']==3. and x['grant']==0. and 90.<x['drop_us']<150.,'Veto after clock '+k)
    for k in ('blind','unreported_interruption','reserve_failed','shunt_sensor_failed','welded'):
        need(names[k]['grant']==1.,'Re-evaluate an escaped failure '+k)
    for k in ('passive','shunt'):
        x,y=names[k+'2'],names[k+'4']
        need(abs(x['max_V']-y['max_V'])<.02 and abs(x['motor_J']-y['motor_J'])<.0002
              and abs(x['drop_us']-y['drop_us'])<.1,'Step refinement '+k)
    info.update(scope='Closed-loop simulated power loss, prescribed motion, candidate protection timing.',
                python=digest(HERE/'reject.py'))
    save(EVIDENCE/'reject.csv',tab(rows),record)
    save(EVIDENCE/'reject-trace.csv',tab(traces),record)
    save(EVIDENCE/'reject.json',canonical(info),record)
    print(len(rows),'active disconnect runs,',sum(x['grant']==0 for x in rows),'lost drive grants,',
        sum(x['max_V']>46 for x in rows),'over voltage budget. Fault escapes retained.')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
