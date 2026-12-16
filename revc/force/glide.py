"""Compare a longer acceleration ramp with the original speed and pressure monitors."""
from dataclasses import dataclass,replace
import argparse
from pathlib import Path
import numpy as np
from . import mounted_count as f,appointment as a,GF
from ..held import need,digest
from .reference import rounded

q=f.q
RAMP=1600   # 80 ms. The observer uses a separate 2 kHz schedule.
TICK=.00005


@dataclass(frozen=True)
class PathSpec(a.Two):
    edge:int=RAMP
    interval:bool=False

    def line(self):
        fields=super().line().split()
        need(self.edge in (400,RAMP) and self.cruise in (5800,7000) and
             fields[-2:]==[str(self.cruise),"400"],"ramp and monitor")
        fields[-1]=str(self.edge)
        return " ".join([*fields,str(int(self.interval))])+"\n"


def job(i,travel=290.,witness=True,wrong=False,interval=False,peer=None,short=False,**kw):
    opt=dict(begin=travel+114.,travel=travel)
    t,m,panel,kit=f.nominal(i,**(opt|kw))
    spec=PathSpec(**vars(t.spec),edge=400 if wrong or short else RAMP,interval=interval)
    other=int(interval if peer is None else peer)
    t=replace(t,spec=spec,monitor=t.monitor+" "+str(int(witness)),setup=f"{other} {int(short)} "+t.setup)
    return t,replace(m,t=replace(m.t,spec=spec)),panel,kit


def install(wd):
    f.install(wd)
    patch=q.p.arm_bench.patch
    # On a stationary hold keep the previous coordinate inside the
    # interval compatible with the new encoder count. No hidden motion
    # reaches the position control, observer or fault response.
    patch(wd,"arm_trial.cpp",("    Approach explore;","    Approach explore;unsigned bounded=0;"),
        ("        explore.configure(std::cin);","""        explore.configure(std::cin);
        require(bool(std::cin>>bounded) && bounded<=1u,"arm reader mode");"""),
        ("        auto m=estimate.mass(std::cos(b.q));","""        h.servo.hold=e.servo.hold=bounded && j>=400+explore.duration && touch.at<0;
        auto m=estimate.mass(std::cos(b.q));"""))
    patch(wd,"../plant/servo.hpp",
        ("    int64_t count=0;","    int64_t count=0;double position=0.;bool hold=false;"),
        ("        previous=sample;count+=inc;q=count*quantum;","""        previous=sample;count+=inc;
        double start=position;
        position=hold?std::clamp(start,double(count)-.5,double(count)+.5):double(count);
        q=position*quantum;"""),
        ("w+=gain*(inc*quantum/interval-w);","w+=gain*((position-start)*quantum/interval-w);"))
    patch(wd,"local.hpp",(">>p.continuation>>delivered)",">>p.continuation>>delivered>>p.bounded>>p.short_ramp)"))
    # The observer works in integer half-counts. Contact detection,
    # angle limits, latching and checks on the raw samples stay intact.
    patch(wd,"policy.c",
        ("unsigned hold,continuation;","unsigned hold,continuation,bounded,short_ramp;"),
        ("p->length>40u","p->bounded<=1u && p->short_ramp<=1u && p->length>40u"),
        ("    m->vh=(1.f-alpha)", """    int u=2*h,v2=2*e;
    if(p->bounded && a->slot>=40u+p->cruise && !m->captured) {
        u=m->h<u ? u-1 : (m->h>u ? u+1 : u);
        v2=m->e<v2 ? v2-1 : (m->e>v2 ? v2+1 : v2);
    }
    m->vh=(1.f-alpha)"""),
        ("(2000.f*alpha*RAD_PER_COUNT)*(float)(h-m->h)","(1000.f*alpha*RAD_PER_COUNT)*(float)(u-m->h)"),
        ("(2000.f*alpha*RAD_PER_COUNT)*(float)(e-m->e)","(1000.f*alpha*RAD_PER_COUNT)*(float)(v2-m->e)"),
        ("    m->h=h;m->e=e;", "    m->h=u;m->e=v2;"),
        ("float a1=q-(float)h*RAD_PER_COUNT,a2=r-(float)e*RAD_PER_COUNT;",
         "float a1=q-(float)u*(.5f*RAD_PER_COUNT),a2=r-(float)v2*(.5f*RAD_PER_COUNT);"))
    # Limit the observer to these two segment lengths. Integrate
    # cubic velocity over the first and last 160 slots, or the original 40.
    patch(wd,"policy.c",
        ("(!p->cruise || (p->cruise>=80u && p->cruise<=700u))",
         "(p->cruise==580u || p->cruise==700u)"),
        ("(float)(d-40)","(float)(d-160)"),("if(n>=40)","if(n>=160)"),
        ("(float)(n-20)","(float)(n-80)"),
        ("float s=(float)n*.025f;","float s=(float)n/160.f;"),
        ("y.q=v*.01f","y.q=v*.04f"),("y.a=v*300.f","y.a=v*75.f"))
    old=(q.p.WATCH/"policy.c").read_text().split("    if(p->cruise) {",1)[1].split("\n    } else {\n        float t=",1)[0]
    patch(wd,"policy.c",("    if(p->cruise) {","    if(p->short_ramp) {"+old+"\n    } else if(p->cruise) {"))
    (wd/"force/wrist/witness.hpp").write_bytes((q.a.s.HD/"witness.hpp").read_bytes())
    patch(wd,"../plant/cushion.hpp",("c.fault<=8","c.fault<=12"))
    patch(wd,"../force/wrist/stylus.hpp",
        ("struct Tool {",'#include "witness.hpp"\nstruct Tool {\n    Witness witness{};'),
        ("search.load(in);","search.load(in);witness.read(in);"),
        ("        buffer[cursor]={sensed,i,pressure.output,pressure.serial};",
         """        // Defects upstream of both observations keep publishing
        // sequential words. The two physical edge traces are still
        // recorded in finish() before the delivered words are changed.
        if(action.fault>=9 && action.fault<=12) {
            double factor=action.fault==10?.5:(action.fault==11?-1.:0.);
            pressure.near.output*=factor;
            if(action.fault!=12)pressure.far.output*=factor;
            pressure.output=.5*(pressure.near.output+pressure.far.output);
        }
        buffer[cursor]={sensed,i,pressure.output,pressure.serial};"""),
        ("        if(reason && guard.denied<0) {",
         """        reason|=witness.inspect(reading,pressure,command.target);
        if(reason && guard.denied<0) {"""))


