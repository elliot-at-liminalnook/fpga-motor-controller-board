"""Infer the slope of a supported contact from two independent load changes."""
import argparse
from dataclasses import dataclass,replace
from functools import lru_cache

import numpy as np

from ..held import need
from ..baseline import save,tab
from . import EVIDENCE,OUT,GF
from .finger import FS,INPUT,LOOP,WORLD
from .incline import trial,measure,orientation
from .pinch import MOTION
from .reference import rounded
from .weights import exposure
from .transfer import smooth


NEW=5883155
REF=1.e-4      # metres per newton on the flat calibration article


@dataclass(frozen=True)
class Scan:
    # The fixture supports the object throughout the intended pressure
    # scan. Lower the wrist twice so the support does not have to pull.
    depth: float=64.e-6
    start: float=32.e-6
    middle: float=1.45
    rest: float=.080
    width: float=.048
    motion: float=.055
    gain: float=1.           # true vertical travel per requested travel
    droop: float=0.          # unobserved vertical change during second squeeze
    end: float=.095


def schedule(s,p):
    lo,hi=s.plan.low,s.plan.high
    need(p.depth>0. and p.start>0. and 0.<p.width<=p.rest and p.motion>0.
         and lo<p.middle<hi and p.gain>0.,"plane probe settings")
    a,b,*_=s.plan.marks()
    middle=p.middle
    # For the changing-force legs use the original smooth load curve.
    # Each row contains duration, final pressure, final vertical position.
    stages=((.105,middle,0.),(p.motion,middle,-p.start),
            (.105,hi,-p.start+p.droop),
            (p.motion,hi,-p.start-p.depth+p.droop),
            (p.end,hi,0.))
    w=round(p.rest*FS)
    pressure=[]
    z=[]
    before=0.
    f=lo
    marks=[]
    n=a
    for j,(period,load,h) in enumerate(stages):
        m=round(period*FS)
        t=(np.arange(m)+1.)/m
        if f==load: line=load+0.*t
        else: line=replace(s.plan,low=f,high=load).leg(t)
        hold=0 if j==len(stages)-1 else w
        pressure.extend([line,np.full(hold,load)])
        z.extend([before+(h-before)*smooth(t,5),np.full(hold,h)])
        before=h
        f=load
        n+=m+hold
        if hold: marks.append(n)
    vertical=np.concatenate(z)*p.gain
    target=np.concatenate(pressure)
    extra=len(target)-(b-a)
    def insert(y): return np.vstack((y[:a],np.repeat(y[a:a+1],len(target),axis=0),y[b:]))
    s.path=insert(s.path)
    s.path[a:n,list(MOTION).index("lift")]=vertical
    s.commands=tuple(insert(u) for u in s.commands)
    k=list(INPUT).index
    for name,u in zip(("left_cell","right_cell"),s.commands):
        u[a:n,0]=target
        u[:,k("temperature")],u[:,k("thermometer")]=exposure(len(u),s.meta[name])
    s.plan=replace(s.plan,rise=s.plan.rise+extra/FS)
    for m in s.moves[1:]: m["at"]+=extra
    need(s.plan.marks()[1]==n and s.plan.marks()[-1]==len(s.path),"schedule shift")
    return tuple(marks)


@dataclass(frozen=True)
class Read:
    force: np.ndarray
    side: np.ndarray
    travel: np.ndarray
    timely: bool


def read(g,s,ends,scan):
    width=round(scan.width*FS)
    z=g.block
    def sample(arr):
        return [np.mean(arr[e-width:e]) for e in ends]
    a,b=g.left,g.right
    force=np.array([sample(a.estimated),sample(b.estimated)])
    side=np.array([sample(z.side_a*s.sensors.get("orient_a",1.)),
                   sample(z.side_b*s.sensors.get("orient_b",1.))])
    travel=np.array([sample(q.encoder) for q in (a,b)])
    for v,axis in zip(travel,s.devices):
        v/=axis.law.get("kinematic",LOOP["kinematic"])
    fresh=all(np.all((z.side_age[e-width:e]>=0.) & (z.side_age[e-width:e]<=.008)) for e in ends)
    return Read(force,side,travel,bool(fresh))


