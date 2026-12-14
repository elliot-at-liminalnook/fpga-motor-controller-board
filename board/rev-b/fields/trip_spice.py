"""Independent switch and two-node check of the branch filter. No silicon models."""
from dataclasses import dataclass
from itertools import product
import math
import subprocess

import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq
from branch import fitted
from rail_budget import stages
from trip_study import ladder
from brake_spice import clean
from metal import FOLDER,Cache,table


@dataclass(frozen=True)
class Mode:
    kind:str
    # Total leakage from other circuits, injected into IMON.
    leak:float
    wire:float
    detector:float
    start:float
    # Signed 40 A step when present. Ideal INA settling-time equivalent.
    step:float=0.

    @property
    def name(self):
        return f'{self.kind}-{self.start:g}-{self.step:g}-{self.leak:g}-{self.wire:g}-{self.detector:g}'


SUPPLY=1000.*stages['3V3'].volts  # 0.5 V times (1 + 56.2 / 10.2), mV
TAU=9.6/math.log(200.)
ROOT=FOLDER/'lost-signal'


def analytic(q,c):
    """Return first 5 mV input overdrive time, no receiver delay."""
    low,high=ladder(SUPPLY,0.,q.top)
    level=low-5. if c.step<=0. else high+5.
    r,p=q.series,q.shunt
    cap=q.cap+c.detector
    a=SUPPLY/2.+c.start*10.
    b=(a/r+c.leak)/(1./r+1./p)
    if c.kind=='series':
        delay=q.open_us(b,level,c.leak,c.detector)
        return delay,b,level
    if c.kind=='amp':
        # At the instant the output pin lifts, the line remains
        # connected through the series resistor to the detector.
        k=np.array([[1./r,-1./r],[-1./r,1./p+1./r]])
        g=-1000.*k/np.array([[c.wire],[cap]])
        end=c.leak*p
        if end>=level:
            return math.inf,b,level
        initial=np.array([a-end,b-end])
        z=lambda t:(expm(g*t)@initial)[1]+end-level
    else:
        assert c.kind=='current'
        # Cascade of two distinct real poles. Ideal zero-impedance
        # amplifier drive. No wire effect on a driven output.
        tau=cap*.001/(1./r+1./p)
        dv=c.step*10.*p/(p+r)
        z=lambda t:b+dv*(1.-(TAU*math.exp(-t/TAU)-tau*math.exp(-t/tau))/(TAU-tau))-level
    return brentq(z,0.,400.),b,level


def example(q,c,step):
    t,v,level=analytic(q,c)
    dest=ROOT/c.name/str(step)
    dest.mkdir(parents=True,exist_ok=True)
    low='cut' if c.kind=='amp' else 'on'
    series='cut' if c.kind=='series' else 'on'
    # A 2 ps contact transition at 1 µs approximates a disconnection.
    a=SUPPLY*.0005+.01*c.start
    b=a+.01*c.step
    mode='gear' if step<.02 else 'trap'
    net=f"""Branch {c.name} intervals in us
Vcommand src 0 pwl(0 {a} .999999u {a} 1.000001u {b})
Vkeep on 0 1
Vbreak cut 0 pwl(0 1 .999999u 1 1.000001u 0)
Vrail logic 0 {SUPPLY/1000.}
Rup logic high {q.top}k
Rmid high low 20.5k
Rdn low 0 10k
Ra src internal 1k
Ca internal 0 {TAU}n
Edrive driver 0 internal 0 1
.model cutpin SW(Ron=.0002 Roff=1e15 Vt=.5 Vh=.1)
Soutput driver line {low} 0 cutpin
Cline line 0 {c.wire}p
Rfilter line x {q.series}k
Sres x imon {series} 0 cutpin
Ifault 0 imon {c.leak}u
Rdown imon 0 {q.shunt}k
Cfilter imon 0 {q.cap}p
Cdetector imon 0 {c.detector}p
.options method={mode} maxord=2 reltol=1e-6 abstol=1e-11 vntol=1e-8
.tran {step}u 151u 0 {step}u
.control
set wr_singlescale
set numdgt=12
run
wrdata wave.dat v(imon) v(low) v(high)
quit
.endc
.end
"""
    (dest/'circuit.cir').write_text(net)
    r=subprocess.run(['ngspice','-n','-b','circuit.cir'],cwd=dest,stdout=subprocess.PIPE,
                     stderr=subprocess.STDOUT,timeout=30,text=True)
    (dest/'run.log').write_text(r.stdout)
    assert r.returncode==0 and clean(r.stdout),r.stdout[-500:]
    x,y,lo,hi=np.loadtxt(dest/'wave.dat',unpack=True)
    x=x*1.e6-1.
    assert x[-1]>149.99 and np.min(np.diff(x))>0.
    assert abs(y[0]*1000.-v)<.001
    a=(lo-y if c.step<=0. else y-hi)*1000.-5.
    assert abs(a[0])>.1 and a[0]<0.
    assert np.max(abs((lo if c.step<=0. else hi)*1.e3-level+(-5. if c.step<=0. else 5.)))<1.e-5
    ix=np.flatnonzero(a>=0.)
    if math.isinf(t):
        assert not ix.size
        actual=math.inf
        error=0.
    else:
        assert ix.size
        j=ix[0]
        actual=np.interp(0.,a[j-1:j+1],x[j-1:j+1])
        error=abs(actual-t)
        assert error<.005,(c,t,actual)
    return [c.name,c.kind,c.start,c.step,c.wire,c.detector,c.leak,v,level,step,mode,t,actual,error]


def run():
    q=fitted()
    cache=Cache()
    trace=cache.read('BR_I')
    length=sum(math.hypot(x1-x2,y1-y2) for _,w,x1,y1,x2,y2 in trace.tracks)
    print('BR_I length mm and plated holes',length,len(trace.barrels))
    rows=[]
    cases=[Mode(k,u,wire,30.,0.) for k,u,wire in product(['amp','series'],[0.,10.,20.],[40.,90.])]
    cases.extend(Mode('current',0.,40.,30.,60.*sign,40.*sign) for sign in [-1,1])
    for c in cases:
        pair=[example(q,c,step) for step in [.05,.01]]
        rows.extend(pair)
        if math.isfinite(pair[0][-2]):
            assert abs(pair[0][-2]-pair[1][-2])<.005
        print(c.name,*np.round(pair[-1][-3:],6))
    table(ROOT/'results.csv','PCB Case Mode Start_A Step_A Line_pF Detector_pF Leak_uA Initial_mV Target_mV '
          'Dt_us Method Analytic_us Spice_us Error_us',[[cache.header['sha256'],*r] for r in rows])
    print('Maximum analytic to SPICE timing error µs',max(row[-1] for row in rows))


if __name__=='__main__':
    run()
