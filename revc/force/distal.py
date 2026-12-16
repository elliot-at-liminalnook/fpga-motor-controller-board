"""Move mass behind the scale, or observe acceleration on its far side."""
from dataclasses import dataclass,replace
import argparse
import numpy as np

from ..held import need
from ..baseline import save,tab
from . import EVIDENCE,OUT,GF
from .oscillate import Tone,bench,traces,signals,direct,NEW
from .anti_resonance import section
from .reference import rounded,rms
from .finger import FS,INPUT

G=9.80665
UNSEEN=6162840


@dataclass(frozen=True)
class Instrument:
    name: str="observe"
    rate: float=8000.
    mass_g: float=0.         # fixed distal target, zero uses original beam
    add_g: float=0.          # added moving sensor, wiring and fixture
    redistribute: bool=True
    feedback: float=0.
    limit: float=0.
    trim: float=0.
    clock: float=0.          # extra transport time, microseconds
    weight: float=.02        # weighing error
    gain: float=1.
    extra_mg: float=0.       # residual offset or cross coupling
    rho: float=.2
    cutoff: bool=False       # all accelerometer packets missing after tone starts
    refine: int=1
    loss: float=0.           # object loss factor at 80 Hz
    disturbance: float=0.    # peak hidden extra acceleration in g, same sine

    def apply(self,i,seed,t):
        need(self.rate in (0.,4000.,8000.),"motion bandwidth")
        r=np.random.default_rng([7811,i,seed])
        scale,bias,weigh,shift,link=r.uniform(-1.,1.,size=5)
        def install(x,w,c,z,m):
            if self.mass_g:
                old=w["tip_mass"]
                w["tip_mass"]=.001*self.mass_g
                if not self.redistribute:
                    w["load_mass"]+=w["tip_mass"]-old
            if self.loss:
                w.update(dissipation=self.loss/(t.load*w["pad"]*2.*np.pi*80.))
            w["refine"]=self.refine
            if self.rate:
                w["load_mass"]+=.001*self.add_g
                w["tip_mass"]+=.001*self.add_g
                fast=self.rate==8000.
                bw,noise,delay=(2096.3,2204.6,200.) if fast else (1048.1,1102.2,400.)
                lag=delay-1.e6/(2.*np.pi*bw)+25.+10.*link+self.clock
                w.update(foot_rate=self.rate,foot_phase=(shift+1.)/2.,foot_bw=bw,foot_us=lag,
                     foot_gain=(1.+.005*scale)*self.gain,foot_bias=(2.*bias+self.extra_mg)*.001*G,
                     foot_noise=65.e-6*G*np.sqrt(noise),foot_rho=self.rho)
                estimate=(w["tip_mass"]+w["face_mass"])*(1.+self.weight*weigh)
                c.update(attached=estimate,belief=self.feedback,bounds=self.limit,trim_hz_foot=self.trim)
                if self.cutoff:
                    x[m:,list(INPUT).index("omit")]=1.
                if self.disturbance:
                    x[m:,list(INPUT).index("foot_extra")]=G*self.disturbance*t.draw(len(x)-m)/t.size
        return install


BEAM=Instrument("beam",0.)
SCOPE=Instrument()
ADD=Instrument("mounted",add_g=.35)
USE=replace(ADD,name="feedback",feedback=1.)
LIGHT=Instrument("relocate",0.,.25)
SHORT=Instrument("compact",0.,1.)
REDUCED=replace(SHORT,name="remove",redistribute=False)


def take(i,t=Tone(80),a=SCOPE,seed=NEW):
    rig=bench(i,t,seed,adjust=a.apply(i,seed,t))
    return rig,dict(traces(rig,t,which=(1,-1)))


