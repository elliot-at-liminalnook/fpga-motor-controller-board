"""Common job schedules and objective tests. No cost or policy in scoring.

Use the original surface functions, specimen generator and 8:1 control
for the expensive reference. Reference reaction, measured signal and
command have different names. All times in s and forces in N internally.
"""
from __future__ import annotations
from dataclasses import dataclass
from functools import lru_cache
import numpy as np
from . import GF
from .learn import check
from .. import finger
from ..alternates import DIRECT
from ..grip_panel import selected
from ..encounter import specimen,seconds
from ..grip_drive import MATCH
from ..unseen import spectrum,PADS
from ..transition import Cycle


HZ=finger.FS
W=seconds(.045)
PULSE=seconds(.2)
BASE=seconds(.44+.15+.25)
PRESS=(1,2,3,4,5,10)
NAMES=("","Touch","Fragile","One gram","Hold","Squeeze","Lift",
       "Slip","Obstruction","Let go","Track")
# Separate whole populations. Final draw is allocated after selection.
POP={"train":3267414,"tune":41096802,"development":317126940,
     "transfer":240508073,"choice":9556891}


@dataclass(frozen=True)
class Case:
    index:int
    seed:int
    gap:float
    material:str
    world:dict
    controller:dict
    tables:np.ndarray

    def inputs(self,job,change=0.):
        target,opening=schedule(job,change)
        return finger.schedule(len(target)/HZ,target=target,surface=self.gap,withdraw=opening)


