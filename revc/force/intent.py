"""Put the expected voltage change in the planned trajectory only.

The correction is a bounded, scheduled current request. It has no input
from measured current, encoder, contact, true motion or disturbance.
Withdrawing the request removes the scheduled correction as well.
"""
import argparse
from itertools import groupby,product

import numpy as np
from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,OUT
from .receiver import entry
from .finger import FS,run,schedule,balance
from .spin_control import FIT
from .tracking import TRIM,manoeuvre,conditions
from .reference import rounded,rms
from .track_math import J,MOTOR,RATIO,T,K


def forecast(current,load=.045,drag=.5,cap=.060,kind="intent"):
    need(kind in ("line","trim","intent","change","acceleration"),"choice")
    if kind in ("line","trim"):return np.zeros_like(current)
    # First order terms only. For same-frame mean current, subtract 50 us
    # midpoint + aperture age, expressed in units of a 50 us hold.
    ki=.38*.790
    resistive=.802/ki-1.25
    opposing=(2./3.)*K*RATIO*T/ki
    v=prev=0.
    result=[]
    for q in current:
        a=(q*MOTOR-drag*v)/(J*RATIO**2+load)
        d=opposing*a if kind!="change" else 0.
        if kind!="acceleration":d+=resistive*(q-prev)
        result.append(d)
        v+=a*T
        prev=q
    return np.clip(result,-cap,cap)


def flight(arm,mode,kind,i=0,load=.045):
    angle=.37+i*2.126
    cfg=TRIM if kind=="trim" else FIT
    w=cfg.world(arm,i,0.,angle)
    w.update(load_mass=.045,viscous=.5,sigma_deg=.06)
    c=cfg.loop(arm,angle)
    t=np.arange(round(.080*FS))/FS
    q=1.4*np.sin(2.*np.pi*t/.040)
    f=np.zeros_like(t)
    if mode=="mixed":
        w.update(conditions(i))
        q=1.05*np.sin(2.*np.pi*25*t)+.2*np.sin(2.*np.pi*125*t)
        f[(t>=.018)&(t<.020)]=15.
        f[(t>=.055)&(t<.057)]=-15.
    elif mode=="hit":
        f[(t>=.018)&(t<.020)]=25.
    else:need(mode=="plain","flight")
    add=forecast(q,load=load,kind=kind)
    y=run(schedule(.08,current=q+add,surface=1.,external=f),w,c)
    if kind in ("line","trim") and i==0:
        old,original=manoeuvre(arm,cfg,mode,i)
        need(np.array_equal(y,old) and np.array_equal(original,q),"mismatched reversal")
    return rounded(dict(axis="C" if arm else "RTL",mode=mode,config=kind,i=i,
          assumed_kg=load,rms_mA=rms(y.q-q)*1000.,peak_mA=max(abs(y.q-q))*1000.,
          read_mA=rms(y.q_adc-q)*1000.,peak_extra_mA=max(abs(y.sent_A-q))*1000.,
          max_A=max(y.max_amp),top_m_s=max(abs(y.v)),stroke_mm=np.ptp(y.x)*1.e3,
          trip=int(max(y.current_fault)),energy_uJ=max(abs(balance(y)))*1.e6),9)


