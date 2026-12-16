"""How does locked-rotor current accuracy survive movement?

Drive a large virtual flywheel with a constant resisting torque, keeping
speed nearly constant. Motor performance in this fixture is not a
measurement of an object's contact pressure.
"""
from dataclasses import dataclass,replace
import argparse
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,OUT,GF
from .finger import run,schedule,balance,FS
from .clock_phase import MOTOR
from .clock_steps import EDGES
from .receiver import QUIET,controller,timing,entry
from .reference import rounded,rms


RATIO=8./.035
SEED=582090
RATES=(0.,.01,.05,.1,.25,.50,.75,.9,1.)
REQUEST=(.0013,.5,1.4,-1.4)


@dataclass(frozen=True)
class Fixture:
    key:str
    jitter:float=0.
    delay:float=100.
    hz:float=10000.
    count:int=14
    noise:float=1.
    freeze:int=1
    override:float|None=None
    supply:float=12.
    supply_read:float|None=None
    lag_ns:float=0.

    def world(self,arm,i,speed,angle,detail=1):
        w=QUIET.response(inductance=1.,match=1.,noise=self.noise,
                         hold=self.freeze,extra=.005)
        t=timing(arm,self.lag_ns) if self.override is None else self.override
        return w|EDGES|dict(seed=SEED+127*i,magnet=0.,ratio=8.,commutation=angle,
            load_mass=100.,viscous=0.,v0=speed,bus=self.supply,
            read_us=self.delay,rate=self.hz,bits=self.count,sigma_deg=self.jitter,
            shape_deg=0.,third_deg=0.,sample_phase=t*.12,edge_steps=detail)

    def loop(self,arm,angle):
        return controller(arm)|dict(drive=2.,kinematic=RATIO,origin=angle,
            bus=self.supply_read or self.supply,factor=MOTOR)


BASE=Fixture("default")
FAST=Fixture("fast",delay=5.,hz=20000.)
NOISY=replace(BASE,key="noisy",jitter=.06)
IDEAL=replace(FAST,key="ideal",delay=0.,count=20,noise=0.,freeze=0)
SHIFT=replace(BASE,key="late",override=1.1)
UNHELD=replace(BASE,key="no hold",freeze=0)


def motion(arm,cfg,speed,q,i=0,seconds=.060,angle=None,detail=1):
    if angle is None:angle=.37+i*2.126
    w=cfg.world(arm,i,speed,angle,detail)
    c=cfg.loop(arm,angle)
    # Evolving resistance is omitted. Load changes sign on regeneration.
    u=schedule(seconds,current=q,surface=1.,external=MOTOR*q)
    y=run(u,w,c)
    need(not np.any(y.actual) and max(abs(y.v-speed))<.05,"speed fixture")
    return y


def score(arm,cfg,speed,q,i=0,seconds=.06,detail=1,full=None):
    if full is None:full=motion(arm,cfg,speed,q,i,seconds,detail=detail)
    y=full[round(.010*FS):]
    e=y.q-q
    width=np.column_stack((y.pu,y.pv,y.pw))
    rail=np.min(np.minimum(width,1.-width),axis=1)
    ideal=1.5*q*q*.765
    excess=FS*float(full.heat[-1]-full.heat[len(full)-len(y)-1])/len(y)-ideal
    hits=np.flatnonzero(full.current_fault)
    return rounded(dict(axis="C" if arm else "RTL",config=cfg.key,device=i,detail=detail,
         speed_m_s=speed,target_A=q,electrical_Hz=speed*RATIO*7./(2.*np.pi),
         rpm=speed*RATIO*30./np.pi,actual_m_s=np.mean(y.v),span_m_s=np.ptp(y.v),
         bias_mA=1000.*np.mean(e),rms_mA=1000.*rms(e),worst_mA=1000.*max(abs(e)),
         iq_sd_mA=1000.*np.std(y.q),read_mA=1000.*np.mean(y.q_adc-q),
         d_read_mA=1000.*np.mean(y.d_adc),iq_pp_A=max(y.current_pp),
         peak_A=max(full.max_amp),edge_ns=min(y.edge_margin_ns),min_duty=min(rail),
         at_rail_pct=100.*np.mean(rail<.08001),
         stale_pct=100.*np.mean(y.frozen_inputs)/(6.*3),nearest=sum(y.close_samples),
         trip=int(max(full.current_fault)),first_us=float(hits[0]/FS*1.e6) if len(hits) else None,
         ideal_W=ideal,extra_W=excess,source_W=(full.source[-1]-full.source[-1-len(y)])*FS/len(y),
         misdirected_pct=100.*np.mean(y.q*q<0.),max_balance_uJ=1.e6*max(abs(balance(full)))),9)


def series(arm,devices=3,rates=RATES,amps=REQUEST,options=(BASE,FAST,NOISY,IDEAL,SHIFT,UNHELD)):
    for cfg in options:
        for speed in rates:
            for q in amps:
                for i in range(devices):
                    yield score(arm,cfg,speed,q,i)


def summary(records):
    keys=list(dict.fromkeys((x["axis"],x["config"],x["speed_m_s"],x["target_A"]) for x in records))
    for axis,mode,v,target in keys:
        sub=[x for x in records if (x["axis"],x["config"],x["speed_m_s"],x["target_A"])==
                                 (axis,mode,v,target)]
        def f(k):return np.asarray([x[k] for x in sub])
        yield rounded(dict(axis=axis,config=mode,speed_m_s=v,target_A=target,tests=len(sub),
            runs=sum(f("trip")==0),med_bias_mA=np.median(f("bias_mA")),
            med_rms_mA=np.median(f("rms_mA")),hi_rms_mA=max(f("rms_mA")),
            peak_mA=max(f("worst_mA")),low_edge_ns=min(f("edge_ns")),
            most_stale_pct=max(f("stale_pct")),rail_pct=max(f("at_rail_pct")),
            worst_reverse_pct=max(f("misdirected_pct")),hi_extra_W=max(f("extra_W")),
            worst_uJ=max(f("max_balance_uJ")),under_gf=sum(f("rms_mA")*MOTOR*.001<=GF)),9)


def main(record):
    data=[]
    for arm in (True,False):
        with entry(arm):
            data.extend(series(arm))
    rows=list(summary(data))
    OUT.mkdir(parents=True,exist_ok=True)
    save(EVIDENCE/"spin.csv",tab(rows),record)
    (OUT/"spin_cases.csv").write_text(tab(data))
    print(tab([x for x in rows if x["config"]=="default" and x["target_A"]==1.4]))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
