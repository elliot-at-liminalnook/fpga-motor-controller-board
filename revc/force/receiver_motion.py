"""Measure how far an electrical improvement propagates to a moving contact."""
from dataclasses import dataclass
import argparse
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,OUT
from .finger import balance
from .receiver import STANDARD,QUIET,entry,timing,controller
from .clock_steps import EDGES
from .coil_driver import stage
from .linkage import FEATHER,FIRM,STRONG,TEST,measure
from .reference import rounded


@dataclass(frozen=True)
class Test:
    label:str
    probe:object=None
    arm:bool=True
    warm:float=0.
    match:float=1.
    noise:float=1.
    extra:float=.005
    advance:int=1
    correction:bool=True
    strength:float=.38

    def install(self,rig,task):
        x,w,c,z,m=rig
        if not self.probe:return
        read=self.probe.response(noise=self.noise,spread=.2,inductance=1.,
            match=self.match,heat=self.warm,bias=1.,gain=.001,extra=self.extra)
        read["adc_gain"]*=w.get("adc_gain",1.)
        w.update(EDGES|read|dict(sample_phase=timing(self.arm)*.12))
        c.update(controller(self.arm,self.correction)|dict(advance=self.advance,strength=self.strength))


OLD=Test("simple")
SMALL=Test("normal",STANDARD)
FINE=Test("quiet",QUIET)
COLD=Test("no noise",QUIET,noise=0.)
RAW=Test("no filter",QUIET,match=0.)
LOGIC=Test("clocked",QUIET,arm=False)
HOT=Test("warm",QUIET,arm=False,warm=40.)
CASES=(OLD,SMALL,FINE,COLD,RAW,LOGIC,HOT)
TASKS={"gentle":FEATHER,"grip":FIRM,"strong":STRONG}


def run(i,task,setting,seed=TEST,**kw):
    with entry(setting.arm):
        return stage(i,task,seed=seed,extra=setting.install,**kw)


def score(i,task,setting,seed=TEST,**kw):
    case=run(i,TASKS[task],setting,seed,**kw)
    t,_,rig,y,_=case
    r=measure(*case)
    window=slice(rig[4]["start"],rig[4]["end"])
    a=y[window]
    x=a.q_adc-a.q
    select="i material seed peak_gf approach_gf held usable trigger track rms_gf extreme_gf " \
           "read_error_gf gain_last peak_A travel_pct balance_nJ total_W peak_time_ms " \
           "mean_gf settled_gf base_gf lowest_gf stuck_pct"
    row=dict(task=task,run=setting.label,group=seed,**{k:r[k] for k in select.split()})
    low=min(np.min(y.least),np.min(y.actual))
    need(low>=0. and len(a)>10,"comparison interval")
    return row|rounded(dict(near=int(sum(y.close_samples)),stale=int(sum(y.frozen_inputs)),
        beyond=int(sum(y.over_range)),fault=int(max(y.current_fault)),
        lost=int(np.any(a.least<=0.)),peak_input_A=max(y.peak_sensor_A),
        min_edge_ns=min(y.edge_margin_ns) if setting.probe else None,
        average_mA=np.mean(a.q)*1000.,measurement_mA=np.mean(x)*1000.,
        sensor_sd_mA=np.std(x)*1000.,peak_current_A=max(y.max_amp),
        energy_uJ=max(abs(balance(y)))*1.e6),9)


def series(task,setup,n=12,seed=TEST):
    return [score(i,task,setup,seed) for i in range(n)]


def summary(rows):
    def v(k):return np.array([x[k] for x in rows])
    a=rows[0]
    return rounded(dict(task=a["task"],run=a["run"],n=len(rows),
        usable=sum(v("usable")),tracked=sum(v("track")),full=sum(v("trigger")),
        lost=sum(v("lost")),stopped=sum(v("fault")>0),near=sum(v("near")),frozen=sum(v("stale")),
        over=sum(v("beyond")),median_gf=np.median(v("rms_gf")),high95_gf=np.percentile(v("rms_gf"),95),
        max_gf=max(v("extreme_gf")),low_gf=min(v("lowest_gf")),bias_gf=np.median(abs(v("mean_gf"))),
        sense_mA=np.median(v("sensor_sd_mA")),bias_mA=np.median(abs(v("measurement_mA"))),
        min_edge_ns=None if a["min_edge_ns"] is None else min(v("min_edge_ns")),
        worst_energy_uJ=max(v("energy_uJ")),max_W=max(v("total_W"))),8)


def main(record):
    data=[]
    groups=[]
    OUT.mkdir(exist_ok=True,parents=True)
    for t in TASKS:
        for s in CASES:
            sub=series(t,s)
            data.extend(sub)
            stamp=summary(sub)
            groups.append(stamp)
            print(t,s.label,stamp["full"],stamp["median_gf"],stamp["max_gf"],
                  stamp["worst_energy_uJ"],flush=True)
    save(EVIDENCE/"receiver_motion.csv",tab(groups),record)
    save(EVIDENCE/"receiver_motion_cases.csv",tab(data),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
