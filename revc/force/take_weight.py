"""Use the grip probe to plan a slower transfer for an object that can sag."""
import argparse
from dataclasses import dataclass,replace
import numpy as np

from . import EVIDENCE
from ..baseline import save,tab
from ..held import need
from .caliper import mixed,observe,plane
from .handoff import FS,INPUT,MIXED,FILTER,STEADY,DRIFT
from .flight import support
from .pinch import MOTION
from .weights import exposure
from .transfer import smooth
from .reference import rounded

SEED=6065657


@dataclass(frozen=True)
class Transfer:
    name:str
    stroke:float=.00072
    first:float=.14
    rest:float=.32
    extra:float=0.
    rolling:bool=False


OLD=Transfer("staged")
LONG=Transfer("long",.0025,.30,.37,.24)
SLOW=Transfer("longer",.0028,.63,.46,.66)


def identify(s,g,marks,p):
    data=plane.read(g,s,marks,p)
    if not data.timely:return None
    if not np.all((data.force[:,2:]>=3.8)&(data.force[:,2:]<=4.2)):return None
    change=(data.side[:,2]-data.side[:,3])/p.depth
    if min(change)<=0.:return None
    return sum(change)


def equip(i,stiffness,policy=FILTER,seed=SEED,mu=.55,shape=1.):
    def adjust(s):
        policy.meter.install(s)
        for a,m in zip(s.devices,(shape,1./shape)):
            a.skin.update(stiffness=stiffness*m)
        for key in ("mu_a","mu_b"):s.path[:,list(MOTION).index(key)]=mu
    p=plane.Scan()
    s,ends,g,data,est=observe(i,mixed(i,seed),seed,scan=p,adjust=adjust)
    guess=est["both"] or est["aperture"]
    if guess:
        s.rule.update(normal_goal=1.,norm_first=ends[-1]+80)
        s.rule.update(zip(("guess_a","guess_b"),np.deg2rad(guess)))
    s.rule.update(place_velocity_tau=policy.velocity,place_check_tau=policy.evidence,place_ratio=policy.gain)
    return s,identify(s,g,ends,p),g


def plan(estimate,sigma,pace=.155):
    # Independent of mass or simulated stiffness. Use an assumed maximum
    # task load, a margin for pad slip and one standard deviation on the
    # difference of two measured 48 ms means.
    if estimate is None:return None
    uncertainty=2.*sigma/np.sqrt(48.)/64.e-6
    k=max(1000.,estimate-uncertainty)
    x=np.clip(5.2/k,.00072,.0048)
    first=round(max(.14,pace*np.sqrt(x/.00072)),3)
    return Transfer("measured",x,first,.32,round(first-.14,3))


def travel(v,law):
    x=law.stroke
    if not law.rolling:
        return x*smooth(v/law.first,5)+(.02-x)*smooth((v-law.first)/law.rest,5)
    # A linear ramp in acceleration, a constant acceleration interval
    # then a quintic matching both speed and acceleration at the join.
    r=.020
    T=law.first
    need(T>r,"entry acceleration")
    a=x/(T*T/2.-r*T/2.+r*r/6.)
    speed=a*(T-r/2.)
    e=np.clip(v,0.,r)
    t=np.maximum(0.,v-r)
    early=a*(e**3/(6.*r)+r*.5*t+.5*t*t)
    u=np.clip((v-T)/law.rest,0.,1.)
    tail=x+(.02-x)*smooth(u,5)+speed*law.rest*u*(1.-u)**3*(1.+3.*u)
    tail+=.5*a*law.rest**2*u*u*(1.-u)**3
    return np.where(v<T,early,tail)


