"""Remove the external dynamic reference from selection. Research variant only."""
from dataclasses import replace
import numpy as np
from .integrate import B,C,J,G,check,GF
from . import lab

WEIGHT=200*GF


def observations(rig,seed):
    # Static bench instrument, after a settled unloaded -> 200 g step.
    # The fixture applies a force with 0.15% standard deviation. Its
    # true force and the bridge constants never enter the estimator.
    r=lab.RIG|rig
    rng=np.random.default_rng([seed,885])
    f=WEIGHT*(1.+rng.normal(0.,.0015))
    signal=r["beta"]*f+r["nonlin"]*(f/r["sensor_range"])**2+r["memory"]
    zero,point=r["bias"]+rng.normal(0.,r["force_rms"]/np.sqrt(800.),2)
    return float(zero),float(point+signal)


def gain(zero,point):
    check(np.isfinite(point-zero) and .50*WEIGHT<point-zero<1.50*WEIGHT,"bad station span")
    return WEIGHT/(point-zero)


def own(a,observed_spec=None,unscaled=False):
    # A fixed station coupon, actual unit mass and a fixed free-air gap.
    # In particular don't replace the unit's moving mass with 15 g.
    nominal=C.nominal(a)
    w,r=C.A.draw(a,nominal)
    if observed_spec:
        r.update(observed_spec)
    q=nominal.modify(world=w,rig=r)
    proxy=replace(q,device=replace(a,gap=.05)).modify(world=C.STATION_OBJECT)
    slope=1. if unscaled else gain(*observations(q.rig,a.seed+37*a.index))
    bk=C.A.breakaway(proxy)
    dry,fallback,_=C.A.coulomb_from(bk,proxy)
    zero=C.K1.free_air_tare(proxy)
    law=dict(load_scale=slope,coulomb=dry,tare=zero,relax=1.,hold_A=.32)|G
    scores=[]
    for share in (1.,0.,.5):
        tr=share*nominal.law["traction"]
        p=B.wrap(proxy.modify(law=law|dict(traction=tr)))
        u=replace(a,gap=.0005).inputs(3,0)
        y=B.run(p,u)
        check(not (y.digital.any() or y.over.any()),"commissioning trip")
        raw=y.sensed[-6000:].reshape(-1,20).mean(1)
        ripple=float(np.ptp(raw)*slope/GF)
        scores.append((ripple,tr))
        if ripple<=5.: break
    final=B.wrap(q.modify(law=law|dict(traction=min(scores)[1])))
    return final,dict(pick=min(scores)[1],ripple=min(scores)[0],attempts=len(scores),
                      bk_fallback=int(fallback),gain=slope)


def disturbances(q,name):
    if name=="static": return q
    if name=="no_fit": return q.modify(law=dict(relax=0.))
    if name=="tare_only": return q.modify(law=dict(load_scale=1.))
    if name=="sensor": return q.modify(rig=dict(memory=.0039))
    if name=="drift": return q.modify(rig=dict(bias=q.rig["bias"]-.039*GF*5.))
    if name=="backing": return q.modify(rig=dict(softening=.20))
    if name=="gear": return q.modify(world=dict(pre=5e-6,hard_share=.25))
    if name=="wear": return q.modify(world=C.K1.condition_world(q,"wear135","candidate"))
    if name=="noise": return q.modify(rig=dict(force_rms=.471*GF))
    if name=="compound":
        for key in ("sensor","drift","backing","gear","wear"):
            q=disturbances(q,key)
        return q
    raise ValueError(name)
