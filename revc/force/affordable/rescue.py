"""Post hoc checks on the late-arm slides. Do not use this draw for selection."""
import argparse
import numpy as np
from . import pairs as P, integrate as I, challenge as H
from .audit import read


def reconstitute(i):
    return [H.S.own(I.J.sample(H.LATE,d))[0].modify(law=dict(hold_delay=.80))
            for d in (2*i,2*i+1)]


def event(ps,i,**kw):
    return P.grip(ps,i,H.LATE,drop=.55,rate=240.,**kw)


def diagnostic(i):
    ps=reconstitute(i)
    y=event(ps,i)
    z=event(ps,i,shear=False)
    fine=event(ps,i,refine=4)
    j=P.EVENT
    I.check(np.array_equal(y.command[:j],z.command[:j]),"pre-event command changed")
    gap=lambda r: np.maximum(*[abs(s-s[j-1]) for s in (r.slideL,r.slideR)])
    onset=j+I.J.first(gap(y)[j:]>.000020)
    t=onset+5000
    I.check(t<len(y),"short rescue")
    row=P.health(y)
    ref=P.health(fine)
    # Independent impulse check from the external forces on the moving block.
    mass=P.bank(H.LATE)["m"][i]
    residual=mass*y.speed-np.cumsum(y.shear+y.floor-mass*9.80665)/I.J.HZ
    return [dict(pair=i,**row,no_shear_slide_mm=P.health(z)["slide_mm"],
                 no_shear_height_mm=min(z.height[j:])*1e3,
                 height_mm=min(y.height[j:])*1e3,alarm=int(y.alarm.max()),
                 impulse_Ns=float(abs(residual).max()),
                 speed_mm_s=float(abs(y.speed[t:]).max()*1000),
                 mean10_mm_s=float(abs(y.height[t+200:]-y.height[t:-200]).max()*1e5),
                 end_slip_mm=float(abs(gap(y)[t:]-gap(y)[t]).max()*1000),
                 refined_slide_mm=ref["slide_mm"],
                 refined_height_mm=min(fine.height[j:])*1e3,
                 refined_alarm=int(fine.alarm.max()))]


if __name__=="__main__":
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--record",action="store_true")
    args=cmd.parse_args()
    indices=[x["pair"] for x in read("late") if x["design"]=="guarded" and x["job"]==7 and x["moved"]]
    I.build()
    def selected(i):
        return diagnostic(indices[i])
    I.save(I.ROOT/"slides.jsonl",I.batch(selected,0,len(indices),5),args.record)
