"""Repeatable numerical excitation of the actual current loop."""
from dataclasses import dataclass
import cmath
import math
import shutil
import subprocess as sp
from . import build,model
from .trials import PLANT
from .held import HDL,data_hash,need
from .variants import generate

INFO='index live grant over feedback'.split()
FIELDS='ref last sensed mean d lo hi peak'.split()
N=800
RATE=20000
BINS=(5,9,13,17,21,23,25,27,29,31,33,35,37,39,40,41,43,45,47,50,53,57,61,65,69,73,79,85,
      91,99,109,121,131,145,169,193,225,265,317)
AMPLITUDE=.28
START=400


@dataclass(frozen=True)
class Case:
    name:str
    volts:float=33.6
    uH:float=16.
    R:float=.039
    angle:float=18.
    refine:int=1
    delay_us:int=0
    kp:int=1285
    ki:int=1333

    def line(self,waves):
        fields=(self.name,len(waves),self.angle,self.volts,self.refine,self.uH,self.R,self.delay_us,self.kp,self.ki)
        return ' '.join(map(str,fields))+'\n'+''.join(f'{a:.12g} {b:.12g}\n' for a,b in waves)


def step(high,low,length):
    return [(high,low)]*length


def tones(n=N,bins=BINS,carrier=12.,scale=AMPLITUDE):
    out=[]
    for i in range(n):
        def make(offset):
            return math.fsum(math.cos(math.tau*i*k/n-math.pi*m*(m+1)/len(bins)+offset*k)
                             for m,k in enumerate(bins))
        out.append((carrier+scale*make(0.),-carrier-scale*make(.8)))
    need(max(abs(u) for row in out for u in row)<29.,'Too much excitation')
    return out


def program():
    return (step(0.,0.,100)+step(12.,-12.,START-100)+tones()*2+step(12.,-12.,120)
           +step(16.,-16.,160)+step(-12.,12.,160)+step(0.,0.,400))


def tone(z,k):
    return sum(value*cmath.exp(-math.tau*1j*j*k/len(z)) for j,value in enumerate(z))*(2./len(z))


def execute(drive,batch,tune=False):
    if tune:
        from .tune import fixture
        trial=model.target('tools/response.cpp',extra=PLANT,rtl=fixture(drive),flags=('-CFLAGS','-DSTUDY_GAINS'))
    else:
        trial=model.target('tools/response.cpp',extra=PLANT,rtl=generate(drive))
    exe=build.compile_top('response_'+drive.name,trial)
    shutil.copyfile(HDL[-1],exe.parent/HDL[-1].name)
    raw=''.join(case.line(waves) for case,waves in batch)
    out=sp.check_output(['nice','-n','12',str(exe)],input=raw,cwd=exe.parent,
                        env=build.environment(),text=True,timeout=540)
    results={c.name:[] for c,_ in batch}
    need(len(results)==len(batch),'Duplicate trial')
    for line in out.splitlines():
        name,*x=line.split()
        row=dict(zip(INFO+[a+k for a in 'ab' for k in FIELDS],map(float,x),strict=True))
        need(all(map(math.isfinite,row.values())) and row['index']==len(results[name]),'Corrupt response')
        results[name].append(row)
    need(all(len(results[c.name])==len(w) for c,w in batch),'Truncated return')
    return results,dict(inputs=build.inputs(trial),tools=build.versions(),flags=trial.flags,
                      input_sha=data_hash(raw.encode()),output_sha=data_hash(out.encode()))
