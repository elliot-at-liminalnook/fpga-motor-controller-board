"""Challenge apparently good current tracking on a stiff spring."""
import argparse
from dataclasses import replace
from itertools import product

import numpy as np
from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,OUT
from .finger import FS,schedule,run,balance
from .receiver import entry
from .reference import rounded,rms
from .spin_control import FIT
from .tracking import TRIM,SMALL,MED,MILD,SPEED,OBS
from .track_math import stability,Point,RATIO


def hold(cfg,press=4.,spring=200000.,quiet=.06,arm=True,detail=1,drag=.5,
         step=.002,time=.38,supply="fixture",i=0,corner=True,override=None):
    # The statically compressed spring presses against the finger.
    # A fixture supplies a constant opposing load. Alternatively remove
    # the fixture load during a transfer to motor torque before the tap.
    ang=.37+i*2.126
    w=cfg.world(arm,i,0.,ang,detail)
    w.update(load_mass=.010,viscous=drag,sigma_deg=quiet,pad=1./spring,power=1.)
    if corner:w.update(kt=.032909*1.1,r=1.013,adc_gain=.98)
    c=cfg.loop(arm,ang)
    t=np.arange(round(time*FS))/FS
    q=t*0.
    ext=q-press
    if supply=="fixture":
        w.update(v0=step)
    elif supply=="motor":
        transfer=np.clip(t/.04,0.,1.)
        transfer=transfer**3*(10.-15.*transfer+6.*transfer**2)
        # Finite transition, equilibrium only in the calibration model.
        q=press*transfer*.98/(w["kt"]*RATIO) if corner else press*transfer/(w["kt"]*RATIO)
        ext=-press*(1.-transfer)
        ext[(t>=.055)&(t<.0555)]-=step*.136432653/.0005
    else:raise ValueError(supply)
    if override is not None:
        need(np.shape(override)==q.shape,"pressure replay duration")
        q=override
    u=schedule(time,current=q,external=ext,surface=-press/spring)
    y=run(u,w,c)
    return y


def score(arm,cfg,spring=200000.,drag=.5,supply="fixture",i=0,corner=True,detail=1):
    y=hold(cfg,arm=arm,spring=spring,drag=drag,supply=supply,i=i,corner=corner,detail=detail)
    # Keep both the local linear prediction and the actual nonlinear
    # behavior when the stage runs out of room or loses contact.
    k=.032909*(1.1 if corner else 1.)
    p=Point(load=.01,drag=drag,spring=spring,kt=k,
            r=1.05 if corner else .802,sensor=.98 if corner else 1.)
    mode=supply=="fixture"
    first=0 if mode else 1100
    if cfg.speed_ff:
        rho=hz=rate=None
    else:
        rho,hz=stability(p,cfg.track,cfg.lag,cfg.decay*.001)
        rate=FS*np.log(rho)
    a=y.actual[first:]-4.
    z=a[:4000].reshape(10,-1)
    level=np.sqrt(np.mean(z**2,axis=1))
    measured=np.polyfit((.5+np.arange(len(z)))*.02,np.log(level+1.e-9),1)[0]
    line=np.abs(np.fft.rfft(a[:4000]*np.hanning(4000)))
    tone=np.argmax(line[1:])+1
    free=np.flatnonzero(y.least<=0.)
    return rounded(dict(axis="C" if arm else "RTL",config=cfg.key,support=supply,
            spring=spring,drag=drag,i=i,corner=int(corner),detail=detail,
            radius=rho,mode_Hz=hz,growth_s=rate,observed_s=measured,
            observed_Hz=tone*FS/4000.,initial_N=rms(a[:800]),final_N=rms(a[-800:]),
            max_N=max(y.peak),min_N=min(y.least),free=int(len(free)>0),
            lost_ms=1.e3*free[0]/FS if len(free) else None,
            high_A=max(y.max_amp),budget_mA=1000.*max(abs(y.extra_A)),fault=int(max(y.current_fault)),
            near=sum(y.close_samples),energy_uJ=max(abs(balance(y)))*1.e6),9)


def graph():
    # Every interval retains both extrema and the energy residual. Locally
    # decimate time for drawing. Determine peaks from every subinterval.
    for cfg in (FIT,TRIM,SMALL):
        y=hold(cfg)
        for j in range(0,len(y),10):
            a=y[j:j+10]
            yield rounded(dict(config=cfg.key,ms=(j+5)*1000./FS,
                  mean_N=np.mean(a.actual),max_N=max(a.peak),min_N=min(a.least),
                  command_mA=1.e3*np.mean(a.sent_A),motor_mA=np.mean(a.q)*1.e3,
                  indication_mA=np.mean(a.q_adc)*1.e3,contact_ms=sum(1.-a.free_fraction)*1.e3/FS),8)


def main(record):
    data=[]
    for arm in (True,False):
        with entry(arm):
            options=(FIT,TRIM,SMALL,MILD,MED)+((SPEED,OBS) if arm else ())
            for cfg in options:
                for supply,corner,i in product(("fixture","motor"),(True,False),range(3)):
                    data.append(score(arm,cfg,supply=supply,i=i,corner=corner))
                if cfg in (FIT,TRIM):
                    data.extend(score(arm,cfg,detail=j) for j in (2,4,8))
                    data.extend(score(arm,cfg,drag=drag,spring=k)
                          for drag,k in product((.5,1.,2.,4.,8.),(2000.,50000.,200000.))
                          if (drag,k)!=(.5,200000.))
    save(EVIDENCE/"ringing.csv",tab(data),record)
    save(EVIDENCE/"ringing_trace.csv",tab(list(graph())),record)
    print(tab([x for x in data if x["i"]==0 and x["spring"]==200000. and x["drag"]==.5 and
               x["corner"] and x["detail"]==1 and x["support"]=="fixture"]))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
