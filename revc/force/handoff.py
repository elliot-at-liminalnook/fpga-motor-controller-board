"""Issue a release command only after the simulated sensor supports that choice."""
from dataclasses import dataclass,replace
import argparse
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import GF,EVIDENCE
from .setdown import carry,prepare,assess,NEW
from .tap_lift import TAPS,PRIOR,WARM,HIGH,PRECISE,Meter
from .finger import INPUT,FS
from .reference import rounded


@dataclass(frozen=True)
class Policy:
    name:str
    meter:Meter=TAPS
    velocity:float=.005
    evidence:float=.034
    gain:float=.011
    extra:float=.10

    def scene(self,i,seed=NEW,setup=None):
        def apply(scene):
            self.meter.install(scene)
            if setup:setup(scene)
        s=carry(i,seed,apply)
        s.rule.update(place_velocity_tau=self.velocity,place_check_tau=self.evidence,place_ratio=self.gain)
        return s


MIXED=Policy("mixed averaged")
RAW=Policy("mixed raw",TAPS,0.,0.,.017,0.)
FINE=replace(RAW,name="precision raw",meter=HIGH)
FILTER=Policy("precision averaged",HIGH,.003,.014)
ORIGINAL=replace(RAW,name="original",meter=PRIOR)
DRIFT=replace(MIXED,name="mixed warm",meter=WARM)
STEADY=replace(FILTER,name="precision warm",meter=PRECISE)


@dataclass(frozen=True)
class Notice:
    inferred:bool
    failed:bool
    pressure_trip:bool
    weight:float
    residual:float

    def accept(self):
        return (self.inferred and not self.failed and not self.pressure_trip and
                self.weight>=.035 and self.residual<=.5*self.weight)


def gate(history):
    a,b,z=history
    halted=bool(z.denied[-1] or max(a.digital) or max(b.digital) or max(a.over) or max(b.over))
    return Notice(bool(z.place_done[-1]),bool(z.place_fault[-1]),halted,
                  z.place_weight[-1],z.place_slow[-1])


def program(s,policy,bias=0.,fault=""):
    return prepare(s,"continue_down",bias,fault,.505+policy.extra)


def branch(s):
    """Stop one interval before the release profile, then replay the identical
    history plus an approved release or a short bounded continuation of the
    pre-existing grip. No resumption after a denial. No load from the plant
    enters the decision.
    """
    low,stop=s.plan.marks()[2:4]
    history=s.run(end=low)
    note=gate(history)
    return finish(s,history,note.accept()),note


def finish(s,history,accepted):
    low,stop=s.plan.marks()[2:4]
    need(len(history.block)==low and (not accepted or gate(history).accept()),
         "release requires primary clearance")
    if accepted:
        g=s.run()
    else:
        end=low+FS//10
        need(end<stop,"observe denial only before explicit withdrawal")
        requests=tuple(x[:end].copy() for x in s.commands)
        for u in requests:
            need(not np.any(u[low:,list(INPUT).index("withdraw")]),"withdrawal wins")
            u[low:,0]=u[low-1,0]
        hold=replace(s,commands=requests,rule=s.rule|dict(place_until=low))
        g=hold.run(end)
    for initial,complete in zip(history,g):
        need(np.array_equal(initial,complete[:low]),"prefix changed after gate")
    return g


def record(s,policy,bias=0.,fault=""):
    sim,start,land=program(s,policy,bias,fault)
    low,stop=sim.plan.marks()[2:4]
    g,note=branch(sim)
    a,b,z=g
    truth=s.block["mass"]*9.80665
    terminal=slice(low-FS//100,low)
    contact=min(z.floor[terminal])>0. and not np.any(z.height[terminal])
    floor=np.mean(z.floor[terminal])
    allow=bool(note.accept())
    after=z.height[low:stop]
    if allow:
        outcome=assess(sim,start,land,g,"continue_down",bias,fault,.505+policy.extra)
        delivered=outcome["completed"]
        released=outcome["cleared"]
    else:
        delivered=released=0
    available=bool(max(z.height[:start])>=.018)
    impact=np.convolve(z.floor[start:stop]-truth,np.ones(FS//200)/(FS//200),mode="valid")
    supported=bool(contact and available)
    strong=min(min(t.least[low:]) for t in (a,b))
    return rounded(dict(i=s.meta["i"],seed=s.meta["seed"],name=policy.name,mm_error=bias*.001,
         mass_g=1000.*s.block["mass"],fault=fault,std_mN=1000.*s.sensors["whole_std"],
         start_offset_gf=(s.sensors["whole_a"]+s.sensors["whole_b"])/GF,
         speed_ms=policy.velocity*1000.,check_ms=policy.evidence*1000.,
         added_ms=policy.extra*1000.,inferred=int(note.inferred),reported=int(note.failed),
         stopped=int(note.pressure_trip),allowed=int(allow),original=int(z.place_direct[low-1]),
         completed=int(delivered),clear=int(released),supported=int(contact),
         lifted=int(available),unsupported=int(allow and not contact),
         wrong_drop=int(allow and not supported),late_lift=int(allow and np.any(after)),
         denied_holds=int(not allow and strong>0.),weight_gf=note.weight/GF,
         residual_gf=note.residual/GF,actual_gf=(truth-floor)/GF,
         floor_gf=floor/GF,early_peak_N=max(impact),rise_um=max(after)*1.e6,
         final_touch_N=strong,max_N=max(max(a.peak),max(b.peak)),
         hold_ms=0. if allow else len(after)*1000./FS),8)


def summary(d):
    keys=("name","seed","mm_error","fault","std_mN","speed_ms","check_ms","added_ms")
    totals=("lifted","original","inferred","reported","stopped","allowed","supported","unsupported",
            "wrong_drop","late_lift","denied_holds","completed","clear")
    return rounded({k:d[0][k] for k in keys}|dict(n=len(d))|
           {k:sum(i[k] for i in d) for k in totals}|dict(
           min_resid_gf=min(r["actual_gf"] for r in d),max_resid_gf=max(r["actual_gf"] for r in d),
           vertical_N=max(r["early_peak_N"] for r in d),
           worst_N=max(r["max_N"] for r in d)),8)


def line(d):
    return tuple(d[k] for k in ("name","mm_error","fault","lifted","reported","inferred",
                 "allowed","unsupported","late_lift","completed","vertical_N"))


def evaluate(q,seed,n,variants):
    data=[[] for v in variants]
    for i in range(n):
        s=q.scene(i,seed)
        for k,(bias,fault) in enumerate(variants):
            row=record(s,q,bias,fault)
            data[k].append(row)
            print(q.name,bias,fault,i,*(row[x] for x in
                ("allowed","completed","reported","unsupported","late_lift","actual_gf")),flush=True)
    for group in data:
        print(*line(summary(group)),flush=True)
    return data


def main(record_all):
    data=[]
    rows=[]
    for q in (RAW,MIXED,FINE,FILTER,DRIFT,STEADY):
        n=6 if q in (RAW,FINE) else 18
        group=evaluate(q,NEW,n,[(0.,"")])[0]
        data+=group
        rows.append(summary(group))
    save(EVIDENCE/"handoff.csv",tab(rows),record_all)
    save(EVIDENCE/"handoff_cases.csv",tab(data),record_all)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
