"""Can the hand tell a resting object from a corrupted zero while suspended?"""
import argparse
from dataclasses import replace,dataclass
import numpy as np
from ..held import need
from ..baseline import tab,save
from .handoff import program,finish,gate,FS,GF,MIXED,FILTER,DRIFT,STEADY
from .setdown import assess
from . import EVIDENCE
from .reference import rounded

NEW=6065657


@dataclass(frozen=True)
class Test:
    name:str
    distance:float=0.    # micrometres, zero to peak
    period:int=2400      # frames per cycle
    delay:float=.180
    require_slope:float=5000. # N/m
    pause:float=0.


DIRECT=Test("measured")
LONG=Test("wait",pause=.24)
ACTIVE=Test("feel",12.)
LIGHT=Test("small",3.)


def amplitude(u,period):
    # Use 2 complete cycles of the request. Also measures quadrature.
    need(u.ndim==1 and len(u)==2*period and period>=400,"response interval")
    phase=2.*np.pi*np.arange(1,len(u)+1)/period
    return 2.*np.mean(u*np.cos(phase)),2.*np.mean(u*np.sin(phase))


def indication(g,rule,signs,test):
    z=g.block
    t=z.view_tick
    k=t>0.
    t=t[k]
    x=z.view_m[k]
    at=rule["weigh_at"]
    before=x[(t>=at)&(t<at+800)]
    last=x[t>len(z)-800]
    full=len(before)>=4 and len(last)>=4
    change=float(np.mean(before)-np.mean(last)) if full else None
    src=gate(g)
    # A separate passive comparison. Require evidence that the object
    # rose relative to its free, carried position with our sign
    # convention (a positive reading is hand higher than object).
    need_view=src.weight/20000.
    optical=full and change>need_view
    if not test.distance:
        return None,None,None,change,optical
    j=round(rule["feel_at"])
    p=test.period
    u=z.side_a*signs[0]+z.side_b*signs[1]
    a,b=amplitude(u[j:j+2*p],p)
    return 2.e6*a/test.distance,a,b,change,optical


def design(s,q,test,bias=0.,fault="",rate=0.):
    extra=test.pause+2*test.period/FS if test.distance else test.pause
    ctl=replace(q,extra=q.extra+extra)
    d,start,land=program(s,ctl,bias,fault if fault in ("seized","cut","sign") else "")
    if test.distance:
        j=land+round(test.delay*FS)
        d.rule.update(feel_at=j,feel_range=test.distance*1.e-6,feel_period=test.period)
    d.sensors.update(rate=rate)
    if fault in ("step","single"):
        # Only the fault fixture knows the true mass. Drop the indicated
        # load toward a plausible unloaded reading after the pre-weigh.
        # Existing noise, gain, dynamics and delays continue normally.
        loss=-d.block["mass"]*9.80665+.010 if fault=="step" else -.088
        d.sensors.update(whole_change=start/FS,whole_da=loss if fault=="single" else loss*.5,
                          whole_db=0. if fault=="single" else loss*.5)
    else:
        need(fault in ("","seized","cut","sign"),"unrecognized challenge")
    return d,start,land,ctl


