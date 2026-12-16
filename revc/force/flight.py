"""Score bilateral force changes and object motion against external commands."""
import numpy as np

from ..held import need
from . import GF
from .delicate import compare,complete
from .finger import FS,balance
from .reference import rounded


def view(g,commands,pad=None):
    """Screen against the external task, before any internal redistribution."""
    a,b,z=g
    n=len(g.left)
    y=np.recarray(n,dtype=[(name,"f8") for name in (
        "actual","estimated","request","peak","least","over","digital",
        "amps","finger","carrier","x","heat","stuck")])
    y.request=commands[0][:n,0]
    need(np.array_equal(y.request,commands[1][:n,0]),"independent squeeze commands")
    if pad is not None:
        for k in y.dtype.names:
            if k!="request": y[k]=g[pad][k]
    else:
        for k in ("actual","estimated","amps","finger","carrier","x","heat","stuck"):
            y[k]=.5*(a[k]+b[k])
        for k in ("peak","over","digital"):
            y[k]=np.maximum(a[k],b[k])
        y.least=np.minimum(a.least,b.least)
    return y


def support(z,move):
    a=move["at"]
    end=a+2*move["count"]
    interval=slice(a-round(.045*FS),end)
    tail=slice(end-round(.05*FS),end)
    bottom=min(z.height[interval])
    jitter=np.ptp(z.height[tail])
    return dict(lift=int(bottom>=.018 and jitter<.0001),
         clearance_mm=bottom*1000.,tail_um=jitter*1.e6)


def witness(g,d):
    a,b,z=g
    moves=d.moves
    p=d.plan
    x=complete(a,p,moves)
    y=complete(b,p,moves)
    k=moves[0]["at"]
    rise,high,lower,_,release,_=p.marks()
    def first(arr):
        hits=np.flatnonzero(arr)
        return hits[0] if len(hits) else len(arr)
    def maxabs(x): return np.max(abs(x))
    def two(k): return max(abs(x[k]),abs(y[k]))
    def contact(side,trace):
        j=first(side)
        touch=first(trace.actual)
        return (j-touch)/FS*1000. if j<len(z) else None
    c=contact(z.land_a,a)
    e=contact(z.land_b,b)
    full=support(z,moves[1])
    valid=all(r["cycle_ok"] and r["space"] for r in [x,y]) and not z.denied[-1]
    grounded=not np.any(z.height[lower-round(.01*FS):lower])
    expect=(full["lift"] and grounded and valid and not np.any(z.height[-round(.05*FS):]))
    takeoff=first(z.height)
    v=np.diff(z.lift,prepend=0.)*FS
    held=slice(moves[0]["at"]+2*moves[0]["count"]-round(.04*FS),rise)
    def weak(k): return min(min(y[k][held]) for y in (a,b))/GF
    reach=slice(high,moves[1]["at"])
    # During platform acceleration and pickup. Task error during a
    # ramp is intentionally omitted in this metric.
    on=slice(high+round(.095*FS),moves[1]["at"])
    force=.5*(a.actual+b.actual)
    extra=force[on]-p.high
    horizontal=z.center[:release]
    jam=maxabs(z.lateral[:k])
    return rounded(d.meta|full|dict(first_gf=two("first_gf"),peak_N=two("peak_N"),
        clear=int(x["clear"] and y["clear"]),travel_mm=two("travel_mm"),
        space=int(x["space"] and y["space"]),
        contact=int(x["contact"] and y["contact"]),
        cycle=int(valid),feasible=int(expect),denied=int(z.denied[-1]),
        energy_J=a.heat[-1]+b.heat[-1],entry_speed_mm_s=jam*1000.,
        slide_mm=maxabs(horizontal)*1000.,hoist_error_gf=maxabs(extra)/GF,
        pressure_difference_gf=maxabs((a.actual-b.actual)[on])/GF,
        move_vertical_um=max(maxabs(z.bend_a),maxabs(z.bend_b))*1.e6,
        split_gf=maxabs(z.split_N)/GF,
        supported_shear_N=max(maxabs(z.shear_a),maxabs(z.shear_b)),
        impulse_Ns=np.sum((a.actual-b.actual)[:k])/FS,grounded=int(grounded),
        liftoff_mm_s=v[takeoff]*1000. if takeoff<len(z) else None,
        launch_shear_N=max(z.shear_a[reach]+z.shear_b[reach]),
        launch_slide_mm=max(maxabs(z.slip_a[reach]),maxabs(z.slip_b[reach]))*1000.,
        advance_mm_s=1000.*max(maxabs(y.planned[held]) for y in (a,b)),
        before_min_gf=weak("actual"),seen_min_gf=weak("estimated"),
        initial_ms=first(a.actual+b.actual)*1.e3/FS,
        delay_a_ms=c,delay_b_ms=e,
        premature=int((c is not None and c<0.) or (e is not None and e<0.)),
        ready_ms=first(z.joined==1.)*1000./FS if max(z.joined)>0. else None,
        vertical_nJ=maxabs(z.balance_J)*1.e9,
        cross_nJ=maxabs(z.cross_J)*1.e9,
        motor_nJ=max(maxabs(balance(a)),maxabs(balance(b)))*1.e9,
        interaction_uJ=maxabs(z.bend_J)*1.e6,
        reciprocal_nJ=maxabs(z.reciprocity_J)*1.e9 if d.meta["mode"]==2 else None),9)


def causal(scene,grip,move,summary):
    quiet=scene.run(omit=move)
    j,n=move["at"],move["count"]
    need(np.array_equal(grip.block.height[:j],quiet.block.height[:j]),"matched earlier motion")
    commands=[v[:j+2*n].copy() for v in scene.commands]
    for u in commands: u[j:j+n,0]=u[j-1,0]
    parts=[]
    for axis in (None,0,1):
        y=view(grip,scene.commands,axis)
        ref=view(quiet,commands,axis)
        parts.append(compare(y,ref,**move))
    relative=parts[0]
    sides=parts[1:]
    lifted=move["place"]!="loaded" or support(quiet.block,move)["lift"]
    return rounded(summary|relative|dict(other_lift=int(lifted),
             bilateral=int(all(s["both"] for s in sides)),
             side_step=int(all(s["step"] for s in sides)),
             side_hold=int(all(s["hold"] for s in sides)),
             worst_side_gf=max(s["absolute_gf"] for s in sides),
             worst_step_gf=max(s["causal_error_gf"] for s in sides),
             left_gf=sides[0]["adjustment_gf"],right_gf=sides[1]["adjustment_gf"]),9)


def rows(scene,all_moves=True):
    grip=scene.run()
    base=witness(grip,scene)
    return [causal(scene,grip,m,base) for m in scene.moves
            if all_moves or m["place"]=="loaded"]
