"""Estimate how the voltage measurement could alter the motion veto.

Read-only. A warning time in a stored record does not predict the resulting
mechanical stop. The input is the completed voltage interval at the winding.
"""
import argparse
from dataclasses import asdict,dataclass,replace
from pathlib import Path
import csv
import numpy as np
from scipy.signal import lfilter

from . import EVIDENCE,ROOT,coil_drift as d,winding_check as w
from .reference import rounded
from ..held import digest,canonical,need
from ..baseline import tab,save

m=d.m
RATE=m.STEP
FULL=20.48
QUANTUM=FULL/(1<<16)
F3=15000.
DRIFT=3.e-6*FULL
ADC_HASH="7352b44f82a9fefd5f9763a9e5929573140874cb503c958b3d489019f59605c6"


@dataclass(frozen=True)
class Sensor:
    phase:float=47.     # microseconds into the command frame
    f3:float=F3
    separate:bool=False
    compensate:bool=False
    lsb:float=.5       # smooth nonlinearity envelope, not a real code map
    temp:float=1.       # assumed rate of converter warming in K/s
    copper:bool=True
    bias:float=0.       # A/s of additional current readout bias
    remap:float=0.      # additional ohms per second after calibration
    lag:int=0          # additional whole frames before availability


def conditions():
    fixed=Sensor(copper=False,temp=0.)
    late=Sensor()
    paired=replace(late,separate=True)
    return dict(cold=fixed,late=late,early=replace(late,phase=23.),
        restored=replace(late,phase=23.,compensate=True),
        slow=replace(late,phase=23.,compensate=True,f3=12000.),
        floating=paired,warm=replace(paired,temp=5.,lsb=1.2),
        opposite=replace(paired,temp=-5.,lsb=-1.2),
        bias_up=replace(paired,bias=.0003),bias_down=replace(paired,bias=-.0003),
        lead=replace(paired,remap=.010),late_word=replace(late,lag=1))


def response(phase,fc=F3):
    # Two equal real poles. At fc, |H|=1/sqrt(2). The exact held-input
    # samples are differences of the step response at the sampling phase.
    # Represent the repeated pole analytically to avoid long convolutions.
    need(0.<phase<=48. and 10000.<=fc<=20000.,"converter sweep")
    tau=np.sqrt(np.sqrt(2.)-1.)/(2.*np.pi*fc)
    pole=np.exp(-RATE/tau)
    dt=phase*1.e-6+np.arange(3)*RATE
    step=1.-(1.+dt/tau)*np.exp(-dt/tau)
    den=np.array([1.,-2.*pole,pole**2])
    num=np.convolve(np.diff(np.r_[0.,step]),den)[:3]
    need(abs(sum(num)/sum(den)-1.)<1.e-12,"filter response at rest")
    return num,den


def convert(command,t,opt,random,sign):
    # A real single input needs a ground-referenced signal. Floating
    # outputs need two separate readings or a rated difference amplifier.
    b,a=response(opt.phase,opt.f3)
    raw=lfilter(b,a,command)
    noise=np.sqrt((10.24/np.sqrt(2.)*10.**(-90.5/20.))**2-QUANTUM**2/12.)
    err=opt.lsb*QUANTUM*np.sin(raw*(2*np.pi/.128)+.7*sign)
    v=raw*(1.+sign*.00025)+sign*(.001+opt.temp*DRIFT*t)+err+noise*random
    words=np.rint(v/QUANTUM)
    need(np.max(words)<=32767 and min(words)>=-32768,"outside ADC range")
    y=words*QUANTUM
    if opt.compensate:
        # Apply a fixed, nominal inverse. It cannot know the actual part.
        nominal,den=response(opt.phase)
        need(max(abs(np.roots(nominal)))<1.,"unstable inverse")
        y=lfilter(den,nominal,y)
    return y


def position(y,lag,measured,wire):
    disp=y["position"]
    volts=np.r_[0.,np.cumsum(measured[:-1])*RATE]
    charge=np.r_[0.,np.cumsum(wire[1:]+wire[:-1])*(.5*RATE)]
    design=np.array((volts,charge,wire,np.arange(len(wire))*RATE)).T
    start=np.tile(np.arange(1000,7400,4),4)
    stop=start+np.repeat([20,50,100,175],1600)
    fit,_,rank,_=np.linalg.lstsq(design[stop]-design[start],disp[stop+lag]-disp[start+lag],rcond=None)
    if rank!=4 or not (.2<fit[0]<.8 and fit[1]<0 and fit[2]<0):return None
    delta=(design[:len(wire)-lag]@fit-disp[lag:])*1.e6
    return np.r_[np.zeros(lag),delta]


