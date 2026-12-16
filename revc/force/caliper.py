"""Estimate taper from the required opening at different heights."""
import argparse
from dataclasses import dataclass,replace

import numpy as np

from ..held import need
from ..baseline import save,tab
from . import EVIDENCE,OUT,GF
from .finger import FS,INPUT
from .pinch import MOTION
from .incline import trial,orientation,measure
from . import probe_plane as plane
from .probe_plane import read,replay
from .reference import rounded
from .transfer import smooth
from .weights import exposure


NEW=5919581


@dataclass(frozen=True)
class Sweep:
    shift: float=.003
    period: float=.270
    pause: float=.11
    width: float=.050
    gain: float=1.
    press: float=GF


def schedule(s,p):
    at=s.moves[0]["at"]
    need(0.<p.width<p.pause and p.period>0. and p.shift>0. and p.gain>0.
         and p.press>=GF and p.press<.018,"caliper motion")
    w=round(p.pause*FS)
    n=round(p.period*FS)
    t=np.arange(1,n+1)/n
    z=smooth(t,5)
    stroke=np.concatenate([np.zeros(w),z,np.ones(w),1.-z,np.zeros(w)])
    count=len(stroke)
    def hold(x): return np.vstack((x[:at],np.repeat(x[at-1:at],count,axis=0),x[at:]))
    s.path=hold(s.path)
    s.path[at:at+count,list(MOTION).index("lift")]=p.gain*p.shift*stroke
    s.commands=tuple(hold(x) for x in s.commands)
    k=list(INPUT).index
    for name,u in zip(("left_cell","right_cell"),s.commands):
        u[:,k("temperature")],u[:,k("thermometer")]=exposure(len(u),s.meta[name])
        u[at:at+count,0]=p.press
    s.plan=replace(s.plan,before=s.plan.before+count/FS)
    for m in s.moves: m["at"]+=count
    need(s.plan.marks()[-1]==len(s.path),"caliper duration")
    return (at+w,at+2*w+n,at+count)


def tan_average(r,shift,trim=0.):
    # At fixed light force, actuator travel at closure is the aperture
    # change plus opposing signs of the unknown object translation.
    # A constant sensor origin cancels too.
    norm=r.travel-trim*r.force
    mid=.5*(norm[:,0]+norm[:,2])
    delta=mid-norm[:,1]
    avg=np.rad2deg(np.arctan(.5*np.sum(delta)/shift))
    return avg,delta


def stroke(i,angles,p=Sweep(),seed=NEW,adjust=None):
    s=trial(i,angles,seed=seed,adjust=adjust)
    e=schedule(s,p)
    g=s.run(e[-1])
    r=read(g,s,e,p)
    return s,e,g,r


def compatible(angle,m):
    # A common, unmeasured vertical movement during the squeeze enters
    # both shear experiments. Subtraction cancels the resulting cross
    # displacement to first order when the squeeze changes match.
    if plane.pick(m) is None: return None
    d=m["delta"]
    if abs(d.sum())<110.e-6: return None
    h=m["h"]
    t=np.deg2rad(angle)
    # h_i = .5 * (u_i - v_i) * tan(2 * theta_i).
    # Eliminate the common offset and solve around the aperture angle.
    diff=0.
    for _ in range(4):
        a,b=2.*(t+diff),2.*(t-diff)
        residual=.5*(d[0]*np.tan(a)-d[1]*np.tan(b))-(h[0]-h[1])
        slope=d[0]/np.cos(a)**2+d[1]/np.cos(b)**2
        if abs(slope)<100.e-6: return None
        diff-=residual/slope
        if abs(diff)>.16: return None
    result=np.rad2deg([t+diff,t-diff])
    if np.max(abs(result))>6.: return None
    return tuple(result)


def mixed(i,seed):
    # Novel orientations. Centre slope and change of width both vary.
    rng=np.random.default_rng(seed+675091+43*i)
    tilt,aperture=rng.uniform(-1.5,1.5,2)
    return aperture+tilt,aperture-tilt


