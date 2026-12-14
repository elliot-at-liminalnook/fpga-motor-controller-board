"""Evaluate timing and rotor-voltage compensation on real encoder transitions."""
from dataclasses import dataclass,asdict,replace
import math
import argparse
import json
from . import ranges,build,drive
from .held import HERE,WORK,EVIDENCE,canonical,need,digest
from .variants import unique,scratch
from .baseline import save,tab,rounded

RTL=HERE/'rtl/advance.sv'
DIR=WORK/'advance'
OUT='output wire [31:0] voltage_word,shift_word,'
INS='input wire [23:0] voltage_ticks, input wire [4:0] method,'
CONNECT='.voltage_word(voltage_word),.shift_word(shift_word),'
STUDY=drive.Power('advance',2)


def check_unit(record=False):
    target=build.Target('advance',(RTL,),HERE/'test/advance.cpp')
    binary=build.compile_top('advance_unit',target)
    results=json.loads(build.run(binary))
    need(results['comparisons']==2*10*5*5*3+12*2+2*2*3 and results['faults']==12 and results['latency']==48,
         'Incomplete timing trials')
    save(EVIDENCE/'advance-unit.json',canonical(dict(result=results,
          sources=build.inputs(target),versions=build.versions())),record)
    print('Angle and speed checks',results,flush=True)


def design(spec=STUDY):
    rtl=list(ranges.variant(spec))
    for index,path in enumerate(rtl):
        if path.name not in ('machine.sv','node.sv','pair.sv'):continue
        src=path.read_text()
        anchor='input wire signed [15:0] trial_limit,'
        io='input wire [31:0] voltage_word,shift_word,' if path.name=='pair.sv' else (OUT+' '+INS)
        src=unique(src,anchor,anchor+'\n    '+io)
        if path.name=='pair.sv':
            src=unique(src,'.ff(bias),','.ff(voltage_word[16*m+:16]),')
            src=unique(src,'.angle_out(active[O+3])',
                       '.angle_out(active[O+3]+shift_word[16*m+:16])')
        else:
            ports=CONNECT
            if path.name=='machine.sv':ports+='.method(method),.voltage_ticks(voltage_ticks),'
            else:
                anchor='wire aligned, q_ok, out_ok;'
                src=unique(src,anchor,anchor+"""
        advance motion(.clk(clk),.reset(reset || !power_good || !q_ok || !live[i]),
            .prepare(phase==1540),.rotor(rotor),.numerator(voltage_ticks),.mode(method),
            .ff(voltage_word[16*i+:16]),.lead(shift_word[16*i+:16]),.busy(),.published());""")
            anchor='.trial_limit(trial_limit),'
            src=unique(src,anchor,anchor+ports)
        rtl[index]=scratch(path,src)
    return (*rtl,RTL)


def coefficient(kt,bus,ratio=1.):
    # A phase sinusoid amplitude A gives motor torque Kt*A. Power
    # balance gives the per-phase peak back voltage Kt*omega/1.5.
    need(0.<kt<1. and 10.<=bus<=60. and .5<=ratio<=1.5,'Calibration inputs')
    value=round(kt/1.5*math.tau*36.e6/4096.*32768.*900./(519.*bus)*ratio)
    need(0<value<2**24,'Coefficient overflow')
    return value

METHODS={0:'none',1:'voltage',2:'orient',3:'both',7:'smooth',11:'two',19:'four'}
FAULTS=['none','rotor','both','stop','word','reverse']
KEYS=ranges.KEYS+['a_ff','a_lead','b_ff','b_lead']


@dataclass(frozen=True)
class Test:
    motor:str
    tag:str='free'
    method:int=3
    ramp:int=60
    duty:float=0.
    uneven:float=0.
    ratio:float=1.
    speed:float=1.
    fault:str='none'
    steps:int=1
    wait:int=90
    angle:float=0.

    @property
    def rig(self):return ranges.Rig(self.motor,steps=self.steps)

    @property
    def name(self):return self.motor+'_'+self.tag+'_'+METHODS[self.method]

    @property
    def span(self):return self.rig.p['gear']*7*50.e-6

    @property
    def revolution(self):
        return round(math.tau/(self.speed*self.span*self.rig.p['speed']))

    @property
    def velocity(self):return math.tau/(self.span*self.revolution)

    @property
    def num(self):
        return coefficient(self.rig.p['kt'],self.rig.p['bus'],self.ratio)

    @property
    def start(self):return 10 if not self.duty else 120

    @property
    def fail(self):return self.start+self.ramp+30

    @property
    def stable(self):return self.start+self.ramp+self.wait

    @property
    def back(self):return self.stable+self.revolution

    def motion(self):
        t=[0.]*self.start
        for a,b,n in [(0,1,self.ramp),(1,1,self.wait+self.revolution),
                      (1,-1,self.ramp*2),(-1,-1,self.wait),
                      (-1,0,self.ramp),(0,0,self.wait)]:
            t.extend(a+(b-a)*(j+1)/n for j in range(n))
        if self.fault!='none':t=t[:self.fail+120]
        cmd=self.rig.p['continuous']*self.duty
        return [(cmd,-cmd,x*self.velocity) for x in t]

    def line(self,spec):
        need(self.motor in ('P','arm','H') and self.tag.isidentifier() and self.ramp>=1
             and abs(self.uneven)<=.4 and self.steps in (1,4) and 0.<self.speed<=3.
             and self.fault in FAULTS and self.method in METHODS and abs(self.duty)<=1.
             and self.wait>=40 and (self.uneven==0 or self.fault=='none'),'Speed input')
        values=self.motion()
        conditions=(self.name,self.rig.line(spec),self.angle,len(values),self.num,
                    self.method,self.uneven,self.fail,FAULTS.index(self.fault))
        return ' '.join(map(str,conditions))+'\n'+''.join(
            f'{a:.12g} {b:.12g} {w:.12g}\n' for a,b,w in values)


