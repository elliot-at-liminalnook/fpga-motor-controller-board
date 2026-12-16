"""Which motor angle belongs with six past current readings?"""
from dataclasses import dataclass,replace
from itertools import groupby
import argparse
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,OUT
from .finger import run,schedule,balance,FS
from .reference import rounded,rms
from .spin import Fixture,score,motion,summary,entry


@dataclass(frozen=True)
class Match(Fixture):
    points:int=6
    expect:float=100. # nominal age of a new angle, us
    per:int=2
    cycles:int=3
    stride:int=1     # lead time reserved for acquisition + computation, ADC ticks
    gain_error:float=0.
    lag_error:float=0.
    phase_k:float=.032909
    ohms:float=.765
    error:float=0.
    speed_ff:float=0.
    rotate:float=0.
    pole:float=0.
    track:float=0.
    lag:int=0
    decay:float=20.
    limit:float=.12

    @property
    def window(self):
        return ((2*self.cycles+1)*.5+self.stride)*1.e6/(2*self.cycles*FS)

    def world(self,arm,i,speed,angle,detail=1):
        w=super().world(arm,i,speed,angle,detail)
        w["sample_phase"]*=self.cycles/3.
        w.update(channel_gain=self.gain_error,channel_tau=self.lag_error,
                 kt=self.phase_k,r=self.ohms,shape_deg=self.error)
        return w

    def loop(self,arm,angle):
        c=super().loop(arm,angle)
        need(arm or self.cycles==3,"RTL samples")
        if self.points:
            c.update(phase_points=self.points,phase_stride=self.per,
                     phase_us=self.expect-self.window,phase_speed=self.speed_ff,
                     phase_apply=self.rotate,phase_observer=self.pole)
        return c|dict(samples=2*self.cycles,carrier=self.cycles,advance=self.stride,
                      track_hz=self.track,track_age=self.lag,track_ms=self.decay,
                      track_bound=self.limit)


FIT=Match("line")
WIDE=replace(FIT,key="40k",cycles=2)
PLAIN=replace(FIT,key="raw",points=0)
NOM=(PLAIN,FIT,WIDE)


def phase_error(y,cfg):
    # For diagnostics only. Linear interpolation between physical endpoints.
    # y[k] is the end of the current interval. The sample bundle comes from
    # BEFORE its start. Do not add an advance for the voltage vector.
    t=np.arange(len(y))
    then=t-1.-cfg.window*1.e-6*FS
    truth=np.interp(then,t,y.theta)
    return np.rad2deg(7.*(y.used_angle-truth))


def run_one(arm,cfg,speed,q,i=0,seconds=.06,detail=1):
    y=motion(arm,cfg,speed,q,i,seconds,detail=detail)
    r=score(arm,cfg,speed,q,i,seconds,detail=detail,full=y)
    m=round(.010*FS)
    offset=phase_error(y,cfg)[m:]
    top=np.vstack([y.pu,y.pv,y.pw])[:,m:]
    return rounded(r | dict(deg_mean=np.mean(offset),deg_rms=rms(offset),
           deg_hi=max(abs(offset)),max_speed_rad_s=max(abs(y.fit_rate)),
           angle_trip=int(max(y.angle_fault)),bus_V=cfg.supply,kt=cfg.phase_k,
           resistance=cfg.ohms,
           centre_us=cfg.window,lead_us=cfg.expect-cfg.window if cfg.points else 0.,
           shortest_ns=min(np.minimum(top,1.-top).ravel())*1.e9/FS/cfg.cycles),9)


def ensemble(records):
    key=lambda x:(x["axis"],x["config"],x["speed_m_s"],x["target_A"],x["detail"])
    for k,group in groupby(records,key):
        xs=list(group)
        row,=summary(xs)
        def f(attr):return np.array([r[attr] for r in xs])
        yield rounded(row|dict(detail=k[-1],deg_rms=np.median(f("deg_rms")),
              deg_hi=max(f("deg_hi")),shortest_ns=min(f("shortest_ns")),
              max_pp_A=max(f("iq_pp_A")),worst_peak_A=max(f("peak_A")),
              mean_source_W=np.mean(f("source_W")),angle_failures=sum(f("angle_trip")!=0)),9)


