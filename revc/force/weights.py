"""Fit an installed transducer using readings at independent reference loads."""
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from ..held import need
from . import GF
from .finger import FS
from .inertial import lag
from .stand import measure,features,FIT,check_range

# The calibration samples cover large and small loops in each direction.
# Durations include a 70 ms load ramp between plateaus. Temperature
# stations are separate equilibrated runs. Transfer time is not modeled.
LEVELS=((0.,.24),(.02,.24),(.16,.24),(.48,.24),(.83,1.48),
        (.77,.24),(.26,.24),(.08,.24),(0.,.90),
        (.045,.24),(.22,.74),(.04,.24),(.38,.24),(.07,.24),
        (.58,.71),(0.,.93))
TEMPS=(0.,-6.,10.)
SEED=3241587


def ramp(values,cycles=1400):
    """Create known levels and intervals which exclude initial settling."""
    total=sum(round(d*FS) for _,d in values)
    f=np.empty(total)
    start=0
    last=values[0][0]
    stable=[]
    for force,d in values:
        n=round(d*FS)
        need(n>=cycles+1600,"insufficient settled measurement")
        j=start+cycles
        u=np.arange(cycles)/cycles
        f[start:j]=last+(force-last)*u*u*(3.-2.*u)
        f[j:start+n]=force
        stable.append(slice(j+600,start+n))
        start+=n
        last=force
    need(total==start,"weights")
    return f,stable


def probe(temperature,seed,session,gradient=0.,tau=.35):
    """Remote temperature indication. Time resolution is 125 ms.

    Approximate the integrated readout with the mean over the previous
    conversion. Use only readings already available at each update.
    """
    rng=np.random.default_rng(seed+9687)
    bias=rng.uniform(-.10,.10)
    rng=np.random.default_rng(seed+7315+session)
    sensed=lag(np.asarray(temperature)+gradient,FS,1./(2.*np.pi*tau))
    k=FS//8
    groups=len(sensed)//k
    values=np.r_[sensed[0],sensed[:groups*k].reshape(groups,k).mean(1)]
    code=np.rint((values+bias)*128.+rng.normal(0.,1.,len(values)))
    return np.repeat(code/128.,k)[:len(sensed)]


def reference(spec,seed,sequence,session):
    """Known mass labels and a separate unknown realized load.

    Use 35 ppm common scale uncertainty including gravity error. The
    smaller independent offsets assume a force reference fixture. Both
    become unknowns again for a separate verification fixture.
    """
    rng=np.random.default_rng(seed+9486)
    gain=rng.uniform(-35.,35.)*1.e-6
    rng=np.random.default_rng(seed+91343+session)
    real=[]
    for f,d in sequence:
        reading=0. if not f else f*(1.+gain)+rng.uniform(-.007,.007)*GF
        real.append((reading,d))
    force,steady=ramp(real)
    check_range(spec,force)
    return force,steady


def anchor(spec,seed):
    """Fit zero and span after one initial loading at the reference temperature."""
    mass=.75*spec.span
    f,stable=reference(spec,seed,((0.,.35),(mass,.47)),2)
    y=measure(spec.device(seed)|dict(seed=seed+221),{},f)
    need(not y.overload[-1],"unexpected overload in span measurement")
    zero,loaded=[np.mean(y.raw[j.stop-2400:j.stop]) for j in stable]
    need(loaded>zero+.5*mass,"insufficient spring response")
    return dict(cal_span=spec.span,cal_offset=zero,cal_gain=mass/(loaded-zero))


