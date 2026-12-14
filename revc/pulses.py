"""Test a second constraint on motion after a frozen or reversed encoder."""
import argparse
import math
from dataclasses import dataclass,replace,asdict
from . import advance as a,ranges,drive
from .held import HERE,EVIDENCE,need,digest,canonical
from .variants import unique,scratch
from .baseline import rounded,save,tab

FIELDS=('origin first_off detected blocked command last watching peak_A phase_A vector_q_A '
        'rms_A torque_impulse_Nms live pulse_bad disagree reenergized ticks').split()
SPEC=drive.Power('speedwatch',2)
RTL=HERE/'rtl/pulse_window.sv'


def design(spec=SPEC):
    rtl=list(a.design(spec))
    out='output wire [1:0] pulse_bad, watching, input wire [14:0] max_span,'
    for idx,p in enumerate(rtl):
        if p.name not in ('machine.sv','node.sv'):continue
        src=unique(p.read_text(),a.OUT,a.OUT+' '+out)
        if p.name=='machine.sv':
            src=unique(src,a.CONNECT,a.CONNECT+'.pulse_bad(pulse_bad),.watching(watching),.max_span(max_span),')
        else:
            src=unique(src,'        advance motion(','''        pulse_window window(.clk(clk),.reset(reset),
            .active(power_good && q_ok && live[i]),.rotor(rotor),
            .span_limit(max_span),.fault(pulse_bad[i]),.watching(watching[i]));
        advance motion(''')
            src=unique(src,'assign feedback_ok[i]=q_ok','assign feedback_ok[i]=!pulse_bad[i] && q_ok')
        rtl[idx]=scratch(p,src)
    return (*rtl,RTL)


@dataclass(frozen=True)
class Case:
    t:a.Test
    edge:int=0
    phase:float=0.
    shift:int=0
    limit:int=6800

    @property
    def name(self):return self.t.name+'_'+str(self.edge)+'_'+str(self.shift)+'_'+str(self.limit)

    def line(self,spec):
        need(0<=self.edge<1800 and abs(self.phase)<=.4 and 256<=self.limit<=15360,'Sensor phase')
        header,body=self.t.line(spec).split('\n',1)
        words=header.split()
        need(words[-3]=='0.0','Uneven injection')
        words[0]=self.name
        words[-3]=str(self.phase)
        words[-2]=str(self.t.fail+self.shift)
        need(0<=int(words[-2])<len(self.t.motion()),'Fault outside test')
        return ' '.join(words)+' '+str(self.edge)+' '+str(self.limit)+'\n'+body

    def analyze(self,data):
        t=self.t
        def relative(k):
            if data[k]<0 or t.fault=='none':return ''
            return (data[k]-data['origin'])/36.
        tick=int(data['ticks'])
        need(tick==len(t.motion())*1800 and data['origin']==(t.fail+self.shift)*1800+self.edge,
             'Mismatched fault time')
        a0=data['first_off']
        active=a0<0
        passed=int(data['live'])&1
        need((active and passed) or (not active and not passed),'Returned to drive without restart')
        if data['detected']>=0:
            need(data['pulse_bad'] and not active,'Unlatched pulse fault')
        return rounded(dict(case=self.name,motor=t.motor,job=t.tag,method=a.METHODS[t.method],
           speed_rad_s=t.velocity,accel_rad_s2=t.velocity*20000/t.ramp,torque_cmd_A=t.duty*t.rig.p['continuous'],
           offset_ticks=self.edge,max_span=self.limit,fault=t.fault,uneven=self.phase,shift=self.shift,active=active,
           off_us=relative('first_off'),watch_us=relative('detected'),conflict_us=relative('blocked'),
           last_command_us=relative('command') if not active else '',
           last_switch_us=relative('last') if not active else '',
           **{k:int(v) if k not in ('peak_A','phase_A','vector_q_A','rms_A','torque_impulse_Nms')
              else v for k,v in data.items()}))


