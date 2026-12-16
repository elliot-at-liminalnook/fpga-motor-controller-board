"""Reapply the grip and paired adjustments while a fixture pulls sideways."""
import argparse
from dataclasses import dataclass

import numpy as np

from ..held import need
from . import GF
from .alternates import DIRECT,mount
from .calibrated import Readout,configure,diagnosis
from .carry_test import pairs,report
from .delicate import totals
from .finger import INPUT,FS,balance,run
from .reduce_beam import parameters
from .transition import window


NEW=540932


@dataclass(frozen=True)
class Pull:
    ratio: float=.55
    rise: float=.025
    corner: float=2.6
    migration: bool=False
    wait: int=2
    reversed: bool=False
    missing: bool=False
    active: bool=True
    tilt: float=0.
    lag_ms: float=0.
    fall: float=.095
    linear: bool=False


def channel(force,seed,p):
    """A completed 1 ms measurement then a transport delay."""
    rng=np.random.default_rng(seed+38798)
    group=FS//1000
    count=len(force)//group
    raw=force[:group*count].reshape(-1,group).mean(1)
    noise=rng.normal(0.,.003,len(raw))
    applied=raw*(1.+rng.uniform(-.01,.01))+rng.uniform(-.015,.015)+noise
    indicated=np.repeat(np.r_[np.zeros(1+p.wait),applied],group)[:len(force)]
    if p.lag_ms:
        from .inertial import lag
        indicated=lag(indicated,FS,1./(.001*p.lag_ms*2.*np.pi))
    return -indicated if p.reversed else indicated


def program(n,plan,id,p):
    rng=np.random.default_rng(id+1674)
    # The applied pull has its own clock. Both the original and the
    # sham adjustment receive this same signal.
    f=plan.high
    a,b,c,d,e,last=plan.marks()
    onset=b+round(.115*FS)
    width=round(p.rise*FS)
    need(onset+width<=b+round(.24*FS) and width>0 and 0.<p.fall<.145,"pull schedule")
    t=np.arange(n)
    def ramp(t):
        x=np.clip(t,0.,1.)
        return x*x*(3.-2.*x)
    u=ramp((t-onset)/width)
    v=ramp((t-c)/(p.fall*FS))
    ratio=p.ratio*rng.choice([-1.,1.])
    edge=p.corner*rng.choice([-1.,1.])
    # Set the force back to zero as normal load is released. Check
    # feasibility afterward against actual minimum contact and friction.
    drop=plan.inputs(0.)[:,0]
    fraction=u*(1.-v)
    fraction[c:]*=drop[c:]/f
    q=f*ratio*fraction
    offset=edge*(2.*u-1.) if p.migration else np.full(n,edge)
    mean=q+.5*np.diff(q,append=q[-1]) if p.linear else q
    observation=channel(mean,id,p)
    if p.missing: observation[onset:]=0.
    return onset,width,q,offset,observation


def article(i,f,p=Pull(),seed=NEW,moving=False,env=None,refine=1,adjust=None):
    s=Readout(DIRECT)
    if env: s=Readout(DIRECT,environment=env)
    meta,legs,model=configure(i,f,s,seed=seed,moving=moving)
    u,w,c,z=model
    id=meta["device"]
    number=int(w["gain"]>.95)+int(w["gain"]>1.05)
    physical,weights=parameters(number,id,p.tilt)
    mount(w,physical["beam_k"])
    w.update(physical)
    if p.active: c.update(weights)
    start,length,q,x,r=program(len(u),legs[1],id,p)
    for name,val in (("tangent",q),("offset_mm",x),("side_read",r)):
        u[:,list(INPUT).index(name)]=val
    if p.linear:
        for name,val in (("tangent_inc",q),("offset_inc",x)):
            u[:,list(INPUT).index(name)]=np.diff(val,append=val[-1])
    w["refine"]=refine
    if adjust: adjust(w,c,u)
    m=start+length
    meta.update(onset=start,duration=length,shape=number,
        ratio=q[m]/f,offset_mm=x[m],refine=refine)
    return meta,legs,model


def score(y,meta,legs,model):
    u,w,c,z=model
    s=meta["onset"]
    b=s+meta["duration"]
    a=legs[0][1]["at"]
    q=u[:,list(INPUT).index("tangent")]
    ratio=np.max(np.divide(abs(q),np.maximum(y.least,1.e-10)))
    contact=np.all(y.least[s:a]>0.)
    def peak(x):
        return np.max(abs(x[s:a]))/GF
    def tail(x):
        return np.mean(x[a-900:a])/GF
    error=y.actual-y.request
    guess=y.estimated-y.request
    initial=error[s-900:s]
    rest=window(error[s:a]/GF)
    return dict(supported=int(ratio<=.8 and contact),max_ratio=ratio,
        max_balance_nJ=max(abs(balance(y)))*1.e9,side_work_uJ=np.ptp(y.lateral_work)*1.e6,
        stroke_um=np.max(abs(y.free_stroke))*1.e6,beam_um=max(abs(y.carrier-y.foot))*1.e6,
        touch_bias_gf=tail(y.sensitivity_N),side_adjust_gf=tail(y.side_adjust),
        first_error_gf=np.mean(initial)/GF,final_error_gf=tail(error),
        net_gf=tail(error)-np.mean(initial)/GF,final_indicated_gf=tail(guess),
        rise_peak_gf=peak(error),indicated_peak_gf=peak(guess),worst_shift_gf=peak(error-np.mean(initial)),
        settle_gf=int(rest<(a-s)/FS*1.e3),settle_ms=rest if rest<(a-s)/FS*1.e3 else None)


def compare(i,f,p=Pull(),**kwargs):
    meta,legs,model=article(i,f,p,**kwargs)
    y=run(*model)
    stats=score(y,meta,legs,model)|diagnosis(y,legs[0])
    return y,meta|stats,legs,model


def screen(n=24,seed=NEW):
    for f in (4.,10.5):
        for key,p,moving in (
                ("zero",Pull(ratio=0.,corner=0.),False),
                ("ignore",Pull(active=False),False),
                ("read",Pull(),False),
                ("slide",Pull(migration=True),False),
                ("turn",Pull(),True)):
            name=key+str(int(f))
            rows=[]
            for i in range(n):
                y,meta,legs,model=compare(i,f,p,seed=seed,moving=moving)
                meta["name"]=name
                meta["clipped"]=int(meta["clipped"] or not meta["supported"])
                rows.extend(pairs(y,meta,legs,model))
            out=list(totals(rows))
            print(name,*(r["both"] for r in out),out[0]["all_force"],out[0]["complete"],
                sum(r["supported"] for r in rows[::3]),round(max(r["rise_peak_gf"] for r in rows),3),
                round(max(r["max_balance_nJ"] for r in rows),3),flush=True)
            yield rows,out


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    report("trim_side",screen(),p.parse_args().record)
