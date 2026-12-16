"""Can a known weight under periodic motion improve force calibration?"""
import argparse
from dataclasses import dataclass,replace
from functools import lru_cache
import numpy as np

from ..held import need
from ..baseline import tab,save
from . import GF,EVIDENCE,OUT
from .weights import TEMPS,station,reference,probe,anchor,regression,fits,tare
from .stand import Spec,features,measure,check_range
from .finger import FS,INPUT
from .alternates import DIRECT
from .harmony import one,summary,LEARN,LIGHT,Tone,NEW
from .reference import rounded


# Nominal weight fraction, frame count per cycle, estimated peak excitation
# and total time including application, in periods. Deliberately withhold
# 4 N, 0.02 N, 50 Hz and 80 Hz from these extra trials.
LEVELS=((.0,500,.0,16),(.081,500,.010,32),(.23,320,.036,60),
        (.61,160,.014,110),(.57,500,.04,32),(.19,320,.019,60),
        (.027,160,.011,110),(.0,500,.0,20))


def excitation(spec,seed,session=30):
    """Set the mean by weight during a whole number of periodic excursions.

    No observed phase or amplitude enters the regression. Include unknown
    common scale and individual weight error, and a second harmonic. The
    simulated force reference is independent of the imprecise readout.
    """
    sequence=[(level*spec.span,P*cycles/FS) for level,P,amp,cycles in LEVELS]
    f,stable=reference(spec,seed,sequence,session)
    r=np.random.default_rng([3834,seed,session])
    cells=[]
    for (v,P,amp,_),j in zip(LEVELS,stable,strict=True):
        before=f[j.start:j.stop].copy()
        x=np.arange(len(before))
        phase=(x+.5)*2.*np.pi/P+r.uniform(-np.pi,np.pi)
        shape=np.sin(phase)+.22*np.sin(2.*phase+r.uniform(-np.pi,np.pi))
        delta=r.uniform(.78,1.22)*amp*shape
        f[j]+=delta
        # Reserve complete, disjoint blocks of at least 70 ms.
        length=P*int(np.ceil(.07*FS/P))
        k=j.stop
        while k-length>=j.start+2*P:
            part=slice(k-length,k)
            need(abs(np.mean(f[part])-before[0])<1.e-12,"net momentum on reference")
            cells.append((part,v*spec.span))
            k-=length
    check_range(spec,f)
    need(np.min(f)>=0.,"calibration weight reversed")
    return f,cells


def dynamic(spec,seed,point,session=30,tilt=0.):
    f,blocks=excitation(spec,seed,session)
    # Unknown constant fixture tilt. This tests the normal projection
    # alone. Lateral cross sensitivity could increase the error further.
    f*=np.cos(np.deg2rad(tilt))
    w=spec.device(seed)
    w["seed"]+=session+5354
    # Leave the existing bridge attached. The body and mount experience
    # no imposed thermal gradient during this calibration run.
    t=np.zeros(len(f))
    y=measure(w,point,f,t,thermometer=probe(t,seed,session))
    need(not y.overload[-1],"moving deadweight overload")
    X=features(y)
    for j,label in blocks:
        yield X[j].mean(axis=0),label-np.mean(y.calibrated[j])


@dataclass(frozen=True)
class Shape(Spec):
    mode:int=0
    def device(self,seed):
        return super().device(seed)|dict(gauge_path=self.mode)


@dataclass(frozen=True)
class Training:
    name: str="weighted"
    path: float=450.
    motion: bool=True
    model: int=0
    tilt: float=0.

    def apply(self,rig,t):
        x,w,c,z,meta=rig
        k=list(INPUT).index
        w["gauge_path"]=self.model
        point=learn(Shape(**DIRECT.__dict__,mode=self.model),meta["device"],self)
        c.update(tare(w,point,x[0,k("temperature")],x[0,k("thermometer")]))


PREVIOUS=Training("stops",0.,False)
MOVE=Training("motion",0.,True)
SMOOTH=Training("path",450.,False)
EXTRA=Training()


@lru_cache(maxsize=256)
def learn(spec,seed,trial=EXTRA):
    if not trial.path and not trial.motion:return fits(spec,seed)["history"]
    affine=anchor(spec,seed)|dict(cal_path=trial.path)
    rows=[row for i,temp in enumerate(TEMPS) for row in station(spec,seed,temp,affine,10+i)]
    if trial.motion: rows.extend(dynamic(spec,seed,affine,tilt=trial.tilt))
    x,b=map(np.array,zip(*rows,strict=True))
    return affine|regression(spec,x,b,list(range(15)))


def sample(i,t=Tone(),a=LIGHT,p=LEARN,seed=NEW,trial=EXTRA):
    return one(i,t,a,p,seed,trial.apply)|dict(training=trial.name,filter_Hz=trial.path)


def family():
    for fit in (PREVIOUS,MOVE,SMOOTH,EXTRA,Training("slow",160.),Training("fast",1600.)):
        for hz in (50,80):
            yield fit,Tone(hz)


def contrasts():
    for mode in (1,2):
        for t in (PREVIOUS,EXTRA):
            yield replace(t,model=mode),Tone(80)
    for angle in (.5,2.):
        yield replace(EXTRA,tilt=angle),Tone(80)


def main(record,test=False):
    out=[]
    data=[]
    seed=3514814 if test else NEW
    for trial,t in (contrasts() if test else family()):
        rows=[sample(i,t,seed=seed,trial=trial) for i in range(15)]
        s=summary(rows)
        q=np.percentile([abs(x["read_bias_gf"]) for x in rows],95)
        s=s|rounded(dict(training=trial.name,filter_Hz=trial.path,model=trial.model,
                         error_deg=trial.tilt,read_bias95_gf=q),8)
        out.append(s)
        print(trial.name,t.Hz,trial.model,trial.tilt,*(s[k] for k in ("both","rms50_gf",
                      "rms95_gf","worst_gf","read_bias95_gf","peak_all_gf")),flush=True)
        data.extend([x|dict(model=trial.model,error_deg=trial.tilt) for x in rows])
    key="agitation_challenge" if test else "agitation"
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/(key+"_all.csv")).write_text(tab(data))
    save(EVIDENCE/(key+".csv"),tab(out),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--challenge",action="store_true")
    args=p.parse_args()
    main(args.record,args.challenge)