@lru_cache(maxsize=24)
def sample(seed,index):
    check(0<seed<2**30 and 0<=index<100000,"device index")
    name=PADS[index%len(PADS)]
    page=seed+133247*(index//64)
    i=index%64
    setup=selected()
    gap,w=specimen(i,setup["stage"],page)
    w["tip_mass"]*=setup["place"]
    w.update(setup["extra"])
    # Price the lifting configuration's larger bridge, keeping a generous
    # well-calibrated reference for normal operation. The exact original
    # range is used in the separate validation fixture.
    w.update(DIRECT.nominal)
    return Case(index,seed,gap,name,w,setup["law"],spectrum(i,True,page))


@lru_cache
def schedule(job,change=0.):
    check(job in PRESS and (job==3 or not change) and change in (-1,0,1),"job or change")
    if job==1:
        r=np.full(seconds(.440),GF)
    elif job==2:
        r=np.full(seconds(.900),.10)
        r[seconds(.5):]=0.
    elif job==5:
        r=MATCH.inputs(.001)[:,0].copy()
    else:
        setup=Cycle(high=4.5 if job==3 else 1.,shape=MATCH.shape)
        r=np.empty(BASE+(PULSE*2 if job==3 else seconds(1.)))
        r[:BASE]=setup.inputs(.001)[:BASE,0]
        # Match the original rise only, then hold until the test.
        r[seconds(.59):]=setup.high
        if job==3:
            r[BASE:BASE+PULSE]+=change*GF
        elif job==10:
            t=np.arange(seconds(1.))/HZ
            r[BASE:]+=.10*np.sin(2*np.pi*5.*t)
    opening=np.asarray(r==0.,dtype=float)
    r.flags.writeable=False
    opening.flags.writeable=False
    return r,opening


def original(a,job,change=0.,world=None,loop=None):
    return finger.run(a.inputs(job,change),a.world|(world or {}),
                      a.controller|(loop or {}),a.tables)


def worst(values):
    return float(np.max(abs(values)))


def rms(x):
    return float(np.sqrt(np.mean(x*x)))


def first(x):
    return int(np.argmax(x)) if np.any(x) else len(x)


def common(y):
    check(len(y)>W and np.isfinite(np.asarray(y).view(np.float64)).all(),"invalid trace")
    distance=1e3*max(worst(y.x),worst(y.finger),worst(y.carrier))
    trip=bool(np.any(y.digital) or np.any(y.over))
    tail=y.peak[-seconds(.05):]
    # A force-free compliant layer may still be touching. The caller
    # separately checks geometric separation wherever opening is required.
    return dict(valid=int(distance<=8. and not trip),trip=int(trip),
                travel_mm=distance,peak_N=float(np.max(y.peak)),
                last50ms_N=float(max(tail)),phase_A=float(np.max(y.max_amp)),
                winding_J=float(y.heat[-1]),source_J=float(y.source[-1]),
                read_rms_gf=rms(y.estimated-y.actual)/GF)


def settle_time(y,target,lo,hi,tol):
    k=np.flatnonzero(np.abs(y.actual[lo:hi]-target)>tol)
    return 1000.*(k[-1]+1)/HZ if len(k) else 0.


def grade(job,y,gap):
    r,opening=schedule(job)
    check(len(y)==len(r) and job!=3,"wrong single length or missing control")
    d=common(y)
    f=y.actual
    end=first(opening)
    top=d["peak_N"]
    final=f[end-W:end]-r[end-W:end]
    d.update(first_ms=1000.*first(y.peak>0.)/HZ,
             tail_worst_gf=worst(final)/GF,tail_bias_gf=float(np.mean(final))/GF,
             open_um=1e6*float(np.min(gap-y.finger[-seconds(.05):])))
    ok=bool(d["valid"])
    if job in (1,2):
        tol=.5*GF if job==1 else .01
        d["settle_ms"]=settle_time(y,r[0],0,end,tol)
        ok &= worst(final)<=tol
        ok &= (top<=2*GF if job==1 else top<.15)
    elif job==4:
        e=f[-seconds(.8):]-1.
        d.update(hold_peak_N=worst(e),hold_mean_N=float(np.mean(e)))
        ok &= worst(e)<=.05 and abs(d["hold_mean_N"])<=.02
    elif job==5:
        start,_,high,_,back,_=MATCH.marks()
        d.update(first_worst_gf=worst(f[start-W:start]-GF)/GF,
                 first_top_gf=float(np.max(y.peak[:start]))/GF,
                 grip_worst_N=worst(f[high-W:high]-4.),
                 lightest_N=float(np.min(y.least[start:back])))
        ok &= (d["first_top_gf"]<=2. and d["first_worst_gf"]<=.5 and
               worst(final)<=.5*GF and d["lightest_N"]>0. and top<4.4 and
               d["grip_worst_N"]<=.08)
    elif job==10:
        e=f[-seconds(.8):]-r[-seconds(.8):]
        d.update(track_rms_N=rms(e),track_peak_N=worst(e))
        ok &= d["track_rms_N"]<=.025 and d["track_peak_N"]<=.075
    else:
        raise ValueError(job)
    if job in (2,5):
        ok &= d["last50ms_N"]==0. and d["open_um"]>0.
    return d|dict(success=int(ok))


def stepwindows(y):
    check(len(y)==BASE+2*PULSE,"bad pulse length")
    return np.array([y.actual[k-W:k] for k in (BASE,BASE+PULSE,BASE+2*PULSE)])


def adjustments(recordings):
    check(set(recordings)=={-1,0,1},"three matched trials")
    stats=[common(y) for y in recordings.values()]
    # Match the complete prefix up to the first change including all noise.
    ref=recordings[0]
    base=stepwindows(ref).mean(axis=1)
    d={k:max(q[k] for q in stats) for k in stats[0] if k!="valid"}
    d["valid"]=min(q["valid"] for q in stats)
    ripple=absolute=relative=0.
    for change,y in recordings.items():
        check(np.array_equal(ref[:BASE],y[:BASE]),"pulse history leaked")
        vals=stepwindows(y)
        means=vals.mean(axis=1)
        diff=(means[1]-np.array([means[0],base[1],means[2]]))/GF
        want=np.array([4.5,4.5+change*GF,4.5])
        ripple=max(ripple,worst(np.ptp(vals,axis=1))/GF)
        absolute=max(absolute,worst(means-want))
        relative=max(relative,worst(diff-change))
        k={1:"up",0:"still",-1:"down"}[change]
        d[k+"_gf"]=float(diff[0])
        d[k+"_matched_gf"]=float(diff[1])
        d[k+"_return_gf"]=float(diff[2])
    return d|dict(relative_gf=relative,absolute_N=absolute,ripple_gf=ripple,
                  success=int(d["valid"] and ripple<=2. and absolute<=.10 and relative<=.25))


def evaluate(device,job,engine=original):
    if job==3:
        return adjustments({i:engine(device,3,i) for i in (0,1,-1)})
    return grade(job,engine(device,job),device.gap)
