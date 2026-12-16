"""Apply unannounced motion at the simulated object, including its velocity and work."""
from dataclasses import dataclass,replace
import argparse
import numpy as np

from ..held import need
from ..baseline import tab,save
from . import EVIDENCE,OUT,GF
from .agitation import EXTRA
from .harmony import RAW,LEARN,LIGHT,Tone,bench,NEW
from .finger import INPUT,FS,run,balance
from .reference import rounded,rms

SEED=7468240
MOVE=replace(LIGHT,loss=.14,refine=4)


@dataclass(frozen=True)
class Motion:
    rate: float=50.
    scale: float=1.                  # micrometres
    load: float=4.
    ahead: float=.12                 # armed hold before object starts
    active: float=.60
    after: float=.24
    catch: float=.10
    kind: str="sine"
    extra: float=0.
    smooth: bool=False
    @property
    def tone(self): return Tone(int(self.rate),.02,self.load,settle=self.ahead+self.active+self.after)
    @property
    def start(self): return round(FS*self.ahead)
    @property
    def length(self): return round(FS*self.active)
    @property
    def end(self): return self.start+self.length
    def motion(self,i,seed,n):
        # True position at frame boundaries. Interpolate linearly over
        # each frame. The controller does not receive this trajectory.
        a=np.zeros(n+1)
        need(self.end+1<len(a),"motion duration")
        t=np.arange(self.length+1)/FS
        rng=np.random.default_rng([911,i,seed])
        phi=rng.uniform(-np.pi,np.pi)
        if self.kind=="sine":
            cycles=t*(self.rate+self.extra)
            angle=phi+2.*np.pi*cycles
            turns=np.minimum(cycles,cycles[-1]-cycles)
            a[self.start:self.end+1]=np.sin(angle)*np.sin(.5*np.pi*np.minimum(1.,turns))**2
        elif self.kind=="bump":
            a[self.start:self.end+1]=-np.sin(np.pi*t/t[-1])**4
        elif self.kind=="rise":
            a[self.start:self.end+1]=-np.sin(.5*np.pi*t/t[-1])**2
            a[self.end:]=-1.
        else:raise ValueError(self.kind)
        return a*self.scale*1.e-6


def configure(i,m=Motion(),p=RAW,seed=SEED,a=MOVE,fit=EXTRA):
    t=m.tone
    rig=bench(i,t,seed=seed,adjust=a.apply(i,seed,t))
    x,w,c,z,meta=rig
    k=meta["first"]
    fit.apply(rig,t)
    p.law(t)(c,x,k,np.zeros(len(x)-k))
    idx=list(INPUT).index
    offset=m.motion(i,seed,len(x)-k)
    need(not np.any(np.diff(x[k:,idx("surface")])), "fixed support before disturbance")
    x[k:,idx("surface")]+=offset[:-1]
    x[k:,idx("surface_inc")]+=np.diff(offset)
    if m.smooth:
        need(m.kind=="bump","only the quartic sine pulse has boundary derivatives")
        j=slice(k+m.start,k+m.end)
        rate=np.pi*FS/m.length
        theta=np.linspace(0.,np.pi,m.length+1)
        b=np.sin(theta)
        amp=-m.scale*1.e-6
        vel=4.*amp*rate*b**3*np.cos(theta)
        acc=4.*amp*rate**2*(3.*b**2-4.*b**4)
        x[j,idx("smooth_wall")]=1.
        for prefix,value in (("surface_v",vel),("surface_a",acc)):
            x[j,idx(prefix+"0")]=value[:-1]
            x[j,idx(prefix+"1")]=value[1:]
    return rig


def result(i,m=Motion(),p=RAW,seed=SEED,a=MOVE,fit=EXTRA,change=None):
    rig=configure(i,m,p,seed,a,fit)
    if change:change(rig,m)
    return rig,run(*rig[:4])


def settle(e,k,stop,tol=.25):
    high=np.nonzero(abs(e[k:stop])>tol)[0]
    lag=0 if not len(high) else int(high[-1]+1)
    return None if k+lag+FS//50>stop else lag*1000./FS