def evaluate(y,row,op,noise,heating):
    # Perturb the voltages the SAME trajectory would require if its
    # winding warmed and its lead changed. No redo of drive dynamics.
    time=y["j"]*RATE
    current=y["wire_A"]
    voltage=y["voltage"]+op.copper*heating+op.remap*np.maximum(time-.38,0.)*current
    if op.separate:
        seen=convert(2.5+.5*voltage,time,op,noise[0],1)-convert(2.5-.5*voltage,time,op,noise[1],-1)
    else:seen=convert(voltage,time,op,noise[0],1)
    e=position(y,int(row["lag"]),seen,current+op.bias*time)
    on=np.flatnonzero(y["target"]>0.)
    x,z=int(on[0]),int(on[-1]+1)
    if e is None:
        return dict(ready=0,fixed=x,corrected=x,before_um=None,after_um=None)
    a,am=d.screen(e[x:z],x)
    b,bm=d.screen(d.adjust(e,x,z),x)
    def delayed(j):return j+op.lag if j>=0 else -1
    return dict(ready=1,fixed=delayed(a),corrected=delayed(b),before_um=am,after_um=bm)


def records():
    with (EVIDENCE/"coil_review.csv").open() as file:
        previous={(r["suite"],r["case"]):r for r in csv.DictReader(file)}
    heat=w.heat_capacity(dict(w.ordered())["D63_1500"])
    for k,name in enumerate(d.SOURCES):
        for row,code in m.previous(name):
            q=previous[name,row["case"]]
            kind="passed" if int(q["accepted"]) else "fault" if int(q["earlier"]) else ""
            if not kind:continue
            need(q["calibrated"]=="1" and q["old"]=="-1","baseline integrity")
            y=m.ex.r.evidence(name,code)
            rng=np.random.default_rng([949812,k,int(q["case"])])
            noise=rng.standard_normal((2,len(y["j"])))
            injected=int(row["injection"])
            first=np.flatnonzero(y["peak"]>1.5*float(row["target_gf"])*m.GF)
            over=int(first[0]) if len(first) else -1
            # Use physical current and dissipation only in the perturbation
            # model. The observer receives just the two digital channels.
            temp=y["copper"]/heat
            heating=5.51*w.q.TC*temp*y["current"]
            for key,op in conditions().items():
                out=evaluate(y,q,op,noise,heating)
                def catches(i):
                    return int(injected>=0 and over>=0 and injected<=i<over and out["ready"])
                yield rounded(dict(suite=name,case=q["case"],device=q["device"],group=q["group"],
                    regime=kind,sensor=key,injected=injected,over=over,
                    estimate_K=max(temp),perturb_mV=1.e3*max(abs(heating)),
                    first=int(q["first"]),**out,
                    fixed_before=catches(out["fixed"]),corrected_before=catches(out["corrected"])),10)
        print(name,flush=True)


def identity():
    return dict(program=digest(Path(__file__)),adc=ADC_HASH,calculation=d.source(),
            options={k:asdict(v) for k,v in conditions().items()},
            thermal={k.__name__:digest(Path(k.__file__)) for k in (w,w.q,w.scan,w.pair)},
            wire=digest(EVIDENCE/"windings.csv"),temperature_capacity=w.heat_capacity(dict(w.ordered())["D63_1500"]))


def main(record=False):
    table=list(records())
    need(len(table)==195*len(conditions()),"unexpected number of voltage trajectories")
    save(EVIDENCE/"terminal_sample.csv",tab(table),record)
    save(EVIDENCE/"terminal_sample.json",canonical(identity()),record)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    cli.add_argument("--source",action="store_true")
    args=cli.parse_args()
    if args.source:need(digest(ROOT/"docs/datasheets/revc/force/ads8685.pdf")==ADC_HASH,"ADC data sheet revision")
    main(args.record)