def candidates(arm):
    yield PLAIN
    yield FIT
    yield replace(FIT,key="no freeze",freeze=0)
    yield replace(FIT,key="internal",freeze=2)
    yield replace(PLAIN,key="jitter",jitter=.06)
    yield replace(FIT,key="jitter line",jitter=.06)
    yield replace(FIT,key="short",points=2,jitter=.06)
    yield replace(FIT,key="long",points=14,jitter=.06)
    if arm:
        yield WIDE
        yield replace(WIDE,key="wide raw",points=0)
        yield replace(WIDE,key="wide internal",freeze=2)
        yield replace(WIDE,key="wide long",jitter=.06,points=14)


def steady(arm,devices=3):
    for cfg in candidates(arm):
        for speed in (.0,.25,.5,.75,.9,1.):
            for q in (.0013,1.4,-1.4):
                for i in range(devices):
                    yield run_one(arm,cfg,speed,q,i)


def change(arm,cfg,i=0,detail=1,forcing=0.):
    # Four signed ramps from rest on a short free arc. The actual stage is
    # free to accelerate. No kinematic information goes into the controller.
    angle=.37+i*2.126
    w=cfg.world(arm,i,0.,angle,detail)
    w.update(load_mass=.045,viscous=.5)
    c=cfg.loop(arm,angle)
    t=np.arange(int(.08*FS))/FS
    amps=1.4*np.sin(2.*np.pi*t/.040)
    # Deliberately include reversals and uncommanded external pulses.
    u=schedule(.08,current=amps,surface=1.,
               external=forcing*((t>=.018)&(t<.020)).astype(float))
    y=run(u,w,c)
    need(not np.any(y.actual),"contact in motion test")
    return y,amps


def dynamic(arm,cfg,i=0,detail=1,forcing=0.):
    y,amps=change(arm,cfg,i,detail,forcing)
    e=1.e3*(y.q-amps)
    # Track separately from unavoidable bandwidth and computational delay.
    lag=np.array([rms(e) if j==0 else rms((y.q[j:]-amps[:-j])*1000.) for j in range(21)])
    return rounded(dict(axis="C" if arm else "RTL",config=cfg.key,device=i,
           detail=detail,pulse_N=forcing,bias_mA=np.mean(e),rms_mA=rms(e),
           lag_us=int(np.argmin(lag))*1.e6/FS,after_mA=min(lag),peak_mA=max(abs(e)),
           min_m_s=min(y.v),max_m_s=max(y.v),span_mm=1000.*np.ptp(y.x),
           fault=int(max(y.current_fault)),bad_angle=int(max(y.angle_fault)),
           elec_deg=rms(phase_error(y,cfg)[4:]),edge_ns=min(y.edge_margin_ns),
           stale_pct=100.*np.mean(y.frozen_inputs)/(2*cfg.cycles*3),
           balance_uJ=max(abs(balance(y)))*1.e6),9)


def main(record):
    a=[];b=[]
    for arm in (True,False):
        with entry(arm):
            a.extend(steady(arm))
            for cfg in candidates(arm):
                for force in (0.,25.):
                    b.extend(dynamic(arm,cfg,i,1,force) for i in range(3))
                for steps in (2,4,8):
                    b.append(dynamic(arm,cfg,0,steps,25.))
                    a.append(run_one(arm,cfg,.9,1.4,0,detail=steps))
    rows=list(ensemble(a))
    OUT.mkdir(parents=True,exist_ok=True)
    save(EVIDENCE/"alignment.csv",tab(rows),record)
    save(EVIDENCE/"spin_reverse.csv",tab(b),record)
    (OUT/"alignment_cases.csv").write_text(tab(a))
    print(tab([x for x in rows if x["speed_m_s"]==.9 and x["target_A"]==1.4 and x["detail"]==1]))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
