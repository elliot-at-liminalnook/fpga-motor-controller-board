"""Compare rotor and current corrections on rest, reversal and disturbance."""
import argparse
from dataclasses import replace
from itertools import groupby

import numpy as np
from ..baseline import save,tab
from ..held import need,canonical
from . import EVIDENCE,OUT
from . import thumb,thumb_grip
from .finger import FS,run,schedule,balance
from .reference import rounded,rms
from .receiver import entry
from .spin_control import PLAIN,FIT,WIDE,change,phase_error
from .track_math import Point,response

TRIM=replace(FIT,key="trim",track=420.,lag=1)
MILD=replace(TRIM,key="mild",track=100.,lag=0)
SMALL=replace(TRIM,key="small",limit=.02)
MED=replace(TRIM,key="middle",track=240.,limit=.065)
SPEED=replace(FIT,key="speed",speed_ff=1.)
OBS=replace(SPEED,key="observer",pole=160.,points=2)
SLOW=replace(WIDE,key="wide",track=420.,lag=1)
SEED=56822


def cases(arm):
    return (PLAIN,FIT,MILD,SMALL,MED,TRIM)+((SPEED,OBS,SLOW) if arm else ())


def conditions(i):
    rng=np.random.default_rng(SEED+i)
    # Correlations within one unit. Gains, offsets and timing are held fixed
    # while the controller changes. These intervals are challenges, not priors.
    p=dict(read_us=rng.uniform(68.,130.),angle_bias=rng.uniform(-.3,.3),
         shape_deg=rng.uniform(0.,.32),sigma_deg=rng.uniform(.015,.08),
         channel_gain=.001,channel_tau=.2,
         bus=rng.uniform(11.4,12.),r=rng.uniform(.71,.98),l=rng.uniform(.00014,.00019),
         prop_ns=rng.uniform(8.,28.),dead=rng.uniform(48.e-9,64.e-9),
         skew_ns=rng.uniform(-4.,4.),pole_nf=rng.uniform(.4,1.6),
         kt=.032909*rng.uniform(.9,1.1),load_mass=rng.uniform(.025,.100),
         viscous=rng.uniform(.5,6.),dry=rng.uniform(0.,.25),
         inertia=2.42e-6*rng.uniform(.9,1.1),magnet=rng.uniform(.6,1.3),
         theta=rng.uniform(-np.pi,np.pi))
    return p


def manoeuvre(arm,cfg,mode,i=0,detail=1):
    # Input and state begin at rest. Evaluate both clean and noisy sinusoidal
    # current plus fresh device variations and a separate force pulse.
    if mode in ("clean","plain","hit"):
        return change(arm,replace(cfg,jitter=0. if mode=="clean" else .06),
                      i,detail,25. if mode=="hit" else 0.)
    angle=.37+i*2.126
    w=cfg.world(arm,i,0.,angle,detail)
    w.update(load_mass=.045,viscous=.5,sigma_deg=.06)
    c=cfg.loop(arm,angle)
    seconds=.080
    t=np.arange(round(seconds*FS))/FS
    f=0.
    if mode=="fixed":
        w["dry"]=100.
        q=np.zeros_like(t)
        q[(t>=.005)&(t<.025)]=1.4
        q[(t>=.025)&(t<.045)]=-1.4
        q[(t>=.045)&(t<.065)]=.0013
    elif mode=="mixed":
        w.update(conditions(i))
        q=1.05*np.sin(2.*np.pi*25*t)+.2*np.sin(2.*np.pi*125*t)
        f=15.*(((t>=.018)&(t<.020)).astype(float)-((t>=.055)&(t<.057)).astype(float))
    elif mode=="tone":
        f0=(25.,50.,100.,200.,450.)[i]
        q=1.4*np.sin(2.*np.pi*f0*t)
        w["sigma_deg"]=0.
    else:
        raise ValueError(mode)
    y=run(schedule(seconds,current=q,surface=1.,external=f),w,c)
    need(not np.any(y.actual),"unexpected contact")
    return y,q