def observe(i,angles,seed=NEW,p=Sweep(),scan=None,adjust=None):
    s=trial(i,angles,seed=seed,adjust=adjust)
    e=schedule(s,p)
    ends=e if scan is None else plane.schedule(s,scan)
    g=s.run(ends[-1])
    r=read(g,s,e,p)
    z=g.block
    window=slice(e[0],e[-1])
    def pair():
        return tuple(x.peak[window] for x in (g.left,g.right))
    raw,_=tan_average(r,p.shift)
    a,_=tan_average(r,p.shift,.006)
    # A deliberate small scan must not unload or crush a fragile part.
    # No slip permission is implied outside this model.
    up=np.sum(abs(np.diff(z.slip_a[window])))
    back=np.sum(abs(np.diff(z.slip_b[window])))
    touch=np.min([min(y.least[window]) for y in (g.left,g.right)])
    peak=max(np.max(y) for y in pair())
    cycle=bool(z.denied[-1]==0. and touch>0. and peak<=1.5*GF
        and max(z.height[window])<1.e-8)
    drift=1.e6*abs(np.sum(r.travel[:,2]-r.travel[:,0]))
    angle=.5*sum(angles)
    # Only use indicated readings to decide whether to present an estimate.
    usable=(np.min(r.force)>.5*GF and np.max(r.force)<1.5*GF
            and abs(a)<6. and drift<12.)
    aperture=(a,a) if usable else None
    data=dict(caliper_deg=a,fit_error_deg=a-angle,uncorrected_deg=raw-angle,
        return_um=drift,visit_ok=int(cycle),aperture_ok=int(usable),
        touch_gf=touch/GF,scan_peak_gf=peak/GF,abrade_mm=1.e3*max(up,back),
        drag_gf=max(max(abs(z.shear_a[window])),max(abs(z.shear_b[window])))/GF,
        rise_um=max(z.height[window])*1.e6,
        closure_um=np.sum(.5*(r.travel[:,2]+r.travel[:,0])-r.travel[:,1])*1.e6,
        extra_ms=1.e3*(e[-1]-e[0])/FS+p.pause*1.e3,
        width_mm=p.shift*1.e3,scan_scale=p.gain)
    estimates=dict(aperture=aperture,blind=None,known=angles)
    if scan is not None:
        entry=read(g,s,ends,scan)
        m=plane.identify(entry,plane.flat(i,seed,scan),scan)
        estimates["scan"]=plane.pick(m)
        estimates["both"]=compatible(a,m) if usable else None
        data["extra_ms"]+=1.e3*(s.plan.rise-.15)
    return s,ends,g,data,estimates


def cases(i,angles,seed=NEW,p=Sweep(),scan=None,adjust=None,methods=("aperture",)):
    s,ends,g,data,est=observe(i,angles,seed,p,scan,adjust)
    for label in methods:
        pair=est[label]
        chosen=pair if pair is not None else est["aperture"] if label=="both" else None
        z=replay(s,ends,g,chosen)
        x=np.array((0.,0.) if chosen is None else chosen)-angles
        yield rounded(z|data|dict(test=label,accepted=int(pair is not None),
              usable=int(z["mean_ok"] and data["visit_ok"] and chosen is not None),
              used_start=int(chosen is not None),max_deg=max(abs(x)),avg_deg=np.mean(x)),9)


def brief(rows):
    def n(k): return sum(x[k] for x in rows)
    def q(k,percent=95):
        return np.percentile([abs(x[k]) for x in rows if x[k] is not None],percent)
    x=rows[0]
    return rounded(dict(group=x["group"],test=x["test"],seed=x["seed"],n=len(rows),
        scan=n("visit_ok"),admit=n("accepted"),used=n("used_start"),supported=n("supported"),
        step=n("change"),both=n("raw_ok"),average=n("mean_ok"),credit=n("usable"),
        theta95_deg=q("max_deg"),taper95_deg=q("avg_deg"),caliper95_deg=q("fit_error_deg"),
        raw95_deg=q("uncorrected_deg"),squeeze95_gf=q("mean_error_gf"),
        change95_gf=q("change_error_gf"),highest_early_um=q("rise_um",100),
        touch_gf=min(r["touch_gf"] for r in rows),scan_peak_gf=q("scan_peak_gf",100),
        drag_gf=q("drag_gf",100),abrasion_mm=q("abrade_mm",100),
        return_um=q("return_um",100),extra_ms=x["extra_ms"]),8)


def experiment(record):
    output=[]
    cases_all=[]
    for label in ("taper","parallel","mixed","short","height","joint","droop","equal","human"):
        ids=range(18)
        sweep=Sweep()
        press=None
        adjust=None
        methods=("aperture",)
        if label=="mixed": methods+=("blind","known")
        if label=="short": sweep=Sweep(shift=.001,period=.12,pause=.075)
        if label=="height": sweep=Sweep(gain=1.03)
        if label in ("joint","droop","equal","human"):
            press,adjust=plane.variant(label)
            methods=("both","scan","aperture","known") if label!="joint" else (
                    "both","scan","aperture","known","blind")
            if label!="joint": ids=(3,4,8,9,13,14)
        groups={k:[] for k in methods}
        for i in ids:
            angles=orientation(i,label) if label in ("taper","parallel") else mixed(i,NEW)
            for r in cases(i,angles,NEW,sweep,press,adjust,methods):
                r.update(group=label)
                groups[r["test"]].append(r)
        for name,col in groups.items():
            a=brief(col)
            print(label,name,*(a[k] for k in ("scan","admit","used","supported","step",
                  "average","squeeze95_gf","caliper95_deg")),flush=True)
            output.append(a)
            cases_all+=col
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"caliper_all.csv").write_text(tab(cases_all))
    save(EVIDENCE/"caliper.csv",tab(output),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    experiment(p.parse_args().record)
