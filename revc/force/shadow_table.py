"""Measure static accuracy of a light spring and a separate shadow calibration."""
import argparse
from dataclasses import replace
from pathlib import Path
import numpy as np

from ..held import digest,need,canonical
from ..baseline import tab,save
from . import EVIDENCE,GF,OUT
from . import shadow as f
from .reference import rounded

SEED=616347
LEVELS=np.array([0.,.20,.50,.75,1.,1.125,1.25,1.50])
MILD=range(96)


def unit(i,group="warm",seed=SEED):
    params={
        "factory":dict(registration=0.,gradient=0.,alloy=0.,window=0.),
        "bright":dict(registration=0.,gradient=1.,alloy=0.,window=0.),
        "slid":dict(registration=1.,gradient=0.,alloy=0.,window=0.),
        "spring":dict(registration=0.,gradient=0.,alloy=1.,window=0.),
        "warm":{},
        "narrow":dict(registration=.25,gradient=.5,alloy=.25,window=.4),
        "8-bit":dict(bits=8),
        "strong":dict(alloy=2.5),
        "tare":{},
    }
    q=f.specimen(i,seed,**params[group])
    if group=="tare":q=replace(q,zero_gf=.20)
    return q


def estimate(k,dual,zero,loads=LEVELS,displacement=0.):
    transfer=k.calibrate(dual,zero)
    light=k.actual.steady(loads*GF/(k.spring*k.warm_ratio)+displacement)
    return transfer.decode(light)/GF


def measure():
    rows=[]
    for g in ("factory","bright","slid","spring","warm","narrow","8-bit","strong","tare"):
        for i in MILD:
            k=unit(i,g)
            for label,b,d in (("single",False,False),("single_tare",False,True),
                              ("paired",True,False),("paired_tare",True,True)):
                obs=estimate(k,b,d)
                err=obs-LEVELS
                rows.append(rounded(dict(group=g,id=i,read=label,stiffness=k.spring,
                     hot_ratio=k.warm_ratio,centre_shift_um=1.e6*(k.actual.centre-k.ref.centre),
                     true_zero_gf=k.zero_gf,zero_gf=err[0],low_gf=err[2],
                     unit_gf=err[4],step_error_gf=err[6]-err[4],high_gf=err[6],
                     offgrid_gf=err[5],worst_gf=max(abs(err)))))
    return rows


def roll(rows):
    groups={}
    for r in rows:groups.setdefault((r["group"],r["read"]),[]).append(r)
    for (category,view),entries in groups.items():
        values={}
        for key in ("zero_gf","unit_gf","high_gf","step_error_gf","offgrid_gf","worst_gf"):
            x=abs(np.array([r[key] for r in entries]))
            for q in (50,95,100):values[key+"_p"+str(q)]=np.percentile(x,q)
        yield rounded(dict(group=category,read=view,n=len(entries),**values))


def alignment(seed=756345):
    # At a radius of 3 mm, one degree adds 52 micrometres to one edge
    # and subtracts it from the other. Calibrate each independently.
    rows=[]
    pair=np.array([1.,1.25])
    for i in range(72):
        base=unit(i,"warm",seed)
        opposite=replace(unit(i,"warm",seed+1),spring=base.spring,warm_ratio=base.warm_ratio)
        gen=np.random.default_rng([seed,i,74])
        r=gen.uniform(.0028,.0032,2)
        for angle in (0.,.25,1.,2.):
            pitch=np.deg2rad([angle,angle*.5])
            first=estimate(base,True,True,pair,r[0]*np.sin(pitch))
            back=estimate(opposite,True,True,pair,-r[1]*np.sin(pitch))
            for label,out in (("front",first),("opposite_mean",.5*(first+back))):
                errors=out-pair
                rows.append(rounded(dict(id=i,angle_deg=angle,read=label,first_gf=out[0],
                    last_gf=out[1],step_gf=np.diff(out)[0],step_error_gf=np.diff(errors)[0],
                    worst_gf=max(abs(errors)),outside=int(any((out<0.)|(out>f.LIMIT))))))
    return rows


def main(record):
    samples=measure()
    save(EVIDENCE/"shadow_static.csv",tab(list(roll(samples))),record)
    save(EVIDENCE/"shadow_tilt.csv",tab(alignment()),record)
    save(EVIDENCE/"shadow_static.json",canonical(dict(reference=digest(Path(__file__)),
                   optics=digest(Path(f.__file__)),seed=SEED,levels=list(LEVELS))),record)
    (OUT/"shadow_static.csv").write_text(tab(samples))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
