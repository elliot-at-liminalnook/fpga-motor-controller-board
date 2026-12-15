"""Can the same finger go from one gram-force to a working grip and back?

The request generator knows only two forces and a time. It neither knows
the contact surface nor inspects feedback. A separate evaluator grades
the force delivered by the mechanical simulation.
"""
import argparse
from dataclasses import dataclass

import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,OUT,GF
from .backoff import command
from .encounter import specimen,seconds,settled
from .finger import run,balance,FS
from .landing import ARRIVE,SPRING
from .unseen import PADS,spectrum
from .reference import rounded

DEVELOP=183940
PANEL=2103086
FACE=SPRING|dict(face_mass=.00006)
CAUTIOUS=ARRIVE|dict(seek=.006)


@dataclass(frozen=True)
class Cycle:
    low: float=GF
    high: float=4.
    before: float=.44
    rise: float=.15
    during: float=.20
    fall: float=.15
    after: float=.40
    leave: float=.40
    shape: float=1.
    blend: float=0.

    def marks(self):
        need(self.low>0. and self.low<self.high and self.shape>0. and
             0.<=self.blend<=1. and min(self.rise,self.fall)>=1./FS and
             min(self.before,self.after,self.during,self.leave)>=.05,"force cycle")
        return tuple(np.cumsum([seconds(d) for d in (
            self.before,self.rise,self.during,self.fall,self.after,self.leave)]))

    def leg(self,x):
        # Zero velocity at both ends. The blend parameter distributes
        # travel between force space and a fractional power of force.
        w=x*x*(3.-2.*x)
        eased=w*self.high+(1.-w)*self.low
        curved=(w*self.high**self.shape+(1.-w)*self.low**self.shape)**(1./self.shape)
        return self.blend*eased+(1.-self.blend)*curved

    def inputs(self,gap,**kw):
        start,top,end,back,open_at,n=self.marks()
        u=command(self.low,open_at/FS,(n-open_at)/FS,gap,**kw)
        u[start:top,0]=self.leg(np.arange(top-start)/(top-start))
        u[top:end,0]=self.high
        u[end:back,0]=self.leg(np.arange(back-end,0,-1)/(back-end))
        return u


def cycle(i,seed=DEVELOP,place=.10,stage=FACE,law=CAUTIOUS,plan=Cycle(),
          style="mechanics",extra=None,**stimulus):
    gap,w=specimen(i,stage,seed,style)
    w["tip_mass"]*=place
    u=plan.inputs(gap,**stimulus)
    y=run(u,w|(extra or {}),law,spectrum(i,True,seed))
    return y


def window(error,width=.25):
    bad=np.flatnonzero(abs(error)>width)
    return (int(bad[-1])+1)*1.e3/FS if len(bad) else 0.


def measure(y,plan=Cycle()):
    start,top,end,back,open_at,n=plan.marks()
    need(len(y)==n,"length of force cycle")
    f=y.actual/GF
    p=y.peak/GF
    r=y.request/GF
    g=f-r
    step=seconds(.045)
    def fixed(k): return max(abs(g[k-step:k]))
    def rms(a,b): return np.sqrt(np.mean(g[a:b]**2))
    high=plan.high/GF
    low=plan.low/GF
    reach=1.e3*max(max(abs(y.x)),max(abs(y.carrier)),max(abs(y.finger)))
    ok=not np.any(y.digital) and not np.any(y.over)
    lo_ok=fixed(start)<=min(.25,.25*low) and max(p[:start])<=low+max(.50,.1*low)
    hi_ok=fixed(end)<=.25 and max(p[start:open_at])<=1.1*high
    stayed=not np.any(y.least[start:open_at]<=0.)
    back_ok=fixed(open_at)<=min(.25,.25*low) and stayed
    clear=not np.any(y.peak[-seconds(.05):]>0.)
    complete=ok and lo_ok and hi_ok and back_ok and clear
    settle=settled(abs(g[:start])<=min(.25,.25*low),seconds(.03))
    shift=settled(y.peak[open_at:]<=.01*GF,seconds(.015))
    jam=np.abs(y.actual-y.estimated)/GF
    return rounded(dict(entry_ok=int(lo_ok),strong_ok=int(hi_ok),return_ok=int(back_ok),
        clear=int(clear),contact=int(stayed),valid=int(ok and reach<=8.),
        completed=int(complete and reach<=8.),force_only=int(complete),
        trip=int(np.any(y.digital)),overload=int(np.any(y.over)),
        entry_ms=1.e3*settle/FS if settle is not None else None,
        first_gf=max(p[:start]),low_error_gf=fixed(start),
        up_error_gf=max(abs(g[start:top])),up_rms_gf=rms(start,top),
        up_spike_gf=max(g[start:top]),max_N=max(y.peak),
        high_error_gf=fixed(end),high_lock_ms=window(g[top:end]),
        high_ripple_gf=np.ptp(f[end-step:end]),down_error_gf=max(abs(g[end:back])),
        down_rms_gf=rms(end,back),bottom_gf=min(f[end:open_at]),
        residual_gf=max(p[back:open_at]),return_error_gf=fixed(open_at),
        return_lock_ms=window(g[back:open_at],min(.25,.25*low)),
        separated_ms=np.sum(y.free_fraction[start:open_at])*1.e3/FS,
        release_ms=shift*1.e3/FS if shift is not None else None,
        worst_sensor_gf=max(jam[start:open_at]),travel_mm=reach,
        drive_mm=1.e3*max(y.x-y.carrier),face_mm=1.e3*max(y.carrier-y.finger),
        speed_mm_s=1.e3*max(abs(y.v)),phase_A=max(y.max_amp),heat_J=y.heat[-1],
        balance_uJ=1.e6*max(abs(balance(y)))),8)