def assess(arm,cfg,mode,i=0,detail=1):
    y,amps=manoeuvre(arm,cfg,mode,i,detail)
    error=y.q-amps
    need(max(abs(y.extra_A))<=cfg.limit+1.e-10 and
         max(abs(y.sent_A))<6.,"motion trim limit")
    offset=rms(phase_error(y,cfg)[4:])
    a=round(.010*FS)
    last=slice(len(y)//2,None)
    result=dict(axis="C" if arm else "RTL",mode=mode,config=cfg.key,i=i,detail=detail,
        rms_mA=rms(error)*1000.,peak_mA=max(abs(error))*1000.,mean_mA=np.mean(error)*1000.,
        read_mA=rms(y.q_adc-amps)*1000.,tail_mA=rms(error[a:])*1000.,
        max_A=max(y.max_amp),top_m_s=max(abs(y.v)),span_mm=np.ptp(y.x)*1.e3,
        zero_peak_A=max(abs(y.q[950:1150])) if mode=="fixed" else None,
        overshoot_A=max(abs(y.q))-1.4 if mode=="fixed" else None,
        min_edge_ns=min(y.edge_margin_ns),electrical_deg=offset,
        trim_mA=max(abs(y.extra_A))*1000.,hit_pct=100.*np.mean(abs(y.extra_A)>cfg.limit-1.e-9),
        trip=int(max(y.current_fault)),phase_bad=int(max(y.angle_fault)),
        stale=int(sum(y.frozen_inputs)),balance_uJ=max(abs(balance(y)))*1.e6)
    if mode=="tone":
        freq=(25.,50.,100.,200.,450.)[i]
        d=np.exp(-2j*np.pi*freq*np.arange(len(y))/FS)[last]
        gain=(d@y.q[last])/(d@amps[last])
        predicted=response(Point(count=2*cfg.cycles),cfg.track,cfg.lag,freq)
        result.update(Hz=freq,fundamental_mA=1.4e3/np.sqrt(2.)*abs(1.-gain),
            observed=abs(gain),phase_deg=np.angle(gain,deg=True),
            ideal=abs(predicted),ideal_deg=np.angle(predicted,deg=True),
            predicted_mA=1.4e3/np.sqrt(2.)*abs(1.-predicted),
            difference_mA=1.4e3/np.sqrt(2.)*abs(gain-predicted))
    return rounded(result,9)


def ensemble(data):
    key=lambda r:(r["axis"],r["mode"],r["config"],r["detail"])
    ref={(r["axis"],r["mode"],r["i"]):r for r in data if r["config"]=="line" and r["detail"]==1}
    for (axis,mode,label,detail),group in groupby(data,key):
        rows=list(group)
        def v(k):return np.array([x[k] for x in rows])
        original=[ref[axis,mode,r["i"]]["rms_mA"] for r in rows]
        yield rounded(dict(axis=axis,mode=mode,config=label,detail=detail,n=len(rows),
             median_mA=np.median(v("rms_mA")),high_mA=max(v("rms_mA")),
             peak_mA=max(v("peak_mA")),lower=sum(v("rms_mA")<original),
             trim_mA=max(v("trim_mA")),worst_clip_pct=max(v("hit_pct")),
             peak_A=max(v("max_A")),top_m_s=max(v("top_m_s")),span_mm=max(v("span_mm")),
             steady_mA=np.median(v("tail_mA")),electrical_deg=max(v("electrical_deg")),
             trips=sum(v("trip")>0),bad_angles=sum(v("phase_bad")>0),
             stale=sum(v("stale")),energy_uJ=max(v("balance_uJ"))),9)


def single(cfg,mode,i=0):
    y,amps=manoeuvre(True,cfg,mode,i)
    row=dict(config=cfg.key,mode=mode,i=i,rms_mA=1000.*rms(y.q-amps),
             peak_A=max(y.max_amp),trip=int(max(y.current_fault)))
    return (y,),row


def emulate(record):
    with thumb.emulated() as (r,build):
        rows=[]
        for cfg in (SPEED,OBS,TRIM,SLOW):
            for mode in ("hit","mixed","fixed"):
                rows.append(thumb_grip.paired(r,single,cfg,mode))
        save(EVIDENCE/"tracking_core.csv",tab(rows),record)
        info={k:build[k] for k in ("code","compile","packages","host","tools")}
        save(EVIDENCE/"tracking_core.json",canonical(info|dict(calls=r.history)),record)


def main(record):
    data=[];tones=[]
    for arm in (True,False):
        with entry(arm):
            for mode in ("clean","plain","hit","fixed","mixed"):
                for cfg in cases(arm):
                    for i in range(24 if mode=="mixed" else 3):
                        data.append(assess(arm,cfg,mode,i))
            for cfg in (FIT,TRIM):
                for detail in (2,4,8):
                    data.append(assess(arm,cfg,"hit",0,detail))
            for cfg in (FIT,MILD,SMALL,TRIM):
                tones.extend(assess(arm,cfg,"tone",i) for i in range(5))
    rows=list(ensemble(data))
    OUT.mkdir(exist_ok=True,parents=True)
    save(EVIDENCE/"tracking.csv",tab(rows),record)
    save(EVIDENCE/"tracking_mixed.csv",tab([r for r in data if r["mode"]=="mixed"]),record)
    save(EVIDENCE/"tracking_tone.csv",tab(tones),record)
    (OUT/"tracking_cases.csv").write_text(tab(data))
    print(tab([x for x in rows if x["mode"]=="mixed"]),flush=True)
    emulate(record)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    main(parser.parse_args().record)