def coupling(r,p):
    # At a stationary table, incremental downward wrist motions are the
    # sums of all incremental deflections in the vertical direction.
    f=np.diff(r.force,axis=1)
    s=np.diff(r.side,axis=1)
    d=f[:,1]*s[:,2]-f[:,2]*s[:,1]
    if not r.timely or np.min(abs(d))<.01 or np.min(f[:,1])<.8: return None
    # The first equation is h*df1 + v*ds1 = 0. Its partner has
    # h*df2 + v*ds2 = -depth. Use Cramer's rule for both columns.
    v=-p.depth*f[:,1]/d
    h=-v*s[:,1]/f[:,1]
    return h,v,np.max(abs(h*f[:,0]+v*s[:,0]+p.start))


@lru_cache(maxsize=96)
def flat(i,seed,p):
    # Separate calibration run on a known article. Keep the same
    # transducers but change instrument noise and initial openings.
    s=trial(i,(0.,0.),seed=seed)
    s.block["mass"]=1.
    s.sensors["seed"]+=17737
    for y,u in zip(s.devices,s.commands):
        y.world.update(pad=REF,seed=y.world.get("seed",WORLD["seed"])+58291)
        u[:,list(INPUT).index("surface")]=.00065
    spec=replace(p,droop=0.,gain=1.)
    ends=schedule(s,spec)
    return read(s.run(ends[-1]),s,ends,spec)


def identify(r,ref,p):
    obs=coupling(r,p)
    cal=coupling(ref,p)
    if obs is None or cal is None: return None
    h,v,miss=obs
    cross=h-cal[0]
    def change(a): return a[:,2]-a[:,1]
    # Common closure cancels the unknown lateral object translation.
    # Subtract the series mechanism stroke at the same two pressures.
    stroke=change(ref.travel)-change(ref.force)*REF-cal[0]*change(ref.side)
    closure=change(r.travel)-stroke
    u=np.sum(closure-h*change(r.side))/np.sum(change(r.force))
    delta=u-v
    raw=np.rad2deg(.5*np.arctan(2.*cross/np.where(abs(delta)>1.e-13,delta,1.e-13)))
    return dict(theta=raw,u=u,v=v,h=cross,observed=h,delta=delta,
                flat=cal[0],miss=miss,closure=closure)


def probe(i,angles,seed=NEW,p=Scan(),adjust=None):
    ref=flat(i,seed,p)
    s=trial(i,angles,seed=seed,adjust=adjust)
    ends=schedule(s,p)
    g=s.run(ends[-1])
    r=read(g,s,ends,p)
    model=identify(r,ref,p)
    return s,ends,g,r,model


def pick(m):
    """A provisional refusal rule for an ill-conditioned measurement."""
    if m is None: return None
    if (m["miss"]>.8e-6 or np.min(abs(m["delta"]))<55.e-6 or np.min(m["v"])<35.e-6
        or np.max(abs(m["theta"]))>6. or m["u"]<12.e-6):
        return None
    return tuple(m["theta"])


def replay(s,ends,initial,angle):
    start=ends[-1]+round(.004*FS)
    s.rule.update(normal_goal=float(angle is not None),norm_first=start)
    s.rule.update(zip(("guess_a","guess_b"),np.deg2rad((0.,0.) if angle is None else angle)))
    g=s.run()
    for a,b in zip(initial,g):
        need(np.array_equal(a,b[:len(a)]),"estimator changed earlier motion")
    return measure(s,g,s.run(omit=s.moves[1]))