def compare(i,name,seed=DEVELOP,plan=Cycle(),**settings):
    y=cycle(i,seed=seed,plan=plan,**settings)
    return dict(experiment=name,i=i,material=PADS[i%len(PADS)],seed=seed,
                **measure(y,plan))


def summarize(rows):
    for label in dict.fromkeys(d["experiment"] for d in rows):
        a=[d for d in rows if d["experiment"]==label]
        need(len({d["i"] for d in a})==len(a),"repeated trial")
        def v(k):
            return np.array([d[k] for d in a if d[k] is not None])
        def risk(k):
            return round(float(np.percentile(v(k),95.)),6) if len(v(k)) else None
        def median(k):
            return float(np.median(v(k))) if len(v(k)) else None
        t={k:sum(v(k)) for k in ("entry_ok","strong_ok","return_ok","clear","contact",
             "valid","completed","force_only","trip","overload")}
        y=dict(first95_ms=risk("entry_ms"),first_gf=max(v("first_gf")),
               up95_gf=risk("up_error_gf"),median_up_gf=median("up_rms_gf"),
               up_gf=max(v("up_error_gf")),high95_gf=risk("high_error_gf"),
               worst_N=max(v("max_N")),high95_ms=risk("high_lock_ms"),
               down95_gf=risk("down_error_gf"),median_down_gf=median("down_rms_gf"),
               down_gf=max(v("down_error_gf")),bottom_gf=min(v("bottom_gf")),
               residual95_gf=risk("residual_gf"),return95_ms=risk("return_lock_ms"),
               return95_gf=risk("return_error_gf"),release95_ms=risk("release_ms"),
               extreme_gf=max(v("worst_sensor_gf")),travel_mm=max(v("travel_mm")),
               speed_mm_s=max(v("speed_mm_s")),phase_A=max(v("phase_A")),
               median_heat_J=median("heat_J"),balance_uJ=max(v("balance_uJ")))
        yield rounded(dict(experiment=label,n=len(a),**t,**y),8)


def matrix(options,n=64,seed=DEVELOP):
    for i in range(n):
        for label,settings in options:
            yield compare(i,label,seed,**settings)
        if i%8==7: print("grip transitions",i+1,flush=True)


FAST=CAUTIOUS|dict(velocity_limit=.13)
BOOST=FAST|dict(boost=11.,boost_error=.012)


def types():
    yield "deep",dict(place=1.)
    yield "near",dict()
    yield "quick",dict(law=ARRIVE)
    yield "speed",dict(law=FAST)
    yield "gain",dict(law=FAST|dict(integrate=4000.))
    yield "low_gain_boost",dict(law=BOOST)
    for shape in (.3,.5,.7):
        yield "shape"+str(shape),dict(plan=Cycle(shape=shape),law=BOOST)


def record_suite(name,options,n,seed,record=False):
    OUT.mkdir(parents=True,exist_ok=True)
    need(name.isidentifier() and name.startswith("grip_"),"reserved series identifier")
    path=EVIDENCE/(name+".csv")
    if path.exists():
        with path.open() as f:
            need(f.readline().startswith("experiment,n,entry_ok,"),"evidence collision")
    data=list(matrix(list(options),n,seed))
    (OUT/(name+".csv")).write_text(tab(data))
    stats=list(summarize(data))
    save(path,tab(stats),record)
    print(tab(stats),flush=True)
    return data


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    record_suite("grip_cycle",types(),64,DEVELOP,p.parse_args().record)