def run(s,q,test=DIRECT,bias=0.,fault="",rate=0.,trace=False,extra_gate=None):
    d,start,land,ctl=design(s,q,test,bias,fault,rate)
    low,stop=d.plan.marks()[2:4]
    g=d.run(end=low)
    read=gate(g)
    a,b=d.sensors.get("orient_a",1.),d.sensors.get("orient_b",1.)
    k,f,h,dy,view=indication(g,d.rule,(a,b),test)
    accepted=read.accept() and (not test.distance or k>=test.require_slope)
    extra={}
    if extra_gate:
        v=g.block
        used=v.view_tick>0.
        ok,shift,rate_fit,limit,sigma=extra_gate(v.view_tick[used],v.view_m[used],start,low,read.weight)
        accepted=accepted and ok
        extra=dict(fit_ok=int(ok),fit_um=None if shift is None else shift*1.e6,
                   fit_um_s=None if rate_fit is None else rate_fit*1.e6,
                   minimum_um=None if limit is None else limit*1.e6,
                   estimate_std_um=None if sigma is None else sigma*1.e6)
    w=finish(d,g,accepted)
    z=w.block
    contact=min(z.floor[low-200:low])>0. and not np.any(z.height[low-200:low])
    lifted=max(z.height[:start])>=.018
    actual=contact and lifted
    delivered=0
    total=stop if accepted else len(z)
    if accepted:
        delivered=assess(d,start,land,w,"continue_down",bias,fault,.505+ctl.extra)["completed"]
    task=d.block["mass"]*9.80665
    excess=np.convolve(z.floor[start:total]-task,np.full(100,.01),mode="valid")
    force=z.side_a*a+z.side_b*b
    true=z.shear_a+z.shear_b
    j=d.rule.get("feel_at",land)
    end=j+2*test.period if test.distance else low
    cross=slice(j,end)
    dmax=np.max(np.abs(z.place_m))
    vmax=np.max(np.abs(np.diff(z.place_m)))*FS
    need(dmax<=.00032+1.e-12 and vmax<=.004+1.e-10,"placement travel and speed")
    row=rounded(dict(index=s.meta["i"],seed=s.meta["seed"],sensor=q.name,method=test.name,
        bias_um=bias,fault=fault,mass_g=s.meta["mass"]*1000.,std_N=q.meter.sigma,
        range_um=test.distance,hertz=FS/test.period,rate_um_s=1.e6*rate,
        time_ms=(low-land)*1000./FS,criterion_N_m=test.require_slope if test.distance else None,
        room_um=dmax*1.e6,speed_mm_s=vmax*1000.,lifted=int(lifted),contact=int(contact),
        minimum_gf=min(z.floor[low-200:low])/GF,present_um=z.height[low-1]*1.e6,
        allowed=int(accepted),miss=int(not accepted and actual),unsupported=int(accepted and not actual),
        optical=int(view),view_allowed=int(read.accept() and view),view_false=int(read.accept() and view and not actual),
        impaired=int(read.failed or read.pressure_trip),ready=int(read.accept()),
        estimated_gf=read.residual/GF,actual_gf=np.mean(true[low-200:low])/GF,
        shift_um=dy*1.e6 if dy is not None else None,stiffness=k,
        signal_gf=f/GF if f is not None else None,lag_gf=h/GF if h is not None else None,
        probe_rise_um=max(z.height[cross])*1.e6,unloaded=int(np.any(z.height[cross])),
        extra_N=max(excess),land_uJ=(z.ground_J[low-1]-z.ground_J[start-1])*1.e6,
        later_uJ=(z.ground_J[total-1]-z.ground_J[low-1])*1.e6,
        later_um=max(z.height[low:total])*1.e6,retained=int(not accepted and
            min(min(u.least[low:]) for u in (w.left,w.right))>0.),
        cleared=int(accepted and max(max(u.peak[-500:]) for u in (w.left,w.right))<=0.),
        completed=int(delivered))|extra,8)
    return (row,d,w,force,start,land) if trace else row


def group(rows):
    first=rows[0]
    keys="seed sensor method bias_um fault range_um hertz rate_um_s time_ms criterion_N_m".split()
    tests="lifted contact ready impaired allowed unsupported miss retained view_allowed view_false completed cleared".split()
    def values(k): return [x[k] for x in rows if x[k] is not None]
    return rounded({k:first[k] for k in keys}|dict(n=len(rows))|
        {k:sum(values(k)) for k in tests}|dict(
        min_k=min(values("stiffness"),default=None),max_k=max(values("stiffness"),default=None),
        min_shift=min(values("shift_um"),default=None),max_shift=max(values("shift_um"),default=None),
        max_extra_N=max(values("extra_N")),max_after_uJ=max(values("later_uJ")),
        max_probe_um=max(values("probe_rise_um")),height_um=max(values("present_um"))),8)


def batch(q,variants,indices=range(10),seed=NEW):
    groups=[[] for _ in variants]
    for i in indices:
        s=q.scene(i,seed)
        for k,v in enumerate(variants):
            r=run(s,q,*v)
            groups[k].append(r)
            print(i,q.name,r["method"],r["fault"],r["bias_um"],
                  *(r[k] for k in ("ready","allowed","unsupported","completed","stiffness")),flush=True)
    return groups


def main(record):
    groups=[]
    for q in MIXED,FILTER:
        tests=(DIRECT,LONG,ACTIVE) if q==MIXED else (DIRECT,ACTIVE,LIGHT)
        groups+=batch(q,[(test,x,f) for test in tests for x,f in [(0.,""),(1500.,"step")]])
    save(EVIDENCE/"support_test.csv",tab([group(rows) for rows in groups]),record)
    save(EVIDENCE/"support_cases.csv",tab([r for rows in groups for r in rows]),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