def cases():
    # Test the half-count projection on the exact old trajectory too.
    for i in (9,4,5,6,7):
        yield "original",i,job(i,witness=False,short=True)
        yield "original_interval",i,job(i,witness=False,short=True,interval=True)
    for i in range(16):
        for label,params in (("same_time",{}),("double_load",dict(goal=.05)),
                             ("same_speed",dict(travel=350.)),("interval",dict(interval=True))):
            yield label,i,job(i,**params)
    for i in (0,1):
        for name,props in (("zero",dict(fault=2)),("reverse",dict(fault=3)),
                  ("both",dict(fault=9)),("scale",dict(fault=10)),("sign",dict(fault=11)),
                  ("one",dict(fault=12)),("both_unchecked",dict(fault=9,witness=False)),
                  ("early",dict(fault=9,at=8200)),("direction",dict(fault=4)),
                  ("profile",dict(wrong=True)),("renewal",dict(expired=True))):
            yield name,i,job(i,**props)
    yield "wrong_interval",9,job(9,interval=True,peer=False)
    for i in range(16,24):
        yield "fresh",i,job(i)
        yield "fresh_interval",i,job(i,interval=True)
    for i in (0,1,9):
        yield "finer",i,job(i,steps=2)
        yield "interval_finer",i,job(i,interval=True,steps=2)


def path(duration,ramp=RAMP):
    # Simpson integration is exact for each cubic velocity interval.
    def velocity(t):
        x=np.clip(np.minimum(t,duration-t)/ramp,0.,1.)
        return .08*x*x*(3.-2.*x)/((duration-ramp)*TICK)
    t=np.arange(duration)
    step=TICK/6.*(velocity(t)+4.*velocity(t+.5)+velocity(t+1.))
    return np.r_[0.,np.cumsum(step)]


def compare(t,data,z,row):
    watch=data[-1]
    n=t.spec.cruise
    trajectory=path(n,400 if int(t.setup.split()[1]) else RAMP)
    indices=np.arange(t.frames)//10*10
    goal=trajectory[np.clip(indices-400,0,n)]
    active=(watch["trip"]<0)&(watch["retreat"]==0)
    error=max(np.max(abs(watch["target_h"][active]-goal[active]),initial=0.),
              np.max(abs(2.*watch["target_e"][active]-goal[active]),initial=0.))
    need(error<6.e-8,"observer path versus quadrature")
    codes=[np.max(abs(watch["actual_"+k][active]-watch["code_"+k][active]),initial=0.)
             for k in ("h","e")]
    need(max(codes)<=1,"undetected monitor mismatch")
    begin=t.segments[0][0]
    v=z["base_w"][:begin]
    d=(z["head"]-z["face"])[:begin]
    at=t.first_fault
    end=row["trip"]
    hold=slice(t.frames-3200,t.frames-1600)
    return rounded(dict(ramp_ms=.05*t.spec.edge,interval=int(t.spec.interval),
          interpreted=int(t.setup.split()[0]),codes_h=len(np.unique(watch["h"][hold])),
          codes_e=len(np.unique(watch["e"][hold])),
          demand_range_A=np.ptp(data[0]["H_request_uA"][hold])*.000001,
          frames_free=int(np.sum(z["light"][hold]<=0.)),coarse_check=int(t.monitor.split()[-1]),
          command_nrad=error*1.e9,command_codes=int(max(codes)),
          reach_mm_s=1000.*max(abs(v)),reach_accel=max(abs(np.diff(v)))/TICK,
          first_mm_s=1000.*max(abs(v[:1000])),first_um=1.e6*max(d[:1000]),
          reach_um=1.e6*max(d),probe_mN=1000.*max(z["peak"][begin:]),
          pressure_after_gf=max(z["peak"][at:])/GF if at>=0 else None,
          delay_ms=.05*(end-at) if end>=at>=0 else None))


def extra(wd):
    return dict(glide=digest(Path(__file__)),policy=digest(wd/"m4/policy.c"))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    cli.add_argument("--resume",action="store_true",help="reuse matching scratch visits")
    args=cli.parse_args()
    f.run("glide",cases,install,args.record,extra,compare,args.resume)
