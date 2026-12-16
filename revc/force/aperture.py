"""How small a sensing delay can the original trigger sweep identify?"""
import argparse
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,OUT
from .trigger import CLEAN,LOW,SLOWER,sample,SEED
from .clock_calibrate import (AXIS,scan,devices,fitted,permits)
from .clock_phase import ideal
from .receiver import controller
from .reference import rounded


def residual(observations,lag):
    # Repeat the original nuisance fit at a fixed candidate pole. The
    # evaluator knows the programmed delay and pulse fractions only.
    t=observations[:,0]
    duty=observations[:,5:]
    d=-np.sin(AXIS-np.arange(3)*np.pi*2./3.)
    drive=duty@d*2./3.
    ripple=[sum(z*ideal(r,lag*1.e-6,(s-.014-1./36.)*1.e-6)
                  for z,r in zip(d,width)) for s,width in zip(t,duty)]
    x=np.column_stack((np.ones(len(t)),ripple))
    fit=np.linalg.lstsq(x,drive,rcond=None)[0]
    return np.std(drive-x@fit)/np.std(drive)


def compare(d,mode,variant):
    i,lag,angle,base=d
    w=sample(d,variant)
    drift=.005
    if mode=="unheld":w.update(main_hold=0)
    if mode in ("silent","analog","smooth"):
        w.update(main_noise_A=0.,spare_noise_A=0.,adc_sd=0.)
    if mode in ("analog","smooth"):
        w.update(main_hold=0)
        drift=0.
    if mode=="smooth":
        w.update(dead=0.,skew_ns=0.,prop_ns=14.+1.e3/36.,pole_nf=.0001)
    x=scan(0.,w,controller(True),restricted=True,symmetric=True,drift=drift)
    tau,delay,error,k=fitted(x,"C")
    cost=[residual(x,a) for a in (.05,.1,.15,.2,.25,.3,.35,.4,.45,.6,.7,.85,1.)]
    need(abs(error-residual(x,tau))<1.e-8,"loss reproduction")
    # The hidden pole is diagnostic, never a sensor input in the fit.
    exact=residual(x,w["main_tau_ns"]*.001)
    return rounded(dict(sensor=variant.key,condition=mode,i=i,ns=w["main_tau_ns"],
        estimate_ns=tau*1.e3,bias_ns=tau*1.e3-w["main_tau_ns"],best_us=delay,
        accepted=int(permits(tau,delay,error,k)),minimum_ns=min(x[:,2]),
        fit_pct=error*100.,exact_pct=exact*100.,grid_min_pct=100.*min(cost),
        change_pct_points=100.*(max(cost[:5])-min(cost[:5])),
        visible_range=np.ptp(x[:,1]),
        **{"at_"+str(a):v*100. for a,v in zip((50,100,150,200,250,300,350,400,450,600,700,850,1000),cost)}),9)


def main(record):
    groups=[];data=[]
    for variant in (CLEAN,LOW,SLOWER):
        for mode in ("standard","unheld","silent","analog","smooth"):
            rows=[compare(d,mode,variant) for d in devices(12,SEED)]
            data.extend(rows)
            def v(key):return np.array([r[key] for r in rows])
            r=rounded(dict(sensor=variant.key,condition=mode,n=len(rows),
                 accepted=sum(v("accepted")),pole_ns=np.median(v("ns")),
                 estimate_ns=np.median(v("estimate_ns")),median_bias_ns=np.median(v("bias_ns")),
                 median_error_ns=np.median(abs(v("bias_ns"))),minimum_ns=min(v("minimum_ns")),
                 median_fit_pct=np.median(v("fit_pct")),
                 exact_pct=np.median(v("exact_pct")),
                 below_250_range_pct=np.median(v("change_pct_points"))),8)
            groups.append(r)
            print(variant.key,mode,r["estimate_ns"],r["median_error_ns"],r["median_fit_pct"],flush=True)
    OUT.mkdir(exist_ok=True,parents=True)
    save(EVIDENCE/"aperture.csv",tab(groups),record)
    save(EVIDENCE/"aperture_fit.csv",tab(data),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