def dimensions(initial,m,angles):
    z=initial.block
    out=dict(down_N=np.max(z.floor),uplift_um=1.e6*np.max(z.height),
        partial_um=1.e6*max(max(z.partial_a),max(z.partial_b)),
        slide_um=1.e6*max(max(z.slip_a),max(z.slip_b)),
        accepted=int(pick(m) is not None))
    keys=("u_um","v_a_um","v_b_um","h_a_um","h_b_um","fixture_a_um","fixture_b_um",
          "small_um","miss_um","fit_a","fit_b","worst_deg","avg_deg","sum_deg")
    if m is None: return out|dict.fromkeys(keys)
    da,db=m["theta"]-angles
    values=[m["u"],*m["v"],*m["h"],*m["flat"],np.min(abs(m["delta"])),m["miss"]]
    values=[v*1.e6 for v in values]+[*m["theta"],max(abs(da),abs(db)),
        .5*(abs(da)+abs(db)),.5*(da+db)]
    return out|dict(zip(keys,values,strict=True))


def scan(i,angles,seed=NEW,p=Scan(),adjust=None,methods=("fit",)):
    s,ends,g,r,m=probe(i,angles,seed,p,adjust)
    attrs=dimensions(g,m,angles)
    variants={"fit":pick(m),"blind":None,"known":angles}
    for label in methods:
        res=replay(s,ends,g,variants[label])
        yield rounded(res|attrs|dict(extra_s=(s.plan.rise-.15),test=label),9)


def variant(label):
    def adjust(s):
        for a,t in zip(s.devices,[1.,-1.]):
            if label=="unequal":
                a.skin["stiffness"]*=1.+t*.30
                a.world["pad"]*=1.+t*.20
            if label=="equal":
                # At the static sticking limit these two stiffnesses
                # coincide. The cross term from surface orientation vanishes.
                a.world["pad"]=1./(4600.*(.88+.12/.55))
            if label=="human": a.skin["kind"]=1.
            if label=="sphere": a.skin["kind"]=3.
        if label=="frozen": s.sensors.update(seized=1.4)
        if label=="shear": s.sensors["total_scale"]*=1.08
        if label=="sign": s.sensors["total_scale"]*=-1.
    return Scan(gain=1.03 if label=="height" else 1.,
                droop=1.e-6 if label=="droop" else 0.),adjust


def brief(rows):
    def n(k): return sum(x[k] for x in rows)
    def col(k): return [abs(x[k]) for x in rows if x[k] is not None]
    def p(k,q=95): return np.percentile(col(k),q) if col(k) else None
    valid=[r for r in rows if r["accepted"]]
    return rounded(dict(group=rows[0]["group"],policy=rows[0]["test"],seed=rows[0]["seed"],
        n=len(rows),fits=len(col("fit_a")),accepted=len(valid),supported=n("supported"),
        step=n("change"),average=n("mean_ok"),allocated=n("allocated_ok"),
        qualified=sum(v["mean_ok"] for v in valid),error95_gf=p("mean_error_gf"),
        delivered95_gf=p("change_error_gf"),angle95_deg=p("worst_deg"),taper95_deg=p("sum_deg"),
        largest_miss_um=p("miss_um",100.),height_um=p("uplift_um",100.),force_N=p("down_N",100.),
        peak_N=p("peak_N",100.),slide_um=p("slide_um",100.),extra_s=rows[0]["extra_s"]),8)


def main(record):
    table=[]
    all_rows=[]
    for group in ("taper","parallel","droop","height","shear","unequal","equal","sphere",
                  "human","frozen","sign"):
        compare=group in ("taper","parallel")
        ids=range(18) if compare else (3,4,8,9,13,14)
        methods=("fit","blind","known") if compare else ("fit",)
        p,adjust=variant(group)
        by_policy={key:[] for key in methods}
        for i in ids:
            angles=orientation(i,"parallel" if group=="parallel" else "taper")
            for row in scan(i,angles,p=p,adjust=adjust,methods=methods):
                row.update(group=group)
                by_policy[row["test"]].append(row)
        for key in methods:
            col=by_policy[key]
            t=brief(col)
            print(group,key,*(t[k] for k in ("accepted","supported","average","allocated",
                  "qualified","angle95_deg","error95_gf")),flush=True)
            table.append(t)
            all_rows+=col
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"probe_all.csv").write_text(tab(all_rows))
    save(EVIDENCE/"probe_plane.csv",tab(table),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
