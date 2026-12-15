"""New contact population with a progressive spring and measurement errors.

Use a fresh deterministic ensemble. Compare the same force requests at
different combinations of initial zero error, range and downstream loss.
Each deliberately omitted physical effect stays separate from a sensor
manufacturer's tolerance. Retain every individual trial locally.
"""
import argparse
from functools import lru_cache

import numpy as np
from scipy.stats import qmc

from ..baseline import tab, save
from ..held import need
from . import EVIDENCE, GF, OUT
from .admittance import ANCHOR
from .routing import pair, summary
from .reference import rounded
from .finger import FS, run
from .unseen import stimulus, spectrum, trial, PADS, LEVELS

SEED=8920567
STAGE=dict(series=800.,knee=.00125,progressive=5700.,transfer=2.)
BASE=ANCHOR | dict(velocity_limit=.05)
MODES=("mechanics","drift","wide","bearing")


@lru_cache
def population(seed=SEED):
    return qmc.Sobol(18,seed=seed*3+5,scramble=True).random_base2(6)


def transmission(x,stage=STAGE):
    # Scale both stiffnesses and the knee independently. Use small guides
    # on each cable. Move the pressure sensor between 70% and 95% of
    # equivalent pad mass upstream of the surface.
    k=stage["series"]*(.85+.3*x[0])
    extra=stage.get("progressive",0.)
    hi=(stage["series"]+extra)*(.85+.3*x[1])
    out=dict(series=k,knee=stage.get("knee",0.)*(.9+.2*x[2]),
             progressive=hi-k if extra else 0.,transfer=stage["transfer"]*(.6+.8*x[3]))
    route=pair("small",preload=4.+2.*x[4],angle=70.+30.*x[5])
    out.update({k:v*(.7+.6*x[6]) for k,v in route.items()})
    if x[7]<.5:
        out.update(pre=.5e-6*100**x[8],hard_share=.25*x[9])
    out.update(sliding=.8+.2*x[10],stribeck=.0002*10**x[11])
    return out


def world(i,style="mechanics",seed=SEED,stage=STAGE):
    need(style in MODES,"campaign mode")
    x=population(seed)[i]
    w=trial(i,True,seed)|transmission(x,stage)
    w["tip_mass"]=w["load_mass"]*(.7+.25*x[12])
    # A single unknown offset drawn once per load history. It is not
    # independent white noise and is not treated as calibrated away.
    if style in ("drift","wide"):
        repeat,thermal=(.39,.039) if style=="drift" else (2.5,.5)
        w["gain"]=1.+.001*(2.*x[13]-1.)
        w["zero"]=GF*(repeat*(2.*x[14]-1.)+2.*thermal*(2.*x[15]-1.))
    if style=="wide":
        w.update(range_N=49.03325,signal_uV=5000.)
    if style=="bearing":
        w.update(output_dry=.004+.026*x[16],gap=40e-6*x[17])
    return w


def assessment(y,step,window=.25):
    r=summary(y)
    r["step"]=int(r["valid"] and r["step_error_gf"]<=step*.25)
    r["hold"]=int(r["valid"] and r["peak_error_gf"]<=window)
    r["both"]=int(r["hold"] and r["step"])
    r["within_one"]=int(r["valid"] and r["peak_error_gf"]<=1.)
    r["sign"]=int(r["valid"] and r["rise_gf"]>0. and r["fall_gf"]>0.)
    r["open_last"]=round(float(np.mean(y.actual[-round(FS*.045):]<=0.)),7)
    r["early_gap_gf"]=float("%.7g"%(max(abs(y.actual[:FS//8]-y.estimated[:FS//8]))/GF))
    return r


def condition(i,name,style,law=BASE,seed=SEED,**overrides):
    w=world(i,style,seed)|overrides
    return run(stimulus(name),w,law,spectrum(i,True,seed))


def summarize(rows,group="mode"):
    values=[]
    for name,task in dict.fromkeys((r[group],r["task"]) for r in rows):
        sub=[r for r in rows if r[group]==name and r["task"]==task]
        need(len(set(r["i"] for r in sub))==len(sub),"duplicated world")
        def v(k):
            return np.array([r[k] for r in sub])
        def p(k):
            return np.percentile(v(k),95.)
        held=v("hold")>0
        values.append(rounded(dict(mode=name,task=task,n=len(sub),
            invalid=int(sum(v("valid")==0)),sign=int(sum(v("sign"))),steps=int(sum(v("step"))),
            held=int(sum(held)),both=int(sum(v("both"))),within_one=int(sum(v("within_one"))),
            mean95_gf=p("level_gf"),step95_gf=p("step_error_gf"),peak95_gf=p("peak_error_gf"),
            worst_step_gf=max(v("step_error_gf")),worst_peak_gf=max(v("peak_error_gf")),
            median_hold_ms=np.median(v("settle_ms")[held]) if any(held) else None,
            max_initial_gf=max(v("overshoot_gf")),initial95_gf=p("overshoot_gf"),
            transient_gap95_gf=p("early_gap_gf"),estimate95_gf=p("estimate_gf"),
            ripple95_gf=p("ripple_gf"),max_travel_mm=max(v("travel_mm")),
            max_phase_A=max(v("current_A")),balance_uJ=max(v("energy_uJ")),
            worst_index=int(v("i")[np.argmax(v("peak_error_gf"))])),6))
    return values


def evaluate(seed=SEED):
    rows=[]
    for i in range(64):
        for style in MODES:
            for task,(_,step) in LEVELS.items():
                if task in ("fine","support") and style!="mechanics": continue
                try:
                    y=condition(i,task,style,seed=seed)
                except Exception:
                    print("Error in world",i,task,style,flush=True)
                    raise
                rows.append(dict(mode=style,task=task,i=i,pad=PADS[i%len(PADS)],
                                 **assessment(y,step)))
        if i%16==15:
            print("evaluated",len(rows),flush=True)
    return rows


def main(record=False):
    rows=evaluate()
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"campaign-all.csv").write_text(tab(rows))
    results=summarize(rows)
    save(EVIDENCE/"campaign.csv",tab(results),record)
    for r in results:
        print(*(r[k] for k in ("mode","task","invalid","steps","held","both",
                               "within_one","step95_gf","peak95_gf","worst_peak_gf","max_initial_gf")))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(ap.parse_args().record)
