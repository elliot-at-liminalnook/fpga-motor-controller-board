"""Stage timing and waveform experiment, isolated from the reference controller."""
from dataclasses import dataclass,asdict
import math
import shutil
import subprocess as sp
from . import model,tune,build,stage,clarke
from .held import HERE,HDL,canonical,data_hash,digest,need
from .variants import unique,scratch,ALIGNED
from .trials import PLANT

CARRIER=HERE/'rtl/frame_pwm.sv'
NAMES='tick live grant over feedback'.split()
AXIS='q d q2 lo hi peak sensed received limited on cap reverse winding hard events angle'.split()
FIELDS=NAMES+[a+'_'+field for a in 'ab' for field in AXIS]


@dataclass(frozen=True)
class Power:
    name:str
    mult:int=2
    silicon:bool=False
    distribute:bool=True
    ceiling:int=60
    wide:bool=True

    def verify(self):
        need(self.mult in (1,2,3,5) and self.ceiling in (30,60),'Unchecked study variant')


def design(spec):
    spec.verify()
    files=list(tune.fixture(ALIGNED))
    extra='output wire [15:0] actual_a,actual_b,'
    connection='.actual_a(actual_a),.actual_b(actual_b),'
    for i,p in enumerate(files):
        if p.name not in ('machine.sv','node.sv','pair.sv'):
            continue
        s=p.read_text()
        anchor='input wire signed [15:0] trial_kp,trial_ki,'
        s=unique(s,anchor,extra+'\n    '+anchor)
        if p.name=='pair.sv':
            # Report the value seen by the actual regulator, separately from
            # the word accepted at the command lease boundary.
            s=unique(s,'wire [10:0] a,b,c;',
                     'if(m==0) assign actual_a=limited; else assign actual_b=limited;\n   wire [10:0] a,b,c;')
            if spec.ceiling==60:
                s=unique(s,"HEAVY ? 16'sd12288","HEAVY ? 16'sd24576")
            blank,look=(6,12) if spec.silicon else (1,5)
            s=unique(s,'pwm3 #(.DEAD(24),.MIN_CMD(24)) carrier(',
                     f'frame_pwm #(.MULT({spec.mult}),.BLANK({blank}),.LOOK({look}),'
                     f'.DISTRIBUTE({int(spec.distribute)})) carrier(')
        else:
            anchor='.trial_kp(trial_kp),.trial_ki(trial_ki),'
            s=unique(s,anchor,connection+anchor)
        files[i]=scratch(p,s)
    if spec.wide:
        files[files.index(clarke.CORE)]=clarke.wide()
    return (*files,CARRIER)


@dataclass(frozen=True)
class Job:
    name:str
    stage:str='gan36'
    volts:float=33.6
    periods:int=187
    angle:float=0.
    corner:int=1
    steps:int=1
    R:float=.039
    uH:float=16.
    delay:int=0
    noise:float=0.
    bias:float=0.
    kp:int=0
    ki:int=0
    gain_scale:float=.31

    def line(self,spec,stimuli):
        p=stage.CHOICES[self.stage]
        need(p.si==spec.silicon and self.periods>=0,'Power and study mismatch')
        prop=200 if p.si else 35 if not p.drivers else 14
        w=math.tau/(self.periods*50.e-6*56) if self.periods else 0.
        cap_nf=2*p.sw['Qoss_nC']*p.parallel/50
        kp,ki=tune.coefficients(self.volts,self.R,self.uH,self.gain_scale,extra=p.hot()+.0015)
        fields=(self.name,len(stimuli),self.angle,w,self.volts,self.steps,self.R,self.uH,
                cap_nf,p.hot(),p.reverse_V,0,prop,self.corner,self.kp or kp,self.ki or ki,
                self.delay,self.noise,self.bias)
        return ' '.join(map(str,fields))+'\n'+''.join(f'{a:.12g} {b:.12g}\n' for a,b in stimuli)


def execute(spec,batch):
    trial=model.target('tools/drive.cpp',extra=PLANT,rtl=design(spec))
    exe=build.compile_top('drive_'+spec.name,trial)
    shutil.copyfile(HDL[-1],exe.parent/HDL[-1].name)
    lines=''.join(c.line(spec,seq) for c,seq in batch)
    raw=sp.check_output(['nice','-n','12',str(exe)],input=lines,cwd=exe.parent,
                        env=build.environment(),timeout=420,text=True)
    periods={c.name:[] for c,_ in batch}
    need(len(periods)==len(batch),'Duplicate case')
    for line in raw.splitlines():
        name,*rest=line.split()
        r=dict(zip(FIELDS,map(float,rest),strict=True))
        need(all(map(math.isfinite,r.values())),'Nonfinite calculation')
        z=periods[name]
        need(r['tick']==len(z),'Period order')
        z.append(r)
    need(all(len(periods[c.name])==len(seq) for c,seq in batch),'Missing period')
    info=dict(inputs=build.inputs(trial),tools=build.versions(),flags=trial.flags,spec=asdict(spec),
              jobs=[asdict(c) for c,_ in batch],sha256=data_hash(raw.encode()),
              stimulus=data_hash(lines.encode()))
    return periods,info
