"""A common loaded-force waveform for the old clamp and new contact models."""
from dataclasses import dataclass
import argparse
import numpy as np

from ..held import need
from ..baseline import save,tab
from . import EVIDENCE,OUT,GF
from .alternates import DIRECT
from .calibrated import configure,Readout
from .finger import FS,INPUT,run,balance
from .reference import rounded,rms,score as audit,START
from .traverse import article
from .weights import exposure


NEW=6040922


@dataclass(frozen=True)
class Tone:
    Hz: int=50
    size: float=.02
    load: float=4.
    settle: float=.66
    score: float=.08
    cycles: int=4

    @property
    def period(self):
        need(self.Hz>0 and not FS%self.Hz and self.size>0. and self.load>self.size,
              "whole samples per cycle and sustained preload")
        return int(FS//self.Hz)

    @property
    def window(self):
        frames=self.period
        n=frames*max(self.cycles,int(np.ceil(self.score*FS/frames-1.e-12)))
        k=round(self.settle*FS)
        need(n>=frames and k>=0,"tone sample window")
        return slice(k,k+n)

    def phase(self,k):
        return (np.asarray(k)+.5)*(2.*np.pi/self.period)

    def draw(self,n):
        return self.size*np.sin(self.phase(np.arange(n)))


def bench(i,t=Tone(),seed=NEW,group="fixtures",adjust=None):
    if group=="fixtures":
        meta,(moves,plan),model=article(i,t.load,seed=seed)
    else:
        meta,(moves,plan),model=configure(i,t.load,Readout(DIRECT),seed=seed,group=group)
    u,w,c,z=model
    # Keep the original light-touch history and smooth ramp. Allow the
    # normal strong dwell before this test replaces the loaded step.
    first=moves[1]["at"]
    n=t.window.stop
    x=np.vstack((u[:first],np.repeat(u[first-1:first],n,axis=0)))
    k=list(INPUT).index
    x[:,k("temperature")],x[:,k("thermometer")]=exposure(len(x),meta["device"])
    if group=="fixtures":
        x[:,k("tangent")]=x[:,k("side_read")]=0.
    need(x[first-1,0]==t.load and plan.high==t.load,"settled preload")
    if adjust: adjust(x,w,c,z,first)
    meta.update(first=first,seed=seed,group=group)
    return x,w,c,z,meta


def direct(v,t):
    # A complex coefficient relative to the requested sine at frame
    # midpoints. Real part in phase, imaginary part leads by 90 degrees.
    s=t.window
    need(len(v)==s.stop-s.start and len(v)%t.period==0,"complete late window")
    phase=t.phase(np.arange(s.start,s.stop))
    return 2.*np.mean((v-np.mean(v))*(np.sin(phase)+1j*np.cos(phase)))


def errors(signal,t):
    h=direct(signal,t)/t.size
    request=t.draw(t.window.stop)[t.window]
    gap=signal-t.load-request
    dc=np.mean(gap)
    theta=t.phase(np.arange(t.window.start,t.window.stop))
    ac=gap-dc-t.size*((h.real-1.)*np.sin(theta)+h.imag*np.cos(theta))
    size=t.size/GF
    sq=rms(gap/GF)**2
    need(abs(sq-(dc/GF)**2-.5*size**2*abs(h-1.)**2-rms(ac/GF)**2)<1.e-9*(1.+sq),
         "force components")
    if t.Hz==50:
        r=audit(signal,START+t.window.start,t.load,t.size)
        need(abs(r["gain"]-abs(h))<1.e-10 and abs(r["rms"]-rms(gap))<1.e-10,
             "original clamp scorer and moving contact disagree")
    return dict(in_phase=h.real,in_quadrature=h.imag,gain=abs(h),phase_deg=np.angle(h,deg=True),
           bias_gf=dc/GF,rms_gf=rms(gap)/GF,other_gf=rms(ac)/GF,
           peak_gf=max(abs(gap))/GF,relative=abs(h-1.))


def traces(rig,t=Tone(),law=None,which=(1,-1,0)):
    u,w,c,z,meta=rig
    m=meta["first"]
    need(len(u)==m+t.window.stop,"tone clock")
    x=t.draw(t.window.stop)
    previous=None
    for sign in which:
        v=u.copy()
        v[m:,0]+=sign*x
        policy=c.copy()
        if law: law(policy,v,m,sign*x)
        y=run(v,w,policy,z)
        if previous is not None:
            need(np.array_equal(previous,y.actual[:m]),"unmatched force before tone")
        previous=y.actual[:m].copy()
        yield sign,y


def signals(rig,t,ys):
    active,quiet=ys[1],ys[-1]
    meta=rig[-1]
    k=meta["first"]
    j=k+t.window.start
    w=rig[1]
    m=meta["material"]
    point=active.actual[j:]
    q=quiet.actual[j:]
    value=errors(point,t)
    need(np.array_equal(active.actual[:k],quiet.actual[:k]),"paired runs")
    causal=direct(.5*(point-q),t)/t.size
    sensor=direct(.5*(active.estimated[j:]-quiet.estimated[j:]),t)/t.size
    signed=direct(.5*(active.corrected[j:]-quiet.corrected[j:]),t)/t.size
    beam=direct(.5*(active.beam_force[j:]-quiet.beam_force[j:]),t)/t.size
    def peak(key): return max(np.max(abs(v[key])) for v in ys.values())
    def diff(key): return np.diff(active[key][j-1:])*FS
    a=w["tip_mass"]*diff("foot_speed")+w["face_mass"]*diff("speed")
    if w.get("under_mass"):
        a+=w["under_mass"]*diff("under_speed")
    if w.get("common_mass"):
        a+=w["common_mass"]*(diff("foot_speed")+diff("under_speed" if w.get("under_mass") else "speed"))
    residual=max(abs(point+a+active.dead_load[j:]-active.beam_force[j:]))
    if not np.any(active.dead_load[j:]):
        need(residual<1.e-7,"force, inertia and beam disagree")
    sign_ok=not (peak("over") or peak("digital"))
    motion=max(peak("x"),peak("carrier"),peak("finger"))
    first=max(np.max(y.peak[:k]) for y in ys.values())
    valid=bool(sign_ok and min(min(y.least[k:]) for y in ys.values())>0.
               and first<t.load*1.10 and peak("peak")<t.load*1.10 and motion<=.008)
    d=dict(i=meta["i"],seed=meta["seed"],group=meta["group"],material=m,
        force_N=t.load,Hz=t.Hz,size_gf=t.size/GF,n=t.window.stop-t.window.start,
        settle_s=t.window.start/FS,zero_gain=(abs(direct(ys[0].actual[j:],t)/t.size) if 0 in ys else None),
        contact=int(valid),digital=int(bool(peak("digital"))),adc=int(bool(peak("over"))),
        pair_gain=abs(causal),pair_phase_deg=np.angle(causal,deg=True),
        causal_error_gf=abs(causal-1.)*t.size/(GF*np.sqrt(2.)),
        real=causal.real,imag=causal.imag,
        measured_gain=abs(sensor),measured_deg=np.angle(sensor,deg=True),
        raw_gain=abs(signed),raw_deg=np.angle(signed,deg=True),
        section_gain=abs(beam),section_deg=np.angle(beam,deg=True),
        sensor_real=signed.real,sensor_imag=signed.imag,
        worst_difference_gf=max(abs(point-q-2.*t.draw(t.window.stop)[t.window]))/(2.*GF),
        force_to_read=(abs(beam/causal) if abs(causal)>1.e-9 else None),
        foot_g=w["tip_mass"]*1.e3,face_mg=w["face_mass"]*1.e6,
        apparent_gf=rms((active.estimated[j:]-active.request[j:])/GF),
        beam_gf=rms((active.beam_force[j:]-point)/GF),closure_mm=motion*1.e3,
        balance_nJ=np.max(abs(balance(active)))*1.e9,momentum_nN=residual*1.e9,
        electrical_W=(active.source[-1]-active.source[j-1])*FS/len(point),
        copper_W=(active.heat[-1]-active.heat[j-1])*FS/len(point),
        peak_A=peak("max_amp"),peak_N=peak("peak"),rotor_still=np.mean(active.stuck[j:]),
        heating_J=active.heat[-1],peak_motion_um=np.ptp(active.x[j:])*1.e6)
    return rounded(d|value,9)


def sample(i,t=Tone(),seed=NEW,group="fixtures",adjust=None,law=None,zero=True):
    rig=bench(i,t,seed,group,adjust)
    ys=dict(traces(rig,t,law,(1,-1,0) if zero else (1,-1)))
    return signals(rig,t,ys)


def summary(rows):
    def col(name): return np.array([x[name] for x in rows if x[name] is not None])
    def q(name,k=50):
        x=col(name)
        return np.percentile(x,k) if len(x) else None
    t=rows[0]
    return rounded(dict(group=t["group"],seed=t["seed"],n=len(rows),load_N=t["force_N"],
             Hz=t["Hz"],size_gf=t["size_gf"],task=sum(col("contact")),
             quiet=sum(x["contact"] and x["rms_gf"]<=.25 for x in rows),
             peak=sum(x["contact"] and x["peak_gf"]<=.25 for x in rows),
             rms_gf=q("rms_gf"),rms95_gf=q("rms_gf",95),worst_gf=q("peak_gf",100),
             bias95_gf=np.percentile(abs(col("bias_gf")),95),
             residual95_gf=q("other_gf",95),cause_gf=q("causal_error_gf"),
             gain05=q("pair_gain",5),gain=q("pair_gain"),gain95=q("pair_gain",95),
             phase_deg=np.angle(np.mean(col("real")+1j*col("imag")),deg=True),false95=q("zero_gain",95),section=q("section_gain"),
             low_ratio=q("force_to_read",0),high_ratio=q("force_to_read",100),
             missing95_gf=q("beam_gf",95),trips=sum(col("digital")),overloads=sum(col("adc")),
             copper95_W=q("copper_W",95),balance_nJ=q("balance_nJ",100),
             momentum_nN=q("momentum_nN",100)),8)


def main(record):
    data=[]
    out=[]
    for load,size,freq,n in ((4.,.02,(5,10,25,50,80,100,125,200),15),
                             (4.,GF,(50,),15),(10.5,GF,(10,50,100),12)):
        for hz in freq:
            rows=[sample(i,Tone(hz,size,load)) for i in range(n)]
            y=summary(rows)
            print(load,hz,*(y[k] for k in ("task","quiet","gain","phase_deg","rms_gf",
                  "rms95_gf","low_ratio","high_ratio")),flush=True)
            out.append(y)
            data+=rows
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"oscillate_all.csv").write_text(tab(data))
    save(EVIDENCE/"oscillate.csv",tab(out),record)
    sample_rows=[r for r in data if r["i"]<3 and r["size_gf"]>2.]
    save(EVIDENCE/"oscillate_examples.csv",tab(sample_rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