def measure(t,a,rig,ys):
    x,w,c,z,meta=rig
    j=meta["first"]+t.window.start
    y=ys[1]
    fields=signals(rig,t,ys)
    b=section(w,t.load)
    def h(key):
        return direct(.5*(ys[1][key][j:]-ys[-1][key][j:]),t)/GF
    def err(key,delay=False):
        truth=(.5*(y.actual[j-7:-7]+y.actual[j-6:-6]) if delay else y.actual[j:])
        if delay: need(FS==20000,"reference alignment")
        d=(y[key][j:]-truth)/GF
        return rms(d)
    raw,aim,actual=h("calibrated"),h("recovered"),h("actual")
    delay=np.exp(-2j*np.pi*t.Hz*.000325)
    k=meta["first"]
    q=dict(style=a.name,i=meta["i"],seed=meta["seed"],Hz=t.Hz,size_gf=t.size/GF,load_N=t.load,
      foot_g=w["tip_mass"]*1000.,face_mg=w["face_mass"]*1.e6,total_g=1000.*w["load_mass"],
      factor=a.loss,refine=a.refine,scale=w.get("foot_gain",0.),bias_mg=1000.*w.get("foot_bias",0.)/G,
      estimate_g=1000.*c.get("attached",0.),weight_error=(c["attached"]/(b.moving+b.face)-1. if a.rate else None),
      min_hz=b.weakest()[0],contact=fields["contact"],actual_gf=abs(actual),phase_deg=fields["pair_phase_deg"],
      measured_gf=abs(raw),recovered_gf=abs(aim),phase_error_deg=np.angle(aim/actual,deg=True),
      measured_error_gf=abs(raw-actual*delay),recovered_error_gf=abs(aim-actual*delay),
      delay_rms_gf=err("recovered",True),now_rms_gf=err("recovered"),bare_rms_gf=err("calibrated",True),
      real_rms_gf=fields["rms_gf"],peak_error_gf=fields["peak_gf"],feedback_gf=fields["apparent_gf"],
      closure_mm=fields["closure_mm"],max_N=fields["peak_N"],peak_g=max(y.acc_peak)/G,
      late_g=max(y.acc_peak[j:])/G,delivered=int(y.acc_number[-1]),
      missing=np.mean(y.acc_ready[j:]==0.) if a.rate else None,rail=np.max(y.acc_rail) if a.rate else None,
      max_trim_gf=max(abs(y.compensate))/GF,peak_A=fields["peak_A"],late_A=max(abs(y.amps[k:]-t.load/c["factor"])),
      momentum_nN=fields["momentum_nN"],balance_nJ=fields["balance_nJ"])
    return rounded(q,9)


def test(i,t=Tone(80),a=SCOPE,seed=NEW):
    return measure(t,a,*take(i,t,a,seed))


def stats(rows):
    def qt(key,q=50):
        return np.percentile([r[key] for r in rows],q)
    s=rows[0]
    return rounded(dict(style=s["style"],seed=s["seed"],Hz=s["Hz"],n=len(rows),force_N=s["load_N"],
        size_gf=s["size_gf"],valid=sum(r["contact"] for r in rows),weakest_Hz=qt("min_hz",0),
        peak_g=qt("peak_g",100),amp_gf=qt("actual_gf"),max_gf=qt("actual_gf",100),
        raw95_gf=qt("bare_rms_gf",95),delay95_gf=qt("delay_rms_gf",95),now95_gf=qt("now_rms_gf",95),
        raw95_peak_gf=qt("measured_error_gf",95),diff95_peak_gf=qt("recovered_error_gf",95),
        tracking_gf=qt("real_rms_gf"),tracking95_gf=qt("real_rms_gf",95),worst_gf=qt("peak_error_gf",100),
        correction_gf=qt("max_trim_gf",100),balance_nJ=qt("balance_nJ",100)),8)


def sweep(record):
    rows=[]
    summary=[]
    for a in (BEAM,SCOPE,ADD,USE,SHORT,LIGHT,REDUCED):
        for hz in (50,80,100,200):
            group=[test(i,Tone(hz),a) for i in range(15)]
            out=stats(group)
            print(a.name,hz,out["valid"],*(round(out[k],4) for k in ("weakest_Hz","delay95_gf",
                  "max_gf","tracking_gf","tracking95_gf")),flush=True)
            rows+=group
            summary.append(out)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"distal_all.csv").write_text(tab(rows))
    save(EVIDENCE/"distal.csv",tab(summary),record)
    save(EVIDENCE/"distal_examples.csv",tab([r for r in rows if r["i"]==6]),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    sweep(p.parse_args().record)