def expected(t):
    p=t.rig.p
    voltage=p['kt']/1.5*t.velocity*p['gear']
    angular=t.velocity*p['gear']*7.
    return voltage,angular*2033/36.e6*65536./math.tau


def score(t,z,axis):
    bit=1 if axis=='a' else 2
    sign=1 if bit==1 else -1
    p=t.rig.p
    target=t.duty*p['continuous']
    v_nom=p['bus']*519/900
    vref,adv=expected(t)
    first=next((k for k,x in enumerate(z) if not x['permit'] or
                not int(x['live'])&bit or not int(x['feedback'])&bit),len(z))
    def col(key,i=0,j=None,raw=False):
        return [x[axis+'_'+key]*(1 if raw else sign) for x in z[i:j]]
    def worst(key,i,j):
        shift=target if key=='q' else 0.
        return max((abs(x-shift) for x in col(key,i,j)),default=None)
    active=t.back<=first
    q=col('q',t.stable,t.back)
    start=t.start
    ramp_end=start+t.ramp
    peak1=worst('peak',start,ramp_end+20)
    between=0 if t.fault=='none' else t.fail
    def mean(x):return sum(x)/len(x)
    def rms(x):return math.sqrt(mean([a*a for a in x]))
    t0=t.back
    t1=t0+2*t.ramp+t.wait
    def sq(val):return '' if val is None else val
    def unit(word):return word*v_nom/32768.
    all_volts=[unit(a) for a in col('ff',t.stable,t.back)]
    lead=col('lead',t.stable,t.back)
    end=first if first<len(z) else None
    row=dict(case=t.name,motor=t.motor,job=t.tag,mode=METHODS[t.method],axis=axis.upper(),
        command_A=target*sign,rotor_gain=t.ratio,edge_error=t.uneven if bit==1 else 0.,
        fault=t.fault,ramp_ms=.05*t.ramp,speed_rad_s=t.velocity*sign,
        acceleration_rad_s2=t.velocity*20000/t.ramp,rounds=t.revolution,steps=t.steps,
        first_loss_ms='' if end is None else end*.05,lost_after_fault_us='' if end is None or not between else (end-between)*50,
        disagreement=any(int(x['disagreement'])&bit for x in z),active=active,
        launch_phase_A=peak1,launch_q_A=worst('q',start,ramp_end+20),
        launch_d_A=worst('d',start,ramp_end+20),
        worst_phase_A=worst('peak',between,None),worst_q_A=worst('q',between,None),
        max_ff_V=unit(worst('ff',0,None)),max_lead=worst('lead',0,None),
        v_ref=vref*sign,lead_ref=adv*sign,
        steady_q_A=mean(q)*sign if active else '',steady_q_rms_A=rms([v-target for v in q]) if active else '',
        steady_q_peak_A=worst('q',t.stable,t0) if active else '',
        steady_d_A=mean(col('d',t.stable,t0))*sign if active else '',
        steady_ff_V=mean(all_volts)*sign if active else '',steady_lead=mean(lead)*sign if active else '',
        max_ff_error_V=max(abs(u-vref) for u in all_volts) if active else '',
        max_angle_error=max(abs(a-adv) for a in lead) if active else '',
        steady_loss_W=mean(col('coil',t.stable,t0,True)) if active else '',
        reversal_q_A=sq(worst('q',t0,t1)) if active else '',
        stopping_q_A=sq(worst('q',t1,None)) if active else '',
        final_q_A=mean(col('q',-20))*sign,final_ff_V=unit(col('ff',-1)[0])*sign)
    return rounded(row)


