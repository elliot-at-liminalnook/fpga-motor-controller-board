"""Learn a requested repeating force in the presence of motor and contact dynamics."""
import argparse
from dataclasses import dataclass,replace
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,OUT,GF
from .oscillate import Tone,bench,traces,errors,direct,NEW
from .distal import BEAM,USE,REDUCED
from .reference import rounded,rms
from .finger import INPUT,FS,balance

NEXT=5196272
LIGHT=replace(USE,name="both",mass_g=1.,redistribute=False)


@dataclass(frozen=True)
class Period:
    name: str="learn"
    rate: float=.34
    ahead: float=.70
    auto: float=0.
    limit: float=.035
    delay: float=.000325
    forecast: bool=False
    release: float=0.

    def law(self,t):
        def add(c,x,m,ref):
            if self.forecast:
                # An open-loop, known periodic command. Apply a fixed
                # time advance without learning an individual contact.
                v=t.phase(np.arange(len(ref)))
                sign=np.sign(ref[0])
                x[m:,0]+=sign*t.size*np.sin(v+np.deg2rad(self.ahead*t.Hz))-ref
            if self.rate:
                c.update(period=t.period,period_gain=self.rate,period_lead=t.Hz*self.ahead,
                         period_bound=self.limit,period_auto=self.auto,period_delay=self.delay)
                x[m:,list(INPUT).index("repeat")]=1.
            if self.release:c["plan_release"]=self.release
        return add


LEARN=Period()
PREDICT=Period("scheduled",rate=0.,forecast=True)
RAW=Period("raw",rate=0.)


def play(i,t=Tone(),a=LIGHT,p=LEARN,seed=NEW,which=(1,-1),change=None):
    rig=bench(i,t,seed=seed,adjust=a.apply(i,seed,t))
    if change:change(rig,t)
    return rig,dict(traces(rig,t,p.law(t),which))


def stats(t,rig,y,sign=1):
    u,w,c,z,meta=rig
    k=meta["first"]
    j=k+t.window.start
    target=t.load+sign*t.draw(t.window.stop)
    amp=y.actual[k:]
    delta=(amp-target)/GF
    err=errors(t.load+sign*(amp[t.window]-t.load),t)
    # Each complete cycle is a separate interval of mechanical time.
    count=len(delta)//t.period
    xx=delta[:count*t.period].reshape(count,-1)
    levels=np.sqrt(np.mean(xx**2,axis=1))
    high=np.flatnonzero(levels>.25)
    lost=(high[-1]+1) if len(high) else 0
    first=lost*t.period*1.e3/FS if lost<len(levels) else None
    d=(y.corrected[j:]-target[t.window])/GF
    peak=max(y.peak)
    reached=bool(np.min(y.least[k:])>0. and not max(y.over) and not max(y.digital)
         and peak<1.10*t.load and max(np.max(abs(y[q])) for q in ("x","carrier","finger"))<.008)
    h=sign*direct(y.corrected[j:],t)/t.size
    v=(y.corrected[j:]-amp[t.window])/GF
    P=t.phase(np.arange(t.window.start,t.window.stop))
    third=abs(2.*np.mean(amp[t.window]*np.exp(3j*P)))/GF
    return err|dict(held=int(reached),first_ms=first,peak_N=peak,
        peak_A=max(y.max_amp),digital=max(y.digital),over=max(y.over),blocked=max(y.repeat_block),
        onset_gf=levels[0],first4_gf=rms(xx[:4].ravel()),third_gf=third,
        firstmax_gf=max(abs(delta)),late_current_A=rms(y.q[j:]),
        late_heat_W=(y.heat[-1]-y.heat[j-1])*FS/(len(y)-j),
        read_gf=rms(d),sensor_gf=rms(v),seen_gain=abs(h),seen_deg=np.angle(h,deg=True),
        mean_read_gf=np.mean(d),read_bias_gf=np.mean(v),
        correction_gf=max(abs(y.adjustment[k:]))/GF,limit_phase=y.repeat_phase[-1],
        last_error_gf=y.repeat_error[-1]/GF,
        late_peak_gf=max(abs(amp[t.window]-target[t.window]))/GF,
        balance_nJ=max(abs(balance(y)))*1.e9)


def one(i,t=Tone(),a=LIGHT,p=LEARN,seed=NEW,change=None):
    rig,ys=play(i,t,a,p,seed,change=change)
    m=rig[-1]
    j=m["first"]+t.window.start
    A=stats(t,rig,ys[1])
    B=stats(t,rig,ys[-1],-1)
    pair=direct(.5*(ys[1].actual[j:]-ys[-1].actual[j:]),t)/t.size
    contact=A["held"] and B["held"]
    check=not (A["blocked"] or B["blocked"])
    worst=max(A["rms_gf"],B["rms_gf"])
    return rounded(dict(sensor=a.name,law=p.name,i=i,material=m["material"],seed=seed,Hz=t.Hz,
             loss=a.loss,refine=a.refine,load_N=t.load,change_gf=t.size/GF,
             task=int(contact and check),under=int(contact and check and A["rms_gf"]<=.25),
             either_gf=worst,both=int(contact and check and worst<=.25),
             pair_gain=abs(pair),pair_phase=np.angle(pair,deg=True),
             negative_gf=B["rms_gf"],neg_block=B["blocked"])|A,8)


def summary(d):
    def f(key):return np.array([i[key] for i in d if i[key] is not None])
    def q(key,p=95,ab=False):
        values=f(key)
        return float(np.percentile(abs(values) if ab else values,p)) if len(values) else None
    row={k:d[0][k] for k in ("sensor","law","seed","Hz","load_N","change_gf","loss","refine")}
    return rounded(row|dict(n=len(d),held=sum(f("held")),task=sum(f("task")),
       under=sum(f("under")),both=sum(f("both")),rms50_gf=q("rms_gf",50),
       rms95_gf=q("rms_gf"),worst_gf=q("either_gf",100),peak_gf=q("peak_gf",100),
       peak_all_gf=q("firstmax_gf",100),onset50_gf=q("onset_gf",50),
       gain05=q("pair_gain",5),gain50=q("pair_gain",50),gain95=q("pair_gain"),
       phase95=q("pair_phase",95,True),bias95_gf=q("bias_gf",95,True),
       other95_gf=q("other_gf"),third95_gf=q("third_gf"),
       read95_gf=q("read_gf"),sense95_gf=q("sensor_gf"),final95_gf=q("last_error_gf"),
       bounded_gf=q("correction_gf",100),settled=len(f("first_ms")),
       ms50=q("first_ms",50),ms95=q("first_ms"),heat_W=q("late_heat_W"),
       balance_nJ=q("balance_nJ",100)),8)


def family():
    for h in (50,80,100):
        for a in (BEAM,USE,REDUCED,LIGHT):
            for p in ((RAW,PREDICT,LEARN) if a==LIGHT else (LEARN,)):
                yield Tone(h),a,p


def main(record):
    out=[]
    cases=[]
    for t,a,p in family():
        group=[one(i,t,a,p) for i in range(15)]
        s=summary(group)
        print(a.name,t.Hz,p.name,*(s[k] for k in ("both","rms50_gf","rms95_gf","worst_gf",
                         "gain95","ms50","bias95_gf","other95_gf")),flush=True)
        out.append(s)
        cases+=group
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/"harmony_all.csv").write_text(tab(cases))
    save(EVIDENCE/"harmony.csv",tab(out),record)
    selection=[r for r in cases if r["Hz"] in (50,80) and r["law"]=="learn" and r["i"] in (4,6,7)]
    save(EVIDENCE/"harmony_cases.csv",tab(selection),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
