"""Repeat extreme stationary pressure errors with individual switching events."""
import argparse
import csv
import numpy as np

from ..baseline import tab,save
from ..held import need
from . import GF,EVIDENCE,OUT
from .finger import FS
from .grip_panel import physical
from .reference import rounded
from .strength import designs,describe,replay


def stationary(y,w,q):
    _,b,c,_,_,_=q["plan"].marks()
    # Infer position ripple at the load independently from compression
    # of the linear contact and compare with electrical power.
    span=slice(c-900,c)
    need(FS==20000 and c-b>900,"check clock")
    torque_axis=y.q[span]
    heat=1.5*w["r"]*np.mean(torque_axis**2)
    rfq=y.actual[span]/GF
    ff=np.fft.rfftfreq(900,1./FS)
    p=abs(np.fft.rfft(rfq-np.mean(rfq)))
    peak=1+np.argmax(p[1:])
    return dict(q_lower_bound_W=heat,q_mean_A=np.mean(torque_axis),
       high_rms_gf=np.sqrt(np.mean((rfq-q["plan"].high/GF)**2)),
       mean_error_gf=np.mean(rfq)-q["plan"].high/GF,
       tone_Hz=ff[peak],tone_gf=p[peak]*2./len(rfq),
       speed_mm_s=np.max(abs(y.v[span]))*1000.,
       range_um=np.ptp(y.finger[span])*1.e6,
       travel_from_spring_um=np.ptp(y.actual[span])*w["pad"]*1.e6,
       current_swing_A=np.ptp(torque_axis),stuck=np.mean(y.stuck[span]),
       sensor_gf=np.mean(y.estimated[span]-y.actual[span])/GF,
       max_pp_A=max(y.current_pp),near_samples=int(y.close_samples.sum()))


def checks():
    # Use original cases. Preserve the armature, gap and noise streams
    # when changing the solver and sampling phase.
    with (OUT/"strong_individual.csv").open() as f: data=list(csv.DictReader(f))
    for t in designs():
        if t.name not in ("early10","strong4","strong10","strong20","large31"): continue
        group=[a for a in data if a["name"]==t.name]
        need(sorted(int(a["i"]) for a in group)==list(range(24)),"strength panel")
        r=max(group,key=lambda a:float(a["high_error_gf"]))
        i=int(r["i"])
        for label,options in (("first",{}),("tight",dict(refine=4.)),
            ("switched",dict(refine=4.,switched=1.,sample_phase=0.,pole_nf=.8)),
            ("quiet",dict(bits=18,sigma_deg=.003,refine=4.)),
            ("smooth",dict(magnet=0.,ripple=0.,refine=4.))):
            q=physical(t.design(),**options)
            if label=="smooth": q["law"]["cog"]=0.
            y,w=replay(i,q,refine=int(options.get("refine",1)))
            m=describe(i,y,w,q)
            if label=="first":
                for key in ("first_gf","max_N","travel_mm","high_error_gf","held_W","accepted_force"):
                    need(abs(float(r[key])-m[key])<1.e-7,"changed case "+key)
            extra=stationary(y,w,q)
            need(extra["q_lower_bound_W"]<=m["held_W"]+1.e-6,"winding power")
            yield rounded(dict(name=t.name,i=i,label=label,
                **{k:m[k] for k in ("refine","high_error_gf","held_W","up_error_gf",
                      "down_error_gf","max_N","travel_mm","accepted_force","completed","balance_uJ")},
                **extra),8)
        print(t.name,i,flush=True)


def main(record=False):
    save(EVIDENCE/"strong_check.csv",tab(list(checks())),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