def station(spec,seed,temperature,point,session):
    sequence=[(v*spec.span,d) for v,d in LEVELS]
    f,steady=reference(spec,seed,sequence,session)
    rng=np.random.default_rng(seed+859+session)
    # Slightly different readings if refitted for each temperature.
    attach=spec.repeat/spec.transfer
    w=spec.device(seed)
    w["zero"]+=rng.uniform(-.022,.022)*attach
    w["gain"]+=rng.uniform(-.03,.03)*attach/spec.span
    w["seed"]=seed+732+session
    t=np.full(len(f),temperature)
    sensor=probe(t,seed,session,gradient=rng.uniform(-.04,.04))
    y=measure(w,point,f,t,thermometer=sensor)
    need(not y.overload[-1],"instrument outside range during weighing")
    # Each interval contributes up to five nonoverlapping 40 ms averages.
    features_all=features(y)
    for (label,_),j in zip(sequence,steady,strict=True):
        count=min(5,(j.stop-j.start)//800)
        for end in np.linspace(j.start+800,j.stop,count).round().astype(int):
            select=slice(end-800,end)
            yield np.mean(features_all[select],axis=0),label-np.mean(y.calibrated[select])


def regression(spec,x,b,indices,weight=1.):
    """Penalize corrections disproportionate to the declared error scales."""
    d=spec.transfer
    v=spec.curve/d
    h=spec.turn/d
    r=spec.slow/d
    a=10.*spec.temp0/d
    g=10.*spec.temp1/d
    # Penalties are fixed before looking at held-out readings.
    scales=np.array([v,5.*v,9.*v,6.*v,a,a*.12,g,h*.2,h*.4,h*.4,h*.2,
                     r*.10,r*.18,r*.45,r*.65])
    sigma=np.hypot(.009*GF,25.e-6*spec.span)
    sigma=np.hypot(sigma,.37*spec.span/(spec.voltage*np.sqrt(288.)))
    need(np.all(scales>0.) and indices and x.shape==(len(b),len(scales)),"fit shape")
    prior=np.diag(weight*sigma/scales[indices])
    design=np.vstack((x[:,indices],prior))
    target=np.r_[b,np.zeros(len(indices))]
    coeff=np.linalg.lstsq(design,target,rcond=1.e-10)[0]
    return {FIT[i]:v for i,v in zip(indices,coeff,strict=True)}


@lru_cache(maxsize=512)
def fits(spec,seed):
    """Return independent affine, polynomial, temperature and history fits."""
    affine=anchor(spec,seed)
    rows=[]
    for i,temp in enumerate(TEMPS):
        rows.extend(station(spec,seed,temp,affine,10+i))
        if not i: n=len(rows)
    x,b=map(np.array,zip(*rows,strict=True))
    options={"span":affine,"curve":affine|regression(spec,x[:n],b[:n],list(range(4)))}
    for mode,j in (("thermal",7),("turn",11),("history",15)):
        options[mode]=affine|regression(spec,x,b,list(range(j)))
    return options


@dataclass(frozen=True)
class Environment:
    """Scale of a change in unknown seating, wiring and thermal tracking."""
    mount: float=.2
    gradient: float=.25
    difference: float=1.
    drift: float=1.
    update: float=.35


WARM=Environment()
STABLE=Environment(0.,0.,0.,0.)
GRADIENT=Environment(.6,1.5,1.,3.,.8)


def installed(spec,seed,ext=WARM):
    """One changed assembly, common to every estimator on this trial."""
    rng=np.random.default_rng(seed+6193)
    w=spec.device(seed)
    shift=ext.mount*spec.repeat/spec.transfer
    w["zero"]+=shift*rng.uniform(-1.,1.)
    w["gain"]+=shift/spec.span*rng.uniform(-1.,1.)
    w["seed"]=seed+117
    return w


def exposure(n,seed,ext=WARM,session=40):
    rng=np.random.default_rng(seed+22842)
    temp=rng.uniform(2.,9.)*ext.difference
    angle=rng.uniform(-1.,1.)
    offset=rng.uniform(-1.,1.)
    t=np.arange(n)/FS
    # Start warm. Include a heating or cooling transient and a
    # spatial difference between thermometer and sensitive material.
    delta=ext.drift*angle*(1.-np.exp(-t/1.4))
    true=temp+delta
    observed=probe(true,seed,session,ext.gradient*offset,ext.update)
    return true,observed


def tare(w,law,temperature,sensed,extra=0.):
    n=round(.12*FS)
    f=np.full(n,extra)
    y=measure(w|dict(seed=w["seed"]+55),law,f,temperature,thermometer=sensed)
    need(not y.overload[-1],"tare outside sensor range")
    return law|dict(cal_tare=law.get("cal_tare",0.)+np.mean(y.calibrated[-2000:]))