def run(batch,spec=STUDY):
    inputs=''.join(t.line(spec) for t in batch)
    raw,info=ranges.execute('voltage','tools/advance.cpp',inputs,spec=spec,rtl=design(spec),
                            timeout=max(300,sum(len(t.motion()) for t in batch)//130))
    groups={t.name:[] for t in batch}
    need(len(groups)==len(batch),'Duplicate motion')
    for r in raw.splitlines():
        key,*rest=r.split()
        z=dict(zip(KEYS,map(float,rest),strict=True))
        need(key in groups and z['period']==len(groups[key]) and
             all(math.isfinite(v) for v in z.values()),'Bad trace')
        groups[key].append(z)
    rows=[]
    DIR.mkdir(exist_ok=True,parents=True)
    for t in batch:
        z=groups[t.name]
        need(len(z)==len(t.motion()),'Truncated motion')
        (DIR/(t.name+'.csv')).write_text(tab(z))
        pair=[score(t,z,a) for a in 'ab']
        rows.extend(pair)
        r=pair[0]
        print(r['case'],*[r[k] for k in ('first_loss_ms','launch_q_A','steady_q_rms_A',
            'reversal_q_A','steady_ff_V','steady_lead','worst_phase_A')],flush=True)
    info.update(cases=[asdict(t) for t in batch],source=digest(HERE/'advance.py'))
    return rows,info

def pilot():
    yield from (Test('H',method=m) for m in METHODS)
    yield from (Test('H','eccentric',method=m,uneven=.1) for m in (0,3,7,11,19))
    for n in ('P','arm'):
        yield from (Test(n,method=m) for m in (0,3,7,11,19))

def challenges():
    yield from pilot()
    for name in ('H','arm','P'):
        base=Test(name)
        for method in (0,19):
            yield replace(base,method=method,tag='loaded',duty=1.)
            yield replace(base,method=method,tag='gentle',ramp=400,speed=.5)
            yield replace(base,method=method,tag='fine',steps=4)
    for method in (0,3,19):
        b=Test('H',method=method)
        for tag,ed in [('adverse',-.2),('wider',.3)]:
            yield replace(b,tag=tag,uneven=ed)
        for tag,speed in [('higher',1.8),('low',.2)]:
            yield replace(b,tag=tag,speed=speed)
        for defect in FAULTS[1:]:
            yield replace(b,tag='lost_'+defect,fault=defect)
        if method:
            for ratio in (.8,1.2):
                yield replace(b,tag='error'+str(round(ratio*100)),ratio=ratio)
    for method in (0,19):
        yield Test('H',tag='representative',ramp=2400,method=method)

def evaluate(rows):
    group={(r['motor'],r['job'],r['axis'],r['mode']):r for r in rows}
    need(len(group)==len(rows),'Repeated axis')
    for key,x in group.items():
        motor,job,axis,mode=key
        if job=='free':
            need(x['active'] and x['first_loss_ms']=='','Lost ordinary speed profile')
            if mode not in ('none','orient'):
                need(abs(x['steady_ff_V']-x['v_ref'])<.015,'Speed voltage mismatch')
                need(x['launch_q_A']<.7*group[motor,job,axis,'none']['launch_q_A'],
                     'Start disturbance grew')
            else:need(x['max_ff_V']==0.,'Voltage disabled')
            if mode not in ('none','voltage'):
                need(abs(x['steady_lead']-x['lead_ref'])<2.,'Sample advance comparison')
            else:need(x['max_lead']==0.,'Advance disabled')
        if job in ('lost_stop','lost_word') and (job=='lost_stop' or axis=='A'):
            need(x['first_loss_ms']!='' and x['final_ff_V']==0.,'Stop bypassed')
        if job=='fine':
            base=group[motor,'free',axis,mode]
            need(abs(x['launch_q_A']-base['launch_q_A'])<.01*ranges.PROF[motor]['continuous'],
                 'Launch integration changed')
    old=group['H','eccentric','A','both']
    new=group['H','eccentric','A','four']
    need(old['steady_q_rms_A']>.4 and new['steady_q_rms_A']<.05,'Uneven encoder regression')
    need(abs(group['H','free','A','none']['worst_phase_A']-7.83565)<.02,'Uncorrected speed baseline')


def verify(record=False):
    check_unit(record)
    all_rows=[];info=[]
    cases=list(challenges())
    for offset in range(0,len(cases),9):
        batch=cases[offset:offset+9]
        rows,meta=run(batch)
        all_rows.extend(rows)
        info.append(meta)
    evaluate(all_rows)
    save(EVIDENCE/'advance.csv',tab(all_rows),record)
    save(EVIDENCE/'advance.json',canonical(dict(groups=info,source=digest(HERE/'advance.py'),
         traces={t.name:digest(DIR/(t.name+'.csv')) for t in cases})),record)
    print(len(all_rows),'axis trials from mechanical timing inputs.')


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--record',action='store_true')
    verify(a.parse_args().record)
