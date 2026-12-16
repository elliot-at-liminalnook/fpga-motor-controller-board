"""Spend more of the same descent on the last few grams."""
import argparse
import numpy as np
from ..held import need
from ..baseline import save,tab
from . import GF,EVIDENCE
from .pressure_lap import FIRM,STRONG,FS,replay,inspect,rounded
from .finger import balance

FRESH=87209615


def decay(order=4,shape=.45):
    """Use the cumulative beta(order,2) ramp in fractional force space."""
    def change(rig,leg):
        x=rig[0]
        f=leg[1]
        a,b,j,k,e,n=f.marks()
        v=np.arange(k-j,0,-1)/(k-j)
        w=v**order*(order+1.-order*v)
        # Preserve the exact first value so no impulse can enter from roundoff.
        curve=(w*f.high**shape+(1.-w)*f.low**shape)**(1./shape)
        need(np.all(np.diff(curve)<0.) and min(curve)>=f.low,"monotone return")
        x[j:k,0]=curve
        x[j,0]=f.high
    return change


def check(i,t,method,order=4,seed=FRESH,refine=1):
    y,leg,parts=replay(i,t,method,seed=seed,adapt=decay(order) if order!=2 else None,refine=refine)
    d=inspect(y,parts)
    a,b,j,k,e,n=leg[1].marks()
    # Stop before the final positive pulse.
    stop=leg[0][2]["at"]
    delta=(y.actual[j:k]-y.request[j:k])/GF
    off=np.flatnonzero(abs(y.actual[k:stop]-GF)>.25*GF)
    late=max(y.peak[k:stop])/GF
    pressure=y.actual[k]/GF
    before=min(y.least[j:stop])/GF
    valid=not(max(y.digital) or max(y.over) or max(y.fine_block) or max(y.acc_clip))
    # The sensor must have returned from a stronger grip in the
    # preceding samples. There is no reset of the estimator.
    return rounded(dict(seed=seed,i=i,N=t.baseline,mode=method,order=order,refine=refine,
        duration_ms=(k-j)*1000./FS,peak_gf=late,arrival_gf=pressure,minimum_gf=before,
        largest_gf=max(abs(delta)),error_gf=max(abs(y.actual[k:stop]-GF))/GF,
        stable_ms=1000.*(int(off[-1]+1) if len(off) else 0)/FS,
        estimate_gf=y.estimated[k]/GF,velocity_mm_s=max(abs(y.v[j:k]))*1.e3,
        amps=max(y.max_amp[j:k]),tilt_deg=d["tilt_deg"],
        reach_mm=1000.*max(abs(y.x)),travel=int(max(abs(y.x))<=.008),
        inside=d["small"],valid=int(valid),touch=int(before>0.),
        clear=int(not np.any(y.peak[n-FS//20:])),
        after_gf=max(y.peak[k:e])/GF,ok=int(before>0. and d["small"] and valid and not len(off)),
        error_nJ=max(abs(balance(y)))*1.e9),8)


def summary(d):
    def v(k):return [r[k] for r in d]
    return rounded({k:d[0][k] for k in ("seed","N","mode","order","refine","duration_ms")}|
        dict(n=len(d),**{k:sum(v(k)) for k in ("ok","touch","travel","inside","valid","clear")},
            error_gf=max(v("error_gf")),early_gf=min(v("arrival_gf")),peak_gf=max(v("peak_gf")),
            arrival95_gf=np.percentile(v("arrival_gf"),95),minimum_gf=min(v("minimum_gf")),
            stable_ms=max(v("stable_ms")),velocity_mm_s=max(v("velocity_mm_s")),
            amps=max(v("amps")),largest_gf=max(v("largest_gf")),
            after_gf=max(v("after_gf")),error_nJ=max(v("error_nJ"))),8)


def main(record):
    rows=[]
    out=[]
    for t in (FIRM,STRONG):
        for method in ("main","both"):
            for m in (2,4):
                d=[check(i,t,method,m) for i in range(18)]
                s=summary(d)
                print(*(s[k] for k in ("N","mode","order","ok","touch","peak_gf","stable_ms",
                             "velocity_mm_s","largest_gf")),flush=True)
                need(s["error_nJ"]<2.,"release work")
                rows+=d
                out.append(s)
    save(EVIDENCE/"ease.csv",tab(out),record)
    save(EVIDENCE/"ease_cases.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