def execute(cases,spec=SPEC):
    text=''.join(c.line(spec) for c in cases)
    raw,info=ranges.execute('pulse','tools/pulse.cpp',text,spec=spec,rtl=design(spec),
                            timeout=max(350,len(cases)*30))
    rows=[]
    for c,line in zip(cases,raw.splitlines(),strict=True):
        name,*vals=line.split()
        need(name==c.name,'Disordered speed test')
        data=dict(zip(FIELDS,map(float,vals),strict=True))
        need(all(math.isfinite(x) for x in data.values()),'Nonfinite observation')
        r=c.analyze(data)
        rows.append(r)
        print(c.name,*[r[k] for k in ('active','off_us','last_switch_us','phase_A','pulse_bad','reenergized')],
              flush=True)
    info.update(stimuli=[asdict(c) for c in cases],code=digest(HERE/'pulses.py'),source=digest(HERE/'advance.py'))
    return rows,info


def pilot():
    base=a.Test('H',method=19)
    for f in a.FAULTS:
        yield Case(replace(base,tag=f,fault=f))
    for ratio in (.2,.45,.6,1.8):
        yield Case(replace(base,tag='ratio'+str(round(100*ratio)),fault='both',speed=ratio))
    for v in (.3,-.3):
        yield Case(replace(base,tag='plus' if v>0 else 'minus',speed=1.8),phase=v)

def trials():
    yield from pilot()
    base=a.Test('H',method=19)
    for method in (0,19):
        for fault in ('both','rotor','reverse'):
            for phase,mark in [(0.,'clean'),(.3,'long'),(-.3,'short')]:
                job=replace(base,method=method,tag=mark+'_'+fault,fault=fault)
                for k in (0,179,437,888,1333,1764):
                    yield Case(job,k,phase)
    for fault in ('both','reverse'):
        for duty in (1.,-1.):
            t=replace(base,tag=('plus_' if duty>0 else 'minus_')+fault,duty=duty,fault=fault)
            for k in (0,865,1764):yield Case(t,k)
    for s in (.1,.2,.33,.45,1.,1.8):
        for limit in (6800,15360):
            for fault in ('none','both'):
                t=replace(base,tag='window'+str(round(s*100))+'_'+fault,
                          speed=s,fault=fault)
                yield Case(t,limit=limit)
    for motor in ('P','arm'):
        for limit in (6800,15360):
            for f in ('none','both','reverse'):
                yield Case(a.Test(motor,tag=f,method=19,fault=f),limit=limit)
    for shift in (-85,-75,-70,-60,-50,-40,-30,-10):
        yield Case(replace(base,tag='early',fault='both'),shift=shift)
    for method in (0,19):
        for duty in (0.,1.):
            for phase in (0.,.3):
                t=replace(base,tag='ordinary'+str(int(duty))+str(round(phase*10)),
                          method=method,duty=duty)
                yield Case(t,phase=phase)
    for delta in (0,800,1764):
        yield Case(replace(base,tag='finer',fault='both',steps=4),edge=delta)


def validate(rows):
    for r in rows:
        if r['job'].startswith(('clean','long','short')) and r['fault']!='none':
            need(not r['active'] and 0<=r['off_us']<=40 and r['last_switch_us']<41
                 and r['phase_A']<6. and not r['reenergized'],'Full-speed detection '+r['case'])
        if r['job'].startswith('ordinary'):
            need(r['active'] and r['live']==3 and not r['pulse_bad'],'Unexpected speed trip')
    main=next(r for r in rows if r['job']=='both' and r['motor']=='H')
    refined=next(r for r in rows if r['job']=='finer' and r['offset_ticks']==0)
    need(main['off_us']==refined['off_us'] and abs(main['phase_A']-refined['phase_A'])<.15,
         'Frozen encoder refinement')


def verify(record=False):
    cases=list(trials())
    need(len(cases)==len(set(c.name for c in cases)),'Duplicate motion trial')
    results=[];info=[]
    for j in range(0,len(cases),14):
        rows,meta=execute(cases[j:j+14])
        results.extend(rows);info.append(meta)
    validate(results)
    save(EVIDENCE/'pulses.csv',tab(results),record)
    save(EVIDENCE/'pulses.json',canonical(dict(groups=info,original=digest(EVIDENCE/'advance.csv'))),record)
    print(len(results),'motion guard tests')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(p.parse_args().record)
