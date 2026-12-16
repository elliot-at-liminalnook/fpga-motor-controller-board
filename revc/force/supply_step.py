"""Challenge the drive during a firm hold with a rail dip and a corrupted target."""
import argparse

import numpy as np

from ..baseline import save,tab
from . import EVIDENCE,GF
from .finger import INPUT,run,FS
from .hold_dynamics import LESS,setup
from .reference import rounded

CASES={"quiet":(0.,1.,12),"rise":(0.,1.15,120),"dip":(0.,.85,120),
       "brown":(0.,.52,120),"lost":(0.,0.,120),"wrong":(11.,1.,12),
       "reverse":(-11.,1.,12),"small":(.05,1.,12)}


def change(mode,case,amount=None,bus=9.,options=None):
    chosen={"bounded":"bounded","electric":"electric",
            "same_outer":(LESS|dict(droop=0.),1.)}[mode]
    u,w,c,t,moves,plan=setup(43,4.,0.,chosen)
    i=moves[1]["at"]-1800
    frame=u[:i+1700].copy()
    inj,r,count=CASES[case]
    if amount is not None: inj=amount
    frame[i:i+count,list(INPUT).index("current")]=inj
    frame[i:i+count,list(INPUT).index("supply")]=r
    y=run(frame,w|dict(bus=bus)|(options or {}),c|dict(bus=bus,cap=7.),t)
    return i,y


def results():
    for bus in (9.,12.):
        for mode in ("bounded","same_outer","electric"):
            for name,(inj,r,count) in CASES.items():
                i,y=change(mode,name,bus=bus)
                swing=np.ptp(np.stack([y.pu,y.pv,y.pw]),axis=0)
                err=(y.actual-4.)/GF
                end=i+count
                beyond=np.flatnonzero(abs(err[end:])>.25)
                clear=0 if not len(beyond) else (1+beyond[-1]+end if beyond[-1]<len(y)-end-1 else None)
                yield rounded(dict(method=mode,bus_V=bus,case=name,inject_A=inj,
                    load_N=4.,cap_A=7.,ratio=r,duration_ms=count/FS*1000.,
                    before_gf=np.max(abs(err[i-200:i])),peak_increase_gf=max(0.,max(err[i:])),
                    peak_decrease_gf=max(0.,-min(err[i:])),
                    final_gf=np.max(abs(err[-200:])),recovery_ms=None if clear is None
                       else (clear-end)/FS*1.e3 if clear else 0.,
                    saturation=sum(swing[i:]>.839),highest_A=np.max(y.max_amp[i:]),
                    trip=y.digital[-1],contact_lost=int(min(y.least[i:])<=0.)),8)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    options=p.parse_args()
    save(EVIDENCE/"supply_step.csv",tab(list(results())),options.record)
