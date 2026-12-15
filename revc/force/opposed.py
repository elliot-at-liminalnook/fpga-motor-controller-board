"""Test drift and small force control with two fingers on one free block."""
import argparse
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,OUT,GF
from .finger import FS,DT,schedule
from .pickup import assembly,example,TRAIN
from .pinch import path,simulate
from .persistence import windows
from .reference import rounded
from .transfer import smooth,time

COORDINATED=dict(common=1.,center=200.,viscosity=5.)
MODES={"separate":{},"shared":dict(common=1.),"center":dict(center=200.,viscosity=5.),
       "both":COORDINATED}
SEED=745793
WAIT=.38
SPAN=.18


def trial(item,goal,mode,side=0.,left=None,right=None,law=None,surfaces=(0.,0.)):
    duration=len(goal)*DT
    axes=[]
    commands=[]
    for i,mods,boundary in zip(item.pair,(left,right),surfaces,strict=True):
        f=assembly(i,item.seed)
        axes.append(f._replace(world=f.world|(mods or {}),law=f.law|(law or {})))
        commands.append(schedule(duration,target=goal,surface=boundary))
    v=path(duration,mu_a=0.,mu_b=0.,side=side)
    return simulate(*axes,v,dict(mass=item.mass,translation=1.),commands,mode)


def settled(goal,side,c,ga=1.,gb=1.,za=0.,zb=0.):
    """DC solution for two force cells and a side load in equilibrium.

    Positive side load increases the right pad reaction. Positive bias
    reduces left and increases right request. Return true mean force,
    bias and indicated half-difference in motor positions. The latter
    requires a nonsaturated proportional correction.
    """
    mean=(2.*goal-za-zb+.5*side*(ga-gb))/(ga+gb)
    bias=gb*(mean+side*.5)+zb-goal
    offset=bias/c["center"] if c.get("center") else None
    return mean,bias,offset


def record(g):
    a,b,o=g
    tail=slice(-round(.25*FS),None)
    def avg(y):
        return np.mean(y[tail])
    return dict(travel_mm=max(np.max(abs(z)) for q in (a,b) for z in (q.x,q.finger))*1.e3,
        settled_mm=o.center[round(.35*FS)-1]*1.e3,final_mm=o.center[-1]*1.e3,
        drift_mm=(o.center[-1]-o.center[round(.35*FS)-1])*1.e3,
        speed_mm_s=avg(o.lateral)*1.e3,peak_mm_s=max(abs(o.lateral))*1.e3,
        inferred_um=avg(o.separation)*1.e6,split_mN=avg(o.split_N)*1.e3,
        delivered_N=avg(.5*(a.actual+b.actual)),difference_mN=avg(b.actual-a.actual)*1.e3,
        peak_N=max(max(a.peak),max(b.peak)),noise_gf=np.std((a.actual+b.actual)[tail])/(2.*GF),
        unclosed_uJ=max(abs(o.cross_J))*1.e6)


def problem():
    e=example(15,TRAIN)
    t=time(2.5)
    target=.02+(4.-.02)*smooth(t/.12)
    equal=dict(pad=.00005,power=1.)
    for name,changes,side in (("unequal",{},0.),("matched",equal,0.),
                      ("scale",dict(gain=1.002),0.),("push",dict(zero=.0007),.03)):
        for case,c in MODES.items():
            use=trial(e,target,c,side*(t>=.5),changes,equal if name=="matched" else {})
            mean,bias,x=settled(4.,side,c,ga=changes.get("gain",1.),za=changes.get("zero",0.))
            r=record(use)
            yield rounded(dict(test=name,mode=case,analytic_mean=mean,analytic_split_mN=bias*1000.,
                         analytic_position_um=x*1.e6 if x is not None else None,**r),8)


