"""Brake request while the safe rail rises. Isolate startup from pulse energy.

Independent ngspice check with the actual three-resistor trigger, comparator
delay, pull-up, loading at CALL and a gate capacitor. The prescribed link
does not depend on the gate. No current, safe-area or temperature inference.
"""
import argparse
from dataclasses import dataclass
import re
from pathlib import Path
import subprocess

import numpy as np

from metal import FOLDER,table
from guard_screen import actual,OLD,unregulated,startup


ROOT=FOLDER/'brake-start'


@dataclass(frozen=True)
class Case:
    name:str
    supply:float
    time_us:float
    link:float
    bank:int
    scale:float=1.
    method:str='gear'
    step:float=.1

    @property
    def slope(self):
        return self.supply/self.time_us


def prepare(c,config):
    # Use open-loop driver power-up. The comparator can assert the
    # instant both the initial request and the rising enable are true.
    # Use the worst early turn-on point instead of assuming a later one.
    old=config.driver==OLD.driver
    wait=c.time_us+200.
    gate=8.
    return f"""Supply return with an already charged link, {c.name}
.param tstop={wait:.12g}u
Vbus link 0 {c.link}
Vsupply vcc 0 PWL(0 0 {c.time_us:.12g}u {c.supply})
Rbias vcc ref {config.r}k
Cref ref 0 {config.cap*c.scale:.12g}n
* Piecewise 2.5 V shunt. Differential slope 1 ohm above regulation.
Bshunt ref 0 I=max(0,V(ref)-2.5)
Rtop link divider {100+5*(c.bank-1)}k
Rtop2 divider vmon 105k
Rlower vmon 0 10k
Rhyst call vmon 1.21meg
Cmon vmon 0 100p
Rpull vcc call 4.7k
Rlogic call 0 {400 if old else 100}k
Cinput call 0 15p
* Turn on the sink when reference exceeds sensed voltage. Give the
* comparison a 1.44 us constant, about 1 us to its midpoint. At 50%
* assume a second sharp decision and an approximately 110 mV low state
* at 12 V, keeping the output impedance finite.
Berror err 0 V=0.5+0.5*tanh((V(ref)-V(vmon))/.001)
Rlag err state 1k
Clag state 0 1.44n
Bsink call 0 I=(.5+.5*tanh((V(state)-.5)/.01))*V(call)/44.
* The driver is active only on a rising supply. Includes no model of
* its state below 1.2 V. A full gate charge cycle uses a linear capacitor.
Bdrv drive 0 V=0.25*V(vcc)*(1+tanh((V(vcc)-{config.start})/.01))*(1+tanh((V(call)-2.)/.02))
Rout drive gate {44. if old else 39.8}
Rgs gate 0 10k
Cgate gate 0 {gate}n
.options method={c.method} maxord=2 reltol=1e-5 abstol=1e-10 vntol=1e-7
.tran {c.step}u {{tstop}} 0 {c.step}u
.control
set noaskquit
set wr_singlescale
set numdgt=12
run
wrdata wave.dat v(vcc) v(ref) v(vmon) v(call) v(gate)
quit
.endc
.end
"""


def clean(log):
    return not re.search(r'\b(?:aborted|error|fatal|timestep too small)\b',log,re.I)


def evaluate(c,config):
    p=ROOT/c.name
    p.mkdir(parents=True,exist_ok=True)
    (p/'start.cir').write_text(prepare(c,config))
    proc=subprocess.run(['ngspice','-n','-b','start.cir'],cwd=p,stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,text=True,timeout=40)
    (p/'run.log').write_text(proc.stdout)
    assert not proc.returncode and clean(proc.stdout),proc.stdout[-900:]
    t,bus,ref,div,call,gate=np.loadtxt(p/'wave.dat',unpack=True)
    t*=1.e6
    assert t[-1]>=c.time_us+199.999 and np.all(np.diff(t)>0.)
    # Compare against the analytical clamp-free ramp only below 2.45 V.
    tau=config.r*config.cap*c.scale
    take=(ref<2.45)&(t<=c.time_us)
    truth=c.slope*(t[take]+tau*np.expm1(-t[take]/tau))
    err=np.max(abs(truth-ref[take]))
    assert err<.001,(err,c)
    # Recover the minimum supply for which the reference is safely above
    # the present positive input. Also check the on-state timing estimate.
    enabled=config.start/c.slope
    ref_on=np.interp(enabled,t,ref)
    ideal=startup(config,c.slope,scale=c.scale,link=c.link,bank=c.bank)
    assert abs(ref_on-ideal[0])<.003,(c,ref_on,ideal)
    use=(gate>=4.5)&(bus>=4.5)
    dt=np.diff(t)
    width=dt[use[1:]].sum()
    # Earliest crossing going high on this rising supply. Require the
    # logical request to be suppressed when the circuit voltage is valid.
    held=dt[(call[1:]>=2.3)&(bus[1:]>=max(config.start,4.5))].sum()
    peak=np.max(gate)
    return [c.name,c.bank,c.link,c.time_us,c.scale,c.method,c.step,ref_on,err*1000,
            held,width,peak,min(ideal[-1],t[-1]-max(4.5,config.start)/c.slope)]


def run(short):
    config=actual()
    rows=[]
    for label,choice in [('old',OLD),('board',config)]:
        for entry,(us,link,scale) in enumerate([(2000.,50.4,1.),(1750.,50.4,1.13),
                         (4750.,50.4,.5),(3000.,36.,1.),(120.,50.4,1.13),
                         (12./.175,50.4,1.13),(12./.35,50.4,1.13),
                         (12./1.,50.4,1.13),(2000.,60.,1.)]):
            if short and entry not in (0,5,8):
                continue
            for n in (1,2):
                pair=[]
                base=.15 if us>300 else .025
                for j,method in enumerate(['gear','trap']):
                    c=Case(f'{label}-{entry}-{n}-{method}',12.,us,link,n,scale,method,base/(2**j))
                    one=evaluate(c,choice)
                    rows.append(one)
                    pair.append(one)
                e=np.abs(np.array(pair[0][7:])-np.array(pair[-1][7:]))
                print(label,n,us,'reference at enable, mV error, assertion us, gate us, peak V, hand us',
                      np.round(pair[-1][7:],6),'width change us',round(e[3],6))
                assert e[2]<.65 and e[3]<.65 and e[4]<.04
                if label=='old' and entry==0:
                    assert pair[-1][10]>90.
                if label=='board' and link<=50.4 and c.slope<=.175:
                    assert pair[-1][10]==0. and pair[-1][11]<.05
                if label=='board' and link==60.:
                    assert pair[-1][11]>11.
    table(ROOT/('smoke.csv' if short else 'results.csv'),
          'Case Bank Link_V Ramp_us Scale Method Step_us RefAtEnable_V HandMax_mV '
          'Request_us GateAbove4V5_us GatePeak_V AnalyticRequest_us',rows)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--short',action='store_true')
    run(p.parse_args().short)
