"""Matched imposed-speed electrical trials of the freestanding controller.

No plant state crosses the controller boundary. Named workload settings
delimit this fixture. They are never a motor rating or a permission to move.
"""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass,replace
import math
import subprocess as sp

from . import catalog
from .compile import build
from .records import OUT,check

ENGINE='reve/lab/feedback.cpp'
INPUTS=[ENGINE,__file__,'reve/lab/compile.py','reve/lab/dynamometer.hpp',
        'reve/lab/switched.hpp','reve/lab/transducer.hpp',
        *['reve/controller/'+name+'.h' for name in ('current','observe','vector')],
        'reve/reference/contract.json','reve/evidence/catalog.json',catalog.__file__,catalog.RAW]
SPIN,CARRY,ADVANCE,DECOUPLE=1,2,4,8
TICK=1./20000
ZERO=(0.,0.,0.)
COUNTS=('fault','cycles','limited')
MONITOR=('hold_fraction','spare_us','age_us','peak_A','residual_J','rise_index','after_band',
         'minimum_A','maximum_A')
OUTPUT=('mean_A','mean_u_A','sense_A','sense_u_A','deviation_A','worst_ms_A','high_A','low_A',
        'max_u_A','steady_peak_A','sum_i2_A2','copper_W','draw_W','gain_re','gain_im')
TRACE=('tick','request','iq_est','u_est','iq','u','peak_A','i2','vq','vu','limited','alpha','beta')


@dataclass(frozen=True)
class Trial:
    # Actual plant parameters. Keep the fixture independent of the drive profile.
    R:float=.029
    L:float=9.9e-6
    K:float=.083
    pairs:int=20
    V:float=37.8
    speed:float=96.
    angle:float=.705
    # Analog time constants and hold in microseconds. lead=shunt L/R.
    lead:float=0.
    lp:float=0.
    amp:float=0.
    hold:float=0.
    rearm:float=3.
    even:float=0.
    odd:float=0.
    decay:float=.15
    # Converter. Errors after calibration. white = codes RMS, curve = peak codes.
    span:float=96.
    noise:float=0.
    curve:float=0.
    bits:int=16
    seed:int=1
    bias:tuple=ZERO
    gain:tuple=ZERO
    # n samples across a window, m from the latest tick. All times in us.
    n:int=75
    m:int=50
    method:str='moment'
    offset:float=0.
    plan:float=0.
    comp:float=0.
    # Setup. R/L/K errors refer to the configured value, never inferred from the run.
    R_error:float=0.
    L_error:float=0.
    K_error:float=0.
    gain_Hz:float=1100.
    limit:float=60.
    bus_error:float=0.
    carriers:int=3
    mode:int=SPIN+CARRY+DECOUPLE
    angle_error:float=0.
    speed_error:float=0.
    counts:int=0
    # Applied edge offsets per phase in ns. Commanded widths remain digital.
    rise:tuple=ZERO
    fall:tuple=ZERO
    # Fixture durations in ticks. Analysis flags are never controller inputs.
    preload:int=100
    settle:int=300
    test:int=2000
    trace:bool=False
    before:float=0.
    request:float=.05
    amplitude:float=0.
    Hz:float=0.

    def fields(self):
        us=1e-6
        check(self.bits>=8 and self.bits<=17 and self.method in ('average','moment','end'),
              'invalid converter or estimator')
        check(all(len(x)==3 for x in (self.rise,self.fall,self.bias,self.gain)),'phases')
        return [self.R,self.L,self.K,self.pairs,self.V,self.speed,self.angle,
                self.lead*us,self.lp*us,self.amp*us,self.hold*us,self.rearm*us,
                self.even,self.odd,self.decay*us,self.span,self.noise,self.curve,
                1<<(self.bits-1),self.seed,*self.bias,*self.gain,self.n,self.m,
                ('average','moment','end').index(self.method),
                self.offset*us,self.plan*us,self.comp*us,
                self.R*(1+self.R_error),self.L*(1+self.L_error),self.K*(1+self.K_error),
                self.pairs,self.gain_Hz,self.limit,self.bus_error,self.carriers,self.mode,
                self.angle_error,self.speed_error,self.counts,
                *(v*1e-9 for v in self.rise+self.fall),
                self.preload,self.settle,self.test,int(self.trace),self.before,self.request,
                self.amplitude,self.Hz]

    def text(self):
        fields=self.fields()
        check(all(math.isfinite(x) for x in fields),'number out of range')
        return ' '.join(map(str,fields))+'\n'


def load(motor,gear,joint_rate,**changes):
    x=catalog.winding(motor)
    return replace(Trial(R=x.R+.005,L=x.Ld,K=x.K,pairs=x.pairs,speed=gear*joint_rate),**changes)


def fixture(t,method,carriers,delay=0.,nominal=None):
    # 168 MHz timer, 42 MHz converter clock. Exact integer spacings.
    n={'pair':2*carriers,'end':carriers}.get(method,{1:75,2:84,3:75,5:100}.get(carriers))
    check(n and 2100%n==0,'unsupported cadence')
    m=(2*n)//3
    if method=='pair':
        m=min(n,1+int(.68*n))
    if method=='end':
        check(m>=1 and m<n,'endpoint estimator needs lead')
    return replace(t,method='average' if method=='pair' else method,carriers=carriers,n=n,m=m,
                   offset=delay,plan=delay,comp=delay if nominal is None else nominal)


def compile_sim():
    return build('feedback',[ENGINE])


def _run(program,batch):
    request=''.join(t.text() for t in batch)
    raw=sp.run([program],input=request,capture_output=True,text=True,timeout=300)
    check(raw.returncode==0,(raw.stderr,request[:600]))
    lines=iter(raw.stdout.splitlines())
    results=[]
    for t in batch:
        trace=[]
        for line in lines:
            if line.startswith('T '):
                names=[*TRACE,*[f'{k}{s}' for s in range(t.carriers) for k in 'abc']]
                trace.append(dict(zip(names,map(float,line.split()[1:]),strict=True)))
            else:
                break
        else:
            raise ValueError('simulation output missing')
        fields=line.split()
        keys=[*COUNTS,*MONITOR,*(() if int(fields[0]) else OUTPUT)]
        result=dict(zip(keys,map(float,fields),strict=True))
        for k in COUNTS:
            result[k]=int(result[k])
        check(all(math.isfinite(x) for x in result.values()), 'numerical failure')
        if t.trace:
            result['trace']=trace
        results.append(result)
    check(next(lines,None) is None,'trailing rows')
    return results


def run(trials,workers=1,program=None,chunk=32):
    check(1<=workers<=4 and chunk>=1,'worker budget')
    if program is None:
        program=OUT/'bin/feedback'
    batches=[trials[k:k+chunk] for k in range(0,len(trials),chunk)]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return [row for batch in pool.map(lambda b:_run(program,b),batches) for row in batch]
