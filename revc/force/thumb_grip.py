"""Cross-compile the pulse-carry loop and compare entire pressure histories."""
import argparse
import numpy as np

from ..held import need,canonical
from ..baseline import save,tab
from . import EVIDENCE
from . import clock_steps,take_precision,thumb
from .reference import rounded


def single(i,load,mode):
    trace,r,m=clock_steps.specimen(i,load,mode)
    return (trace,),dict(experiment=mode,i=i,load_N=load,up_gf=r[1]["adjustment_gf"],
        peak_N=r[0]["peak_N"],worst_gf=r[1]["absolute_gf"],valid=r[1]["both"],
        clearance_mm=None,settled_ms=r[1]["settled_ms"])


def dual(level):
    i=4
    seed=take_precision.FRESH
    rng=np.random.default_rng(seed)
    k=float(np.exp(rng.uniform(np.log(1000.),np.log(5400.))))
    t=rng.uniform(.9,1.1)
    s,ka,g=take_precision.equip(i,k,take_precision.DRIFT,seed,.5,t)
    r=take_precision.trial(s,g,level,take_precision.GLIDE)
    # The motor arithmetic is checked for *each* call, including
    # the pressure move omitted from the paired second lift.
    return tuple(g),dict(experiment="weight",i=i,load_N=level,up_gf=r["average_gf"],
        peak_N=r["peak_N"],worst_gf=r["true_error_gf"],valid=r["full_mean"],
        clearance_mm=r["minimum_mm"],settled_ms=r["settled_ms"])


def paired(runner,fn,*args):
    from .finger import select,native_library
    from .probe_plane import flat
    flat.cache_clear()
    with select(native_library()):
        before,a=fn(*args)
    flat.cache_clear()
    start=len(runner.history)
    after,b=fn(*args)
    calls=runner.history[start:]
    need(len(calls)>0 and len(before)==len(after) and
         all(np.array_equal(v,w) for v,w in zip(before,after)) and a==b,
         "emulated and host pressure comparison")
    peak=max(r["peak_instructions"] for r in calls)
    return rounded(b|dict(runs=len(calls),axes=max(r["axes"] for r in calls),
         updates=sum(r["frames"] for r in calls),longest=peak,
         native_disagreements=0),9)


def main(record):
    with thumb.emulated() as (r,build):
        rows=[]
        for fn,args in ((single,(5,4.,"mean")),(single,(1,4.,"edges")),
                        (single,(0,10.5,"edges")),(dual,(4.5,))):
            row=paired(r,fn,*args)
            rows.append(row)
            print(row,flush=True)
        info=dict(program=build["code"],compiler=build["compile"],packages=build["packages"],
                  host=build["host"],tools=build["tools"],calls=r.history)
        save(EVIDENCE/"thumb_grip.csv",tab(rows),record)
        save(EVIDENCE/"thumb_grip.json",canonical(info|dict(calls=r.original)),False)
        save(EVIDENCE/"thumb_receiver.json",canonical(info|dict(calls=r.receiver)),False)
        save(EVIDENCE/"thumb_alignment.json",canonical(info),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
