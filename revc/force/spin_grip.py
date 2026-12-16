"""Does reducing motor lag improve delivered force on the hand?"""
import argparse
import csv
from dataclasses import dataclass
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE
from . import receiver_motion as contact
from .reference import rounded
from .receiver import QUIET,timing


@dataclass(frozen=True)
class Change(contact.Test):
    hz:float=0.
    cycles:int=3
    speed:float=0.

    def install(self,rig,task):
        super().install(rig,task)
        x,w,c,z,m=rig
        need(w["rate"]==20000 and w["read_us"]==16. and 2<=self.cycles<=3,
             "matched angle timing")
        w["sample_phase"]=timing(self.arm)*.04*self.cycles
        c.update(phase_points=6,phase_stride=1,phase_us=16.-(25.+37.5/self.cycles),
                 track_hz=self.hz,track_age=1,phase_speed=self.speed,
                 carrier=self.cycles,samples=2*self.cycles)


CASES=(Change("line",QUIET),Change("trim",QUIET,hz=420.),
       Change("wide trim",QUIET,hz=420.,cycles=2),
       Change("rate",QUIET,speed=1.),
       Change("logic trim",QUIET,arm=False,hz=420.))


def extract(i,task,setup):
    case=contact.run(i,contact.TASKS[task],setup)
    x,_,rig,y,_=case
    data=contact.measure(*case)
    a=y[rig[4]["start"]:rig[4]["end"]]
    need(min(y.actual)>=0. and max(abs(y.extra_A))<=.12000001,
         "normal force or correction authority")
    return dict(task=task,config=setup.label,**{k:data[k] for k in
       "i material held usable track trigger rms_gf extreme_gf peak_gf gain_last mean_gf read_error_gf".split()})|rounded(dict(
       max_extra_mA=max(abs(y.extra_A))*1000.,p99_extra_mA=np.percentile(abs(a.extra_A),99.)*1000.,
       current_mA=np.sqrt(np.mean((a.q-a.amps)**2))*1000.,
       move_mA=np.sqrt(np.mean((y.q-y.amps)**2))*1000.,
       peak_input_A=max(y.peak_sensor_A),peak_A=max(y.max_amp),
       balance_uJ=max(abs(contact.balance(y)))*1.e6,
       fault=int(max(y.current_fault)),angle=int(max(y.angle_fault)),
       stale=int(sum(y.frozen_inputs)),near=int(sum(y.close_samples))),9)


def describe(rows,prior):
    def f(k):return np.array([r[k] for r in rows])
    return rounded(dict(task=rows[0]["task"],config=rows[0]["config"],n=len(rows),
       all=sum(f("trigger")),hold=sum(f("held")),track=sum(f("track")),
       gained=sum(int(r["trigger"])>p for r,p in zip(rows,prior)),
       lost=sum(int(r["trigger"])<p for r,p in zip(rows,prior)),
       median_gf=np.median(f("rms_gf")),high95_gf=np.percentile(f("rms_gf"),95.),
       max_gf=max(f("extreme_gf")),current_mA=np.median(f("current_mA")),
       move_mA=np.median(f("move_mA")),max_extra_mA=max(f("max_extra_mA")),
       high_extra_mA=max(f("p99_extra_mA")),peak_A=max(f("peak_A")),
       balance_uJ=max(f("balance_uJ")),faults=sum(f("fault")>0),
       bad_angles=sum(f("angle")>0),stale=sum(f("stale")),near=sum(f("near"))),9)


def main(record):
    with (EVIDENCE/"receiver_motion_cases.csv").open() as src:
        prior=list(csv.DictReader(src))
    groups=[];data=[]
    for task in contact.TASKS:
        for setup in (contact.FINE,*CASES):
            xs=[extract(i,task,setup) for i in range(12)]
            orig="quiet" if setup.arm else "clocked"
            matched=[r for r in prior if r["task"]==task and r["run"]==orig]
            need(len(matched)==12 and all(int(p["i"])==int(r["i"]) and
                 p["material"]==str(r["material"]) for r,p in zip(xs,matched)),"contact match")
            if setup is contact.FINE:
                need(all(float(p["rms_gf"])==float(r["rms_gf"]) and
                         float(p["extreme_gf"])==float(r["extreme_gf"]) and
                         int(p["trigger"])==r["trigger"] for r,p in zip(xs,matched)),
                     "changed quiet grip")
            data.extend(xs)
            stamp=describe(xs,[int(r["trigger"]) for r in matched])
            groups.append(stamp)
            print(task,setup.label,*(stamp[k] for k in
                  ("all","lost","median_gf","max_gf","move_mA","max_extra_mA")),flush=True)
    save(EVIDENCE/"spin_grip.csv",tab(groups),record)
    save(EVIDENCE/"spin_grip_cases.csv",tab(data),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