def shift(s,law):
    if law==OLD:return s
    i=round((s.plan.marks()[1]/FS+.095)*FS)
    n=round(law.extra*FS)
    k=list(MOTION).index("lift")
    d=replace(s,moves=[u.copy() for u in s.moves],plan=replace(s.plan,during=s.plan.during+n/FS))
    def wait(y):
        return np.vstack((y[:i],np.repeat(y[i-1:i],n,axis=0),y[i:]))
    d.path=wait(s.path)
    d.commands=tuple(wait(u) for u in s.commands)
    for name,u in zip(("left_cell","right_cell"),d.commands):
        u[:,list(INPUT).index("temperature")],u[:,list(INPUT).index("thermometer")]=exposure(len(u),s.meta[name])
    for u in d.moves[1:]:u["at"]+=n
    j=d.moves[1]["at"]
    v=(np.arange(i,j)-i+1)/FS
    need(v[-1]>=law.first+law.rest+.045-1.e-8 and len(d.path)==d.plan.marks()[-1],"loaded timing")
    d.path[i:j,k]=travel(v,law)
    need(np.all(np.diff(d.path[i:j,k])>=-1.e-12),"unwanted vertical reversal")
    return d


def result(s,g,est,law,q,level=4.):
    withdrawn=law is None
    apply=OLD if withdrawn else law
    d=shift(s,apply)
    m=d.moves[1]
    approach=d.plan.marks()[1]+1900
    height=d.path[:,list(MOTION).index("lift")]
    if withdrawn:
        d=replace(d,path=d.path.copy())
        height=d.path[:,list(MOTION).index("lift")]
        height[approach:]=0.
    stop=m["at"]+2*m["count"]
    w=d.run(end=stop)
    for a,b in zip(w,g):need(np.array_equal(a[:len(b)],b),"noncausal transfer fit")
    z=w.block
    check=support(z,m)
    held=slice(approach,stop)
    h=z.height[held]
    airborne=np.flatnonzero(h>0.)
    v=np.diff(height,prepend=0.)*FS
    j=approach+airborne[0] if len(airborne) else None
    slip=max(max(abs(x[held]-x[approach-1])) for x in (z.slip_a,z.slip_b))
    worst=max(max(abs(u.actual[approach:m["at"]]-level)) for u in (w.left,w.right))
    full=check["lift"] and not z.denied[-1] and slip<.0001
    k=np.array([u.skin["stiffness"] for u in d.devices])
    reference=k.sum()*(.88+.12/.55)
    return rounded(dict(index=s.meta["i"],seed=s.meta["seed"],sensor=q.name,
        method="measured" if withdrawn else law.name,declined=int(withdrawn),
        mass_g=1000.*d.block["mass"],pad_N_m=np.sqrt(np.prod(k)),ratio=k[0]/k[1],
        mu=d.path[0,list(MOTION).index("mu_a")],expected=reference,inferred=est,
        lift=int(check["lift"]),carried=int(full),down=int(max(h)<.001),
        extra_ms=apply.extra*1000.,first_ms=apply.first*1000.,stroke_mm=apply.stroke*1000.,
        sag_mm=d.block["mass"]*9806.65/reference,slip_um=slip*1.e6,
        departure_mm_s=v[j]*1000. if j is not None else None,
        speed_mm_s=max(v[held])*1.e3,accel_m_s2=max(abs(np.diff(v[held])))*FS,
        rise_mm=max(h)*1000.,clearance_mm=check["clearance_mm"],motion_um=check["tail_um"],
        worst_N=worst),8)


def compare(i,stiffness,policy=FILTER,seed=SEED,mu=.55,shape=1.,laws=(OLD,LONG),pace=.155):
    s,k,g=equip(i,stiffness,policy,seed,mu,shape)
    data=[]
    for law in (*laws,plan(k,policy.meter.sigma,pace)):
        r=result(s,g,k,law,policy)
        data.append(r)
        print(i,stiffness,r["method"],*(r[name] for name in
            ("carried","inferred","extra_ms","clearance_mm","slip_um")),flush=True)
    return data


def main(record):
    rows=[]
    for v in [4600.,3000.,2300.,2000.,1350.,1100.,950.,470.]:
        rows+=compare(4,v,laws=(OLD,LONG,SLOW))
    save(EVIDENCE/"take_weight.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
