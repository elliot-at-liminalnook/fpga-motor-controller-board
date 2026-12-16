"""Can a short free-motion record identify the mass beyond the scale?"""
from dataclasses import dataclass,replace
import argparse
import numpy as np

from ..baseline import tab,save
from ..held import need
from . import EVIDENCE,OUT,GF
from .finger import FS,INPUT,run,balance
from .distal import ADD,G,UNSEEN,NEW,Tone,bench
from .reference import rounded,rms


@dataclass(frozen=True)
class Shake:
    label: str="clear"
    a: int=60
    b: int=110
    size: float=.044       # A per tone
    gap_mm: float=2.
    gain: float=1.
    delay_us: float=0.
    omit: bool=False
    rms_g: float=.0       # additional sinusoid in g at the second tone, rms
    extra: float=0.       # bias in mg
    ref: int=1
    repeat: int=2          # complete 100 ms blocks

    @property
    def part(self):
        return slice(round(.1*FS),round((.1+.1*self.repeat)*FS))

    def drive(self):
        need(self.a>=20 and self.b>self.a and not self.a%10 and not self.b%10 and self.repeat>0,
             "probe frequencies")
        t=(np.arange(self.part.stop+round(.08*FS))+.5)/FS
        x=np.clip(np.minimum(t-.02,.1+.1*self.repeat+.05-t)/.045,0.,1.)
        envelope=x*x*(3.-2.*x)
        return t,envelope*(np.sin(2.*np.pi*self.a*t)+np.cos(2.*np.pi*self.b*t))*self.size


def infer(s,indication,a,valid):
    # No simulator positions, velocities, actual force or actual weight.
    m=s.part
    A,B=a[m],indication[m]
    count=len(A)
    t=(np.arange(count)+.5)/FS
    def at(hz):
        p=2./count*np.exp(-2j*np.pi*hz*t)
        return p@A,p@B
    u,v=at(s.a),at(s.b)
    den=abs(u[0])**2+abs(v[0])**2
    def ratio(k): return k[1]/k[0] if abs(k[0])>1.e-8 else 0j
    w=(np.conj(u[0])*u[1]+np.conj(v[0])*v[1]).real/max(den,1.e-16)
    r,q=ratio(u),ratio(v)
    motion=min(abs(u[0]),abs(v[0]))
    angles=max(abs(np.angle(r,deg=True)),abs(np.angle(q,deg=True)))
    difference=abs(r.real-q.real)/max(abs(w),1.e-8)
    residual=B-B.mean()-w*(A-A.mean())
    accept=bool(np.all(valid[m]) and motion>=.4 and angles<5. and difference<.06
             and .003<=w<=.012 and abs(B.mean())<GF*.25 and rms(residual)<GF*.30)
    return dict(accepted=int(accept),fit_g=1000.*w,lo_g=r.real*1000.,hi_g=q.real*1000.,
        weakest_m_s2=motion,phase_deg=angles,change=difference,
        residual_gf=rms(residual)/GF,zero_gf=B.mean()/GF,missing=1.-np.mean(valid[m]))