def wall(arm,kind,spring=20000.,slow=1,i=0,detail=1,wait=0.):
    # A fixture blocks the planned trajectory at +2 mm. Issue the
    # precomputed sequence until the pressure reading crosses 50 mN.
    cfg=TRIM if kind=="trim" else FIT
    angle=.37+i*2.126
    w=cfg.world(arm,i,0.,angle,detail)
    w.update(load_mass=.045,viscous=.5,sigma_deg=.06,pad=1./spring,power=1.)
    c=cfg.loop(arm,angle)
    time=.04*slow+.02
    t=np.arange(round(time*FS))/FS
    q=1.4/slow**2*np.sin(2.*np.pi*25*t/slow)
    q[t>=.04*slow]=0.
    add=forecast(q,kind=kind)
    add[t>=.04*slow]=0.
    def go(stop):
        release=np.arange(len(q))>=stop
        # This is a zero current request, not a driver shutdown. The
        # rejected feedback trim retains its own state. Report it below.
        return run(schedule(time,surface=.002,current=np.where(release,0.,q+add)),w,c)
    # Replay implements a causal one-way transition. No future samples
    # select the time. Verify equality through the decision on both passes.
    y=go(len(q))
    got=np.flatnonzero((y.sensed>=.05)&(y.witness>0))
    need(len(got)>0,"never observed wall")
    hit=int(got[0])
    cut=hit+round(wait*1.e-3*FS)
    a=go(cut)
    need(np.array_equal(a[:cut],y[:cut]) and a.sensed[hit]==y.sensed[hit] and
         cut<len(a) and not np.any(a.amps[cut:]) and
         (kind=="trim" or not np.any(a.sent_A[cut:])),"noncausal stop")
    contact=np.flatnonzero(a.peak>0.)
    need(len(contact)>0 and hit>=contact[0],"missed wall")
    index=contact[0]
    peak=a.peak.argmax()
    return rounded(dict(axis="C" if arm else "RTL",config=kind,spring=spring,slow=slow,
         i=i,detail=detail,wait_ms=wait,at_ms=index*1.e3/FS,
         sense_ms=(hit-index)*1.e3/FS,indicated_N=a.sensed[hit],
         before_N=max(a.peak[:cut]),max_N=max(a.peak),
         speed_m_s=a.v[index-1],max_ms=(peak-index)*1.e3/FS,
         energy_mJ=.5*(J*RATIO**2+.045)*a.v[index-1]**2*1.e3,
         elastic_N=np.sqrt(spring*(J*RATIO**2+.045))*abs(a.v[index-1]),
         impulse_Ns=sum(a.actual)/FS,final_N=a.actual[-1],overload=int(max(a.over)),
         fault=int(max(a.current_fault)),peak_A=max(a.max_amp),
         after_mA=max(abs(a.sent_A[cut:]))*1.e3,extra_mA=max(abs(a.sent_A[:cut]-q[:cut]))*1.e3,energy_uJ=max(abs(balance(a)))*1.e6),9)


def summarize(data):
    group=lambda x:(x["axis"],x["mode"],x["config"],x["assumed_kg"])
    original={(r["axis"],r["mode"],r["i"]):r for r in data if r["config"]=="line"}
    for (a,m,k,l),g in groupby(data,group):
        xs=list(g)
        e=[r["rms_mA"] for r in xs]
        yield rounded(dict(axis=a,mode=m,config=k,assumed_kg=l,n=len(xs),
              lower=sum(r["rms_mA"]<original[a,m,r["i"]]["rms_mA"] for r in xs),
              median_mA=np.median(e),high_mA=max(e),peak_mA=max(r["peak_mA"] for r in xs),
              actual_A=max(r["max_A"] for r in xs),max_extra_mA=max(r["peak_extra_mA"] for r in xs),
              trips=sum(r["trip"]!=0 for r in xs)),9)


def main(record):
    data=[];contact=[]
    for arm in (True,False):
        with entry(arm):
            for mode in ("plain","hit","mixed"):
                for kind in ("line","change","acceleration","intent","trim"):
                    for load in ((.045,.01,.2) if kind=="intent" and mode=="mixed" else (.045,)):
                        data.extend(flight(arm,mode,kind,i,load) for i in range(24 if mode=="mixed" else 3))
            for kind in ("line","intent","trim"):
                for spring,slow,i in product((2000.,20000.,200000.),(1,2,4,8),range(3)):
                    contact.append(wall(arm,kind,spring,slow,i))
                for detail in (2,4,8):
                    contact.append(wall(arm,kind,200000.,detail=detail))
                for delay in (1.,3.,5.):
                    contact.append(wall(arm,kind,200000.,wait=delay))
    summary=list(summarize(data))
    save(EVIDENCE/"intent.csv",tab(summary),record)
    save(EVIDENCE/"intent_cases.csv",tab(data),record)
    save(EVIDENCE/"early_wall.csv",tab(contact),record)
    print(tab([r for r in summary if r["axis"]=="C"]))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