def evaluate(rig,y,m,p,a):
    x,w,c,z,meta=rig
    k=meta["first"]
    s=k+m.start
    b=k+m.end
    f=(y.actual-m.load)/GF
    g=(y.corrected-m.load)/GF
    drive=x[:,list(INPUT).index("surface_inc")]
    wall=y.surface_work if m.smooth else np.cumsum(y.actual*drive)
    # No other external mechanical port is moving in this experiment.
    d=wall-y.work+y.work[k-1]
    last=b-m.tone.period if m.kind=="sine" else b
    interval=slice(last-round(FS*m.catch),last) if m.kind=="sine" else slice(s,b)
    need(interval.start>=s and b<len(y),"disturbance observation interval")
    late=f[interval]
    initial=slice(s,min(b,s+m.tone.period*2))
    shift=max(abs(f[b:b+round(.05*FS)]))
    initial_peak=max(abs(f[initial]))
    continued=settle(f,b,len(y))
    held=bool(min(y.least[k:])>0. and max(y.peak)<1.1*m.load and not max(y.digital)
                 and not max(y.over) and max(max(abs(y[h])) for h in ("x","carrier","finger"))<=.008)
    row=dict(i=meta["i"],material=meta["material"],seed=meta["seed"],kind=m.kind,
        law=p.name,hz=m.rate,error_hz=m.extra,amplitude_um=m.scale,active_ms=m.active*1000.,
        refine=a.refine,loss=a.loss,load_N=m.load,held=int(held),blocked=int(max(y.repeat_block)),
        approach_gf=max(abs(f[k:s])),during_gf=rms(f[s:b]),peak_gf=max(abs(f[s:b])),
        alarm_gf=max(abs(g[s:b])),start_gf=initial_peak,rms_gf=rms(late),peak_end_gf=max(abs(late)),
        estimated_gf=rms(g[interval]),after_gf=shift,after_rms_gf=rms(f[b:b+round(.05*FS)]),
        recover_ms=continued,settled=int(continued is not None),peak_N=max(y.peak),lowest_N=min(y.least[k:]),
        local_gf=max(abs(y.adjustment))/GF,max_A=max(y.max_amp),work_uJ=wall[-1]*1.e6,
        balance_nJ=max(abs(balance(y)))*1.e9,work_error_pJ=max(abs(d[k:]))*1.e12,
        moved_um=np.ptp(y.finger[interval])*1.e6)
    return rounded(row,8)


def one(i,m=Motion(),p=RAW,seed=SEED,a=MOVE,fit=EXTRA,change=None):
    rig,y=result(i,m,p,seed,a,fit,change)
    return evaluate(rig,y,m,p,a)


def summary(d):
    def x(key):
        return np.array([r[key] for r in d if r[key] is not None])
    def q(key,n=95):
        v=x(key)
        return np.percentile(v,n) if len(v) else None
    fixed={k:d[0][k] for k in ("seed","kind","law","hz","error_hz","amplitude_um",
                                 "active_ms","loss","refine","load_N")}
    return fixed|rounded(dict(n=len(d),held=sum(x("held")),blocked=sum(x("blocked")),
        within=sum(r["held"] and not r["blocked"] and r["rms_gf"]<=.25 for r in d),
        settled=sum(x("settled")),rms50_gf=q("rms_gf",50),rms95_gf=q("rms_gf"),
        worst_gf=q("rms_gf",100),whole95_gf=q("during_gf"),start95_gf=q("start_gf"),
        peak95_gf=q("peak_gf"),max_gf=q("peak_gf",100),read95_gf=q("estimated_gf"),
        after50_gf=q("after_gf",50),after95_gf=q("after_gf"),aftermax_gf=q("after_gf",100),
        after_rms95_gf=q("after_rms_gf"),local_gf=q("local_gf",100),
        ms50=q("recover_ms",50),ms95=q("recover_ms"),balance_nJ=q("balance_nJ",100),
        work_error_pJ=q("work_error_pJ",100),motion95_um=q("moved_um")),8)


def series(step=False):
    if step:
        for time in (.002,.010,.050):
            for kind in ("bump","rise"):
                yield Motion(kind=kind,active=time,scale=25.),RAW
    else:
        for m in (Motion(50,3.),Motion(80,3.),Motion(80,3.,extra=6.),
                  Motion(80,3.,extra=13.),Motion(50,12.)):
            for p in (RAW,LEARN):
                yield m,p


def main(record,step):
    out=[]
    data=[]
    for m,p in series(step):
        cases=[one(i,m,p) for i in range(15)]
        s=summary(cases)
        data.extend(cases)
        out.append(s)
        print(m.kind,m.active,m.rate,m.extra,m.scale,p.name,*(s[k] for k in ("held","within",
            "rms50_gf","rms95_gf","max_gf","aftermax_gf","ms95","balance_nJ")),flush=True)
    key="object_step" if step else "object_tone"
    (OUT/(key+"_all.csv")).write_text(tab(data))
    save(EVIDENCE/(key+".csv"),tab(out),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--step",action="store_true")
    args=p.parse_args()
    main(args.record,args.step)
