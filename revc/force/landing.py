"""A soft, staged face over a moving finger can reverse the sensor choice."""
import argparse
from functools import lru_cache

import numpy as np
from scipy.stats import qmc

from ..baseline import save,tab
from . import GF,EVIDENCE,OUT
from .backoff import OPEN,REACH,attempt,summarize
from .coating import Layer
from .encounter import specimen,SKINS,seconds,variety
from .reference import rounded

DEV=5924786
HOLD=2589201
SPRING=SKINS["gentle"]|dict(face_knee=.00053,face_dash=.16)
ARRIVE=OPEN|dict(seek=.020)
DIAMETER=.008
RHO=1070.
SUPPORT=.000030


@lru_cache(maxsize=8)
def draw(seed):
    # Separate ordering from both the mechanics and the surface labels.
    return qmc.Sobol(6,scramble=True,seed=seed^46105).random_base2(6)


def setting(i,seed):
    x=draw(seed)[i]
    return Layer(radius=.004*4**x[0],thickness=.00025*5**x[1],
          young=60000.*7**x[2],mode=1+int(x[3]*2))


def assembly(i,stage,place,seed,layer=None):
    if layer is None: layer=setting(i,seed)
    _,s=specimen(i,{},seed)
    overrides=layer.inputs()|dict(g1=0.,g2=0.,g3=0.,tip_mass=place*s["tip_mass"])
    # A backing plate plus all the silicone. In the direct case the
    # same total mass is added to the downstream moving link.
    mass=SUPPORT+RHO*np.pi*.25*DIAMETER**2*layer.thickness
    if stage:
        skin=stage|dict(face_mass=mass)
    else:
        skin={}
        amt=mass*(.8+.4*variety(seed)[i,1])
        overrides.update(load_mass=s["load_mass"]+amt,tip_mass=overrides["tip_mass"]+amt)
    return layer,skin,overrides


def drop(i,stage=SPRING,place=0.,law=ARRIVE,seed=HOLD,layer=None,end=.52,exit=.15,
         style="mechanics",extra=None,goal=GF,**stimulus):
    a,skin,w=assembly(i,stage,place,seed,layer)
    p=w|(extra or {})
    r,d=attempt(i,skin,law,seed,goal,end,exit,style,p,**stimulus)
    # Static field corresponding to the measured peak. A fast collision
    # can violate the quasi-static assumption before reaching that load.
    x=a.inverse(d["worst_gf"]*GF)
    force,energy,radius,centre=a.at(x)
    f=first_touch(r)
    beyond=np.flatnonzero(r.peak[:seconds(end)]>.1*GF)
    j=seconds(end)
    b=int(beyond[0]) if beyond.size else j
    v=np.max(r.peak[b:j])/GF if b<j else 0.
    same=float(np.sum(r.peak[b:j]==0.)*.05)
    peak=np.argmax(r.peak[:j])
    velocity=(r.speed[f-1] if f else 0.)
    wt=specimen(i,skin,seed,style)[1]
    dt=(peak-f)*50. if f is not None else None
    face=wt.get("face_mass",0.)
    rms=np.median(abs(r.estimated[j-400:j]-r.actual[j-400:j]))/GF
    # Shear wave transit across one thickness, only a time scale.
    nu=.5 if a.mode==2 else .49
    wave=a.thickness*np.sqrt(2.*(1.+nu)*RHO/a.young)*1.e6
    z=dict(i=i,mode=a.mode,h_mm=1.e3*a.thickness,radius_mm=a.radius*1.e3,young_kPa=a.young/1.e3,
        moving_mg=face*1.e6,sensed_g=1.e3*p["tip_mass"],
        displacement_um=x*1.e6,stored_nJ=energy*1.e9,central_kPa=centre/1.e3,
        area_mm2=1.e6*np.pi*radius**2,depth_h=x/a.thickness,a_R=radius/a.radius,
        small=int(x/a.thickness<=.1 and radius<=.2*a.radius),
        wave_us=wave,delay_peak_us=dt,actual_peak_gf=v,estimated_gf=r.estimated[peak]/GF,
        initial_nJ=.5*(face or p["load_mass"])*velocity**2*1.e9,
        nominal_gf=goal/GF,late_diff_gf=rms,lost_ms=same,
        bottom_um=1.e6*max(0.,d["layer_mm"]*.001-wt.get("face_knee",0.)) if face else 0.)
    return r,rounded(z|d,8)


def first_touch(y):
    v=np.flatnonzero(y.peak>0.)
    return int(v[0]) if len(v) else None


def alternatives():
    yield "direct",{},1.,REACH
    yield "direct_fast",{},1.,ARRIVE
    for label,weight in (("deep",1.),("close",.3),("face",0.)):
        yield label,SPRING,weight,ARRIVE
    yield "soft",SPRING|dict(face_spring=25.,face_knee=.0008),0.,ARRIVE
    yield "faster",SPRING,0.,ARRIVE|dict(seek=.030)
    yield "slower",SPRING,0.,ARRIVE|dict(seek=.014)
    yield "near",SPRING,.1,ARRIVE


def compare(n=64):
    for i in range(n):
        for name,stage,place,law in alternatives():
            r,d=drop(i,stage,place,law)
            yield dict(variant=name,**d)
        if i%8==7: print("land",i+1,flush=True)


def summary(data):
    for stat in summarize(data,("variant",)):
        a=[r for r in data if r["variant"]==stat["variant"]]
        metric=dict(within=sum(r["small"] for r in a),
            bounced=sum(r["lost_ms"]>0. for r in a),
            bottomed=sum(r["bottom_um"]>0. for r in a),max_depth_h=max(r["depth_h"] for r in a),
            max_a_R=max(r["a_R"] for r in a),max_kPa=max(r["central_kPa"] for r in a),
            count_small=sum(r["small"] and r["complete"] for r in a),
            mean_kPa=np.mean([r["central_kPa"] for r in a]))
        yield rounded(stat|metric,8)


def main(record=False):
    OUT.mkdir(exist_ok=True,parents=True)
    observations=list(compare())
    stats=list(summary(observations))
    (OUT/"landing.csv").write_text(tab(observations))
    save(EVIDENCE/"landing.csv",tab(stats),record)
    save(EVIDENCE/"pressure.csv",tab([r for r in observations if r["variant"]=="face"]),record)
    print(tab(stats))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