def pulse(case,item,mode,load,side=0.,scale=1.,zero=0.,step=1.,ext=None,law=None):
    t=time(WAIT+2.*SPAN)
    target=.02+(load-.02)*smooth(t/.12)
    sweep=((t>=WAIT)&(t<WAIT+SPAN))*GF*step
    def run(p):
        return trial(item,target+p,mode,side*(t>=.16),
                     dict(gain=scale,zero=zero)|(ext or {}),ext,law=law)
    a,b,x=run(sweep)
    u,v,y=run(0.)
    k=round(WAIT*FS)
    need(np.array_equal(x[:k],y[:k]),"changed pre-step motion")
    wa,wb,wu,wv=(windows(q,WAIT,SPAN) for q in (a,b,u,v))
    avg=(wa+wb)*.5
    blank=(wu+wv)*.5
    delta=avg-blank
    move=lambda z:np.max(np.abs(z[1]-z[[0,2]]-step))
    goal=load/GF+np.array([0.,step,0.])
    end=round(.045*FS)
    keep=np.r_[k-end:k,k+round(SPAN*FS)-end:k+round(SPAN*FS),len(a)-end:len(a)]
    stable=(a.actual+b.actual)[keep]*.5/GF
    desired=np.repeat(goal,end)
    predicted,_,_=settled(load,side,mode,ga=scale,za=zero)
    travel=max(np.max(abs(i)) for q in (a,b,u,v) for i in (q.x,q.finger))
    return rounded(dict(case=case,preload_N=load,increment_gf=step,side_N=side,
            one_gain=scale,one_zero_mN=zero*1.e3,mean_abs_gf=max(abs(avg-goal)),
            dc_expected_gf=(predicted-load)/GF,measured_step_gf=avg[1]-avg[0],
            up_gf=delta[1],down_gf=delta[1]-delta[2],remnant_gf=delta[2],
            blank_gf=blank[1]-blank[0],change_error_gf=move(avg),
            attributable_gf=move(delta),worst_pad_gf=max(move(wa),move(wb)),
            rms_gf=np.sqrt(np.mean((stable-desired)**2)),
            object_mm=x.center[-1]*1.e3,late_move_um=(x.center[-1]-x.center[k])*1.e6,
            blank_move_um=(y.center[-1]-y.center[k])*1.e6,
            induced_um=np.max(abs(x.center-y.center))*1.e6,
            max_travel_mm=travel*1.e3,withdrawn=int(max(a.digital[-1],b.digital[-1],
                u.digital[-1],v.digital[-1],a.over[-1],u.over[-1],b.over[-1],v.over[-1])),
            separated=int(min(min(a.actual[keep]),min(b.actual[keep]))<=0.)),8)


def groups(n=24):
    for condition,goal,side,scale,z in (("level",4.,0.,1.,0.),
               ("bias",4.,0.,1.002,0.),("side",4.,.03,1.,.0007),
               ("small",.12,.006,1.,.0007)):
        for mode in ("separate","both"):
            group=[]
            for j in range(n):
                item=example(j,SEED)
                row=pulse(j,item,MODES[mode],goal,side,scale,z)
                group.append(dict(test=condition,mode=mode,**row))
            yield group


def summary(rows):
    def x(k):
        return np.abs(np.array([r[k] for r in rows]))
    return rounded(dict(test=rows[0]["test"],mode=rows[0]["mode"],n=len(rows),
             drift_um=np.median(x("blank_move_um")),worst_um=max(x("blank_move_um")),
             command_um=np.median(x("induced_um")),drift_over_100=int(sum(x("blank_move_um")>100.)),
             travel_exceeded=int(sum(x("max_travel_mm")>8.)),max_mm=max(x("max_travel_mm")),
             change_p90_gf=np.quantile(x("change_error_gf"),.9),
             causal_p90_gf=np.quantile(x("attributable_gf"),.9),
             worse_pad_p90_gf=np.quantile(x("worst_pad_gf"),.9),
             abs_p90_gf=np.quantile(x("mean_abs_gf"),.9),
             rms_p90_gf=np.quantile(x("rms_gf"),.9),
             joint_step_fail=int(sum(x("change_error_gf")>.25)),
             pad_step_fail=int(sum(x("worst_pad_gf")>.25)),
             separated=int(sum(x("separated"))),stop=int(sum(x("withdrawn")))),8)


def main(record=False):
    failures=list(problem())
    OUT.mkdir(parents=True,exist_ok=True)
    save(EVIDENCE/"pair_drift.csv",tab(failures),record)
    detail=[]
    rows=[]
    for group in groups():
        detail.extend(group)
        rows.append(summary(group))
        print(tab(rows[-1:]).splitlines()[-1],flush=True)
    (OUT/"pair-pulses.csv").write_text(tab(detail))
    save(EVIDENCE/"pair_pulses.csv",tab(rows),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(**vars(ap.parse_args()))
