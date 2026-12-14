"""Run the physical current scale and gearbox through a common pair of controllers."""
from dataclasses import dataclass,asdict
import math
import shutil
import subprocess as sp
from . import model,build,drive,stage,tune
from .held import HDL,HERE,digest,need,data_hash
from .variants import scratch,unique
from .trials import PLANT

EXTRA=(*PLANT,'plant/range.hpp')
TINY={'P':.005,'arm':.025,'H':.05}
WIRE={'P':.01,'arm':.003,'H':.001}
PROF=stage.PROF
BASE=drive.Power('standard')


def variant(spec=BASE):
    files=list(drive.design(spec))
    for j,p in enumerate(files):
        s=p.read_text()
        if p.name in ('machine.sv','node.sv','pair.sv'):
            anchor='input wire signed [15:0] trial_kp,trial_ki,'
            s=unique(s,anchor,anchor+'\n    input wire signed [15:0] trial_limit,'+
                     (' input wire trial_gear_ten,' if p.name!='pair.sv' else ''))
            if p.name=='pair.sv':
                s=unique(s,"localparam signed [15:0] LIM=HEAVY ? 16'sd24576 : 16'sd8192;",
                         "wire signed [15:0] LIM=trial_limit;")
            else:
                anchor='.trial_kp(trial_kp),.trial_ki(trial_ki),'
                s=unique(s,anchor,anchor+'.trial_limit(trial_limit),'+
                         ('.trial_gear_ten(trial_gear_ten),' if p.name=='machine.sv' else ''))
                if p.name=='node.sv':
                    s=unique(s,'joint_channel joint(','joint_channel joint(.gear_ten(trial_gear_ten),')
        elif p.name=='serial.sv':
            s=unique(s,'module joint_channel(','module joint_channel(\n    input wire gear_ten,')
            s=unique(s,'{rotor,4\'b0}-{word_next[28:16],3\'b0}',
                     "{rotor,4'b0}-{word_next[28:16],3'b0}-(gear_ten ? {word_next[30:16],1'b0} : 16'b0)")
            s=unique(s,'uses an 8:1 rigid gear','uses an 8:1 or 10:1 rigid gear')
        else: continue
        files[j]=scratch(p,s)
    return tuple(files)


@dataclass(frozen=True)
class Rig:
    name:str
    part:str=''
    factor:float=1.
    bias:float=0.
    noise:float=0.
    wrong_ratio:bool=False
    delay:int=0
    steps:int=1
    voltage:float=0.
    resistance:float=1.
    inductance:float=1.
    strength:float=.31
    matched:bool=True

    @property
    def p(self):return PROF[self.name]

    @property
    def power(self):
        return stage.CHOICES[self.part or ('gan36' if self.name=='H' else 'integrated')]

    def params(self):
        p=self.p
        d=self.power
        volts=self.voltage or p['bus']
        R=p['R']*self.resistance
        L=p['L']*1.e6*self.inductance
        # Same duty conversion as tune.coefficients. The current word
        # always spans 32768 counts in the selected positive range.
        external=d.hot()+WIRE[self.name]+p['shunt']
        kp,ki=tune.coefficients((volts if self.matched else p['bus'])*80./p['span'],
                   R if self.matched else p['R'],L if self.matched else p['L']*1.e6,
                   self.strength,extra=external)
        need(abs(p['span']*p['shunt']-.04)<1.e-12,'Converter scaling')
        need(p['gear'] in (8,10) and self.factor>0,'Fixture ratio')
        return dict(volts=volts,R=R,L_uH=L,Kt=p['kt'],gear=p['gear'],eff=p['eff'],J=p['inertia'],
            shunt=p['shunt'],wire=WIRE[self.name],peak=p['peak'],span=p['span'],gain=self.factor,
            offset=self.bias,noise=self.noise,drop=d.reverse_V,nF=2*d.sw['Qoss_nC']*d.parallel/50.,
            Ron=d.hot(),delay_ns=200 if d.si else 14 if d.drivers else 35,kp=kp,ki=ki,
            gear10=int((p['gear']==10)!=self.wrong_ratio),steps=self.steps,delay_us=self.delay)

    def line(self,spec=BASE):
        need(spec.silicon==self.power.si,'Driver timing mismatch')
        return ' '.join(map(str,self.params().values()))


def execute(name,bench,inputs,spec=BASE,extra=(),rtl=None,timeout=450):
    trial=model.target(bench,extra=EXTRA+tuple(extra),rtl=variant(spec) if rtl is None else rtl)
    exe=build.compile_top(name+'_'+spec.name,trial)
    shutil.copyfile(HDL[-1],exe.parent/HDL[-1].name)
    raw=sp.check_output(['nice','-n','12',str(exe)],input=inputs,text=True,env=build.environment(),
                        timeout=timeout,cwd=exe.parent)
    info=dict(inputs=build.inputs(trial),tools=build.versions(),flags=trial.flags,spec=asdict(spec),
              driver=digest(HERE/'ranges.py'),profiles=digest(stage.PROFILES),
              stimulus=data_hash(inputs.encode()),observed=data_hash(raw.encode()))
    return raw,info

CYCLE_KEYS='period live permit old fixture feedback disagreement excess'.split()
ONE='q d peak lo hi sensed received limited electrical output_error dc coil'.split()
KEYS=CYCLE_KEYS+[a+'_'+key for a in 'ab' for key in ONE]


@dataclass(frozen=True)
class Experiment:
    label:str
    rig:Rig
    values:tuple
    angle:float=0.

    def line(self,spec=BASE):
        head=f'{self.label} {self.rig.line(spec)} {self.angle} {len(self.values)}\n'
        return head+''.join(f'{a:.12g} {b:.12g} {w:.12g}\n' for a,b,w in self.values)


def evaluate(experiments,spec=BASE,design=None,tag='scale'):
    text=''.join(e.line(spec) for e in experiments)
    trace,info=execute(tag,'tools/range.cpp',text,spec,rtl=design)
    groups={e.label:[] for e in experiments}
    need(len(groups)==len(experiments),'Duplicate trajectory')
    for line in trace.splitlines():
        label,*rest=line.split()
        row=dict(zip(KEYS,map(float,rest),strict=True))
        need(all(math.isfinite(v) for v in row.values()) and row['period']==len(groups[label]),
             'Invalid or missing period')
        groups[label].append(row)
    for e in experiments:
        need(len(groups[e.label])==len(e.values),'Dropped tail')
    info['experiments']=[dict(label=e.label,fixture=asdict(e.rig),profile=e.rig.params(),
                             angle=e.angle,frames=len(e.values)) for e in experiments]
    return groups,info
