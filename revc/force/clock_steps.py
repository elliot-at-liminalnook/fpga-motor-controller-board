"""A/B force pulses with executed current loops and resolved switching."""
import argparse
from contextlib import nullcontext
import numpy as np

from ..held import need
from ..baseline import save,tab
from . import EVIDENCE,OUT,GF
from . import delicate,clocked
from .finger import FS,balance
from .reference import rounded
from .profiles import STAGES,setup

SEED=9625158
BOTH=dict(dead=2./36.e6)
EDGES=BOTH|dict(switched=1.,pole_nf=.8,sample_phase=0.)
TRIALS={"mean":BOTH,"edges":EDGES,"offset":EDGES|dict(common_A=.005),
        "middle":EDGES|dict(sample_phase=.5)}


def specimen(i,load,mode,seed=SEED,extra=None,config=None,refine=1):
    def stimulus(w,*_):
        w.update(TRIALS[mode])
        if extra:w.update(extra)
    q=setup(load,STAGES["shield"])
    if config:q["law"]=q["law"]|config
    y,rows=delicate.replay(i,q,seed,"range" if load==4. else "fixtures",inputs=stimulus,refine=refine)
    # At constant target force, compare the reported and integrated
    # torque-producing current. These differ in timing and in angle.
    select=y.request==load
    ix=np.flatnonzero(select)
    keep=ix[np.diff(np.r_[-2,ix])==1]
    # Last 45 ms before the small step, and following the return.
    where=np.split(ix,np.flatnonzero(np.diff(ix)!=1)+1)
    need(len(where)==2 and len(keep)>2*FS*.045,"pressure holds")
    take=np.r_[where[0][-900:],where[1][-900:]]
    diff=y.q_adc[take]-y.q[take]
    peak=max(y.current_pp)
    e=rounded(dict(current_mA=1.e3*np.mean(y.q[take]),
        q_bias_mA=1.e3*np.mean(diff),q_rmse_mA=1.e3*np.sqrt(np.mean(diff**2)),
        max_current_A=max(y.max_amp),q_peak_pp_mA=1.e3*peak,
        close_pct=100.*np.mean(y.close_samples)/6.,
        closest_ns=min(y.edge_margin_ns) if mode!="mean" else None,
        energy_uJ=max(abs(balance(y)))*1.e6,heat_J=y.heat[-1]),8)
    return y,rows,e


def experiments(n=12):
    for load in (4.,10.5):
        for mode in TRIALS:
            for controller,engine in (("C",nullcontext()),("RTL",clocked.rtl())):
                with engine:
                    key=controller+"_"+mode
                    for i in range(n):
                        y,rows,energy=specimen(i,load,mode)
                        extra=dict(name=key,engine=controller,model=mode)
                        yield [extra|v for v in rows],extra|dict(i=i,load_N=load,seed=SEED)|energy
                        del y


def same(left,right):
    need(len(left)==len(right)==3 and all(a["place"]==b["place"] and a["material"]==b["material"]
         and a["i"]==b["i"] and a["seed"]==b["seed"] and a["load_N"]==b["load_N"]
         for a,b in zip(left,right)),"compared different tasks")
    return [rounded(dict(phase=a["place"],i=a["i"],load_N=a["load_N"],base=a["name"],
        candidate=b["name"],C_step=a["step"],test_step=b["step"],
        C_hold=a["both"],test_hold=b["both"],
        difference_gf=b["adjustment_gf"]-a["adjustment_gf"],
        base_error_gf=a["absolute_gf"],candidate_error_gf=b["absolute_gf"],
        hold_delta_gf=b["absolute_gf"]-a["absolute_gf"],
        settle_delta_ms=b["settled_ms"]-a["settled_ms"]),8) for a,b in zip(left,right)]


def scores(data):
    groups={}
    for v in data:
        k=v[0]
        groups.setdefault((k["load_N"],k["name"]),[]).extend(v)
    for rows in groups.values():
        yield from delicate.totals(rows)


def main(record):
    data=[]
    power=[]
    OUT.mkdir(parents=True,exist_ok=True)
    for rows,e in experiments():
        data.append(rows)
        power.append(e)
        print(e["name"],e["load_N"],e["i"],e["q_bias_mA"],*(x["absolute_gf"] for x in rows),
              *(x["both"] for x in rows),flush=True)
    pairs={(a["load_N"],a["model"],a["engine"],a["i"]):v for v in data for a in v[:1]}
    cmp=[]
    for (load,mode,ctrl,i),rows in pairs.items():
        if ctrl=="RTL":cmp.extend(same(pairs[load,mode,"C",i],rows))
    save(EVIDENCE/"clock_steps.csv",tab(list(scores(data))),record)
    save(EVIDENCE/"clock_currents.csv",tab(power),record)
    save(EVIDENCE/"clock_delta.csv",tab(cmp),record)
    (OUT/"clock_individual.csv").write_text(tab([x for v in data for x in v]))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