def probe(i,s=Shake(),seed=NEW):
    t=Tone(80)
    hardware=replace(ADD,gain=s.gain,clock=s.delay_us,extra_mg=s.extra,refine=s.ref)
    x,w,c,z,meta=bench(i,t,seed,adjust=hardware.apply(i,seed,t))
    time,p=s.drive()
    x=x[:len(p)].copy()
    k=list(INPUT).index
    x[:,k("target")]=0.
    x[:,k("current")]=p
    x[:,k("surface")]=.001*s.gap_mm
    x[:,k("offset_mm")]=0.
    x[:,k("foot_extra")]=np.sqrt(2.)*s.rms_g*G*np.cos(2.*np.pi*s.b*time)
    if s.omit:
        x[len(x)//2:len(x)//2+40,k("omit")]=1.
    # Deliberately discard the initial mass estimate. A separate simulated
    # service input adds these two tones at the current reference.
    c.update(attached=0.,belief=0.)
    y=run(x,w,c,z)
    result=infer(s,y.calibrated,y.acc_foot,y.acc_ready)
    oracle=w["tip_mass"]+w["face_mass"]
    value=dict(i=i,seed=seed,case=s.label,ref=s.ref,
        size_A=s.size,load_g=1000.*oracle,
        error_pct=(result["fit_g"]/1000./oracle-1.)*100.,
        target_um=s.gap_mm*1000.,touch=int(any(y.peak>0.)),touch_peak_gf=max(y.peak)/GF,
        travel_um=max(abs(y.finger))*1.e6,peak_g=max(y.acc_peak)/G,
        peak_A=max(y.max_amp),balance_nJ=max(abs(balance(y)))*1.e9,tripped=int(any(y.digital) or any(y.over)))
    return rounded(value|result,9),y


def group(rows):
    def col(k):return np.array([r[k] for r in rows])
    def q(v,p=95):return np.percentile(v,p) if len(v) else None
    accepted=col("accepted").astype(bool)
    err=abs(col("error_pct"))
    return rounded(dict(case=rows[0]["case"],seed=rows[0]["seed"],count=len(rows),
        touched=sum(col("touch")),taken=sum(accepted),hidden=sum(accepted&col("touch").astype(bool)),
        median_pct=q(err,50),max_pct=q(err,100),accepted95_pct=q(err[accepted]),
        accepted_max_pct=q(err[accepted],100),phase95_deg=q(col("phase_deg")),worst_gf=q(col("residual_gf"),100),
        furthest_um=q(col("travel_um"),100),max_g=q(col("peak_g"),100),peak_A=q(col("peak_A"),100),
        max_gf=q(col("touch_peak_gf"),100),balance_nJ=max(col("balance_nJ")),trips=sum(col("tripped"))),8)


def cases():
    return [Shake(),Shake("small",size=.014),Shake("reverse",gain=-1.),
            Shake("late",delay_us=500.),Shake("missing",omit=True),Shake("cross",rms_g=.025),
            Shake("near",gap_mm=.02),Shake("here",gap_mm=0.),Shake("offset",extra=20.)]


VALIDATE=6941962
CHOICE=Shake("selected",50,90,.064)


def tune(record):
    design=[]
    for size in (.044,.056,.064,.08,.1):
        for a,b in ((60,110),(50,90),(70,120)):
            s=Shake("grid",a,b,size)
            r=group([probe(i,s,UNSEEN)[0] for i in range(24)])
            design.append(r|dict(low_hz=a,high_hz=b,size_A=size))
    rows=[]
    for case in cases():
        # Keep all timing, clipping and signal faults on the revised pair.
        config=replace(case,a=CHOICE.a,b=CHOICE.b,
                       size=case.size if case.label=="small" else CHOICE.size)
        trial=[probe(i,config,VALIDATE)[0] for i in range(36)]
        r=group(trial)
        print(*(r[k] for k in ("case","taken","touched","hidden","accepted_max_pct",
              "furthest_um","max_gf")),flush=True)
        rows+=trial
        design.append(r|dict(low_hz=config.a,high_hz=config.b,size_A=config.size))
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"shake_test.csv").write_text(tab(rows))
    save(EVIDENCE/"shake_test.csv",tab(design),record)


def main(record):
    rows=[]
    summary=[]
    for s in cases():
        sample=[probe(i,s,UNSEEN)[0] for i in range(24)]
        r=group(sample)
        print(*(r[k] for k in ("case","taken","touched","hidden","accepted_max_pct","phase95_deg",
              "furthest_um","max_gf")),flush=True)
        summary.append(r)
        rows+=sample
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"shake_all.csv").write_text(tab(rows))
    save(EVIDENCE/"shake.csv",tab(summary),record)
    save(EVIDENCE/"shake_cases.csv",tab([r for r in rows if r["case"]=="clear"
                    or (r["accepted"] and r["touch"])]),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--tune",action="store_true")
    a=p.parse_args()
    (tune if a.tune else main)(a.record)
