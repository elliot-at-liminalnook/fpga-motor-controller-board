"""Matched length, reference-weight, contact and winding variations."""
import argparse
from pathlib import Path
from dataclasses import replace
import numpy as np
from . import lever_range as b,EVIDENCE,OUT,GF
from .reference import rounded
from ..held import digest,canonical
from ..baseline import save,tab

k,s,a=b.k,b.s,b.a
SEED=b.SEED
COUNT=48


def picks(i):
    for target in (.025,.05,.10):
        settings=dict(goal=target)
        for d in (1,4,8):
            yield "ordinary",d,settings
        yield "standards",8,settings|dict(weights=.1)
        yield "compact",8,settings|dict(material="D63_1500")
    for target in (.01,.005):
        yield "ordinary",8,dict(goal=target)
        yield "standards",8,dict(goal=target,weights=.1)
    yield "less_loss",8,dict(goal=.025,viscosity=.25)
    yield "single",8,dict(goal=.025)
    yield "turn",8,dict(goal=.025,gap=.00015)
    yield "late",8,dict(goal=.025)
    yield "reach",8,dict(goal=.025,reach=.00155,material="D63_1500",
               gap=p_gap(i,SEED))


def p_gap(i,seed):
    return a.fs.q.p.sample(i,seed).level


def run(i,name,d,settings,seed=SEED,steps=48):
    m,p,meta=b.model(i,d,seed=seed,**settings)
    g=settings["goal"]
    if name=="single":m=a.select(m,"edge",i,seed)
    if name=="turn":
        u=np.random.default_rng([seed,i,5975]).uniform
        m=a.incline(m,-.35,-.35+u(-.01,.01),u(.95,1.05),u(.90,1.10))
    if name=="late":
        pad=replace(m.pad,finish=-m.pad.start,begin=.690)
        m=replace(m,pad=pad)
    time=1.50 if name=="reach" else 1.25 if g==.025 and name in (
            "ordinary","standards","compact") else 1. if g<.025 else .75
    z,y,h=k.run(m,k.material(i,seed),2.,target=g,wait=time,steps=steps)
    # Pressure plate motion with respect to calibration on each side.
    # Include free travel and hold. Preserve negative readout near zero.
    end=800+round(time/a.s.FRAME)
    peak=max(np.max(y[key][:end]) for key in ("left","right"))/GF
    if m.reader=="edge":peak=max(y["left"][:end])/GF
    valid=int(peak<=p["range_gf"])
    eta=rounded(dict(wait_s=time,top_read_gf=peak,top_ok=valid,
            accepted=int(valid and z["ready"]),coil=settings.get("material","LVCM"),
            disk_motion_um=max(y["rim"])*1.e6,carrier_g=m.t.head.carrier*1000.,
            draw_mA=1000.*np.mean(abs(y["current"][end-1600:end])),
            force_shift_um=1.e6*g*GF/m.t.head.skin))
    return (z|s.fields(z,y,m)|p|eta,y,dict(response=h,**meta))


def summarize(rows):
    keys=("group","ratio","target_gf")
    for x in s.summarize(rows,keys):
        q=[v for v in rows if all(v[key]==x[key] for key in keys)]
        for key in ("accepted","top_ok","domain"):x[key]=sum(y[key] for y in q)
        yield x


def main(record):
    logs=[]
    rows=[]
    cache=OUT/"span"
    cache.mkdir(exist_ok=True,parents=True)
    for i in range(COUNT):
        for name,d,settings in picks(i):
            case=len(rows)
            x,y,h=run(i,name,d,settings)
            row=dict(case=case,device=i,group=name,ratio=d,**x)
            rows.append(row)
            logs.append(dict(case=case,**h))
            if i in (0,5,8) and settings["goal"] in (.01,.025):
                np.savez_compressed(cache/(str(case)+".npz"),**y)
        if i%3==0:print(i,len(rows),sum(z["accepted"] for z in rows),flush=True)
    save(EVIDENCE/"span.csv",tab(rows),record)
    save(EVIDENCE/"span_summary.csv",tab(list(summarize(rows))),record)
    save(EVIDENCE/"span.json",canonical(dict(study=digest(Path(__file__)),
         inputs=b.sources(),seed=SEED,trials=logs)),record)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    main(cli.parse_args().record)
