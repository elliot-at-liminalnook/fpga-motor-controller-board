"""Check equilibrium limits against the matched lift, then reorient before a repeat."""
from dataclasses import dataclass
from pathlib import Path
import argparse
import numpy as np
from . import GF,EVIDENCE,caliper as c,distribution as b,probe_plane as plane
from . import take_precision as p,take_weight as w,finger
from .incline import mechanical
from ..held import need,canonical,digest,data_hash
from ..baseline import tab,save
from .reference import rounded

FS=20000
FRESH=7751921
PITCH=3.175e-6


@dataclass(frozen=True)
class Article:
    i:int
    stiffness:float
    shape:float
    mu:float
    level:float
    seed:int

    @property
    def angles(self):
        return np.array(c.mixed(self.i,self.seed))


def panel(seed=p.FRESH):
    rng=np.random.default_rng(seed)
    for ix in range(12):
        k=float(np.exp(rng.uniform(np.log(1000.),np.log(5400.))))
        r=rng.uniform(.90,1.10)
        for mu,level in (((.55,4.),(.50,4.),(.50,4.5),(.50,5.)) if seed==p.FRESH else ((.5,4.5),)):
            yield Article(5*ix+4,k,r,mu,level,seed)


def prepare(part,angles):
    # Match take_weight.equip except for a specified orientation of the
    # workpiece presented to the fixture at the start of a new visit.
    def configure(s):
        p.DRIFT.meter.install(s)
        for a,factor in zip(s.devices,(part.shape,1./part.shape),strict=True):
            a.skin.update(stiffness=part.stiffness*factor)
        for key in ("mu_a","mu_b"):s.path[:,list(w.MOTION).index(key)]=part.mu
    cal=plane.Scan()
    s,ends,g,info,fits=c.observe(part.i,tuple(angles),part.seed,scan=cal,adjust=configure)
    guess=fits["both"] or fits["aperture"]
    if guess:
        s.rule.update(normal_goal=1.,norm_first=ends[-1]+80)
        s.rule.update(zip(("guess_a","guess_b"),np.deg2rad(guess)))
    s.rule.update(place_velocity_tau=p.DRIFT.velocity,place_check_tau=p.DRIFT.evidence,
                  place_ratio=p.DRIFT.gain)
    need(s.block["mass"]==.36 and s.block.get("viscous",0.)==0. and
         all(not np.any(s.path[:,list(w.MOTION).index(k)]) for k in ("down","side")),
         "external load would change the equilibrium")
    return s,g,info,fits


def relative_angle(data,centers,distance):
    # Two motor readings plus a third reader on the translating guide.
    # Cancel rigid translation separately on the two fingers.
    need(len(centers)==3 and np.all(np.isfinite(centers)) and distance>0.,"lateral observations")
    mid=.5*(centers[0]+centers[2])-centers[1]
    _,delta=c.tan_average(data,distance,.006)
    angles=np.rad2deg(np.arctan((delta-np.array([mid,-mid]))/distance))
    return .5*(angles[0]-angles[1])


def measure(s,g,part,scale=PITCH,miss=0):
    scan=c.Sweep()
    end=s.moves[0]["at"]
    marks=end-np.arange(2,-1,-1)*round(FS*(scan.period+scan.pause))
    data=plane.read(g,s,marks,scan)
    # One independent 2 kHz position reader. A 0.2 ms delivery delay,
    # fixed pitch error and phase, slow curvature and uncorrelated jitter.
    rng=np.random.default_rng([part.i,part.seed,7091])
    gain=rng.uniform(.996,1.004)
    phase=rng.uniform(-.5,.5)*scale
    warp=rng.uniform(-1.5e-6,1.5e-6)
    readings=[]
    for k,t in enumerate(marks):
        pos=g.block.center[t-round(scan.width*FS)-4:t-4:10]
        # Common movement over a scan cancels if it is linear in time.
        sensed=pos*gain+phase+(warp if k==1 else 0.)+rng.normal(0.,.25e-6,len(pos))
        count=np.rint(sensed/scale)
        if k==1:count+=miss
        readings.append(float(np.mean(count))*scale)
    return relative_angle(data,readings,scan.shift)


def adjustment(estimate,stage_error):
    # A proposed re-fixturing allowance. The controller never receives
    # the actual angles. The estimate is rounded before applying placement error.
    need(np.isfinite(estimate) and abs(stage_error)<=.1,"placement condition")
    return np.clip(.01*round(float(estimate)*100),-2.,2.)+stage_error


def frames(d):
    m=d.moves[1]
    return m["at"],m["count"]


def balance(d,y,part):
    # Since the set of admissible forces is convex, the average forces
    # also belong to the two friction cones. No assumption of zero
    # acceleration or zero movement during a judging window is needed.
    z=y.block
    mass=d.block["mass"]
    a,beta=np.rad2deg((d.block["tilt_a"],d.block["tilt_b"]))
    j,n=frames(d)
    lower=[]
    gap=[]
    for k in (j,j+n,j+2*n):
        span=900
        end=slice(k-span,k)
        def speed(signal):
            return (signal[k-1]-signal[k-span-1])*FS/span
        vx=mass*speed(z.lateral)
        vy=mass*(9.80665+speed(z.speed))-np.mean(z.floor[end])
        level=d.commands[0][k-1,0]
        need(np.all(d.commands[0][end,0]==level),"nonconstant window")
        bound=b.smallest((a,beta),part.mu,level,vy,vx)
        need(bound is not None,"unbalanced interval")
        # Validate the inverse transformation at the measured mean, separate
        # from the minimax solution. Check the sum of support reactions.
        left=np.mean(z.shear_a[end])
        right=np.mean(z.shear_b[end])
        x=np.mean(z.horizontal_b[end])
        normals=np.array([np.mean(axis.actual[end]) for axis in y[:2]])
        rx=np.array([x+vx,x])
        ry=np.array([left,right])
        ang=np.deg2rad([a,beta])
        back=rx*np.cos(ang)+ry*np.sin(ang)
        tang=ry*np.cos(ang)-rx*np.sin(ang)
        residual=max(abs(left+right-vy),max(abs(normals-back)))
        need(residual<1.e-8 and np.all(abs(tang)<=part.mu*normals+1.e-9),
             "mean grip outside reconstructed support cone")
        need(bound["floor"]<=max(abs(normals-level))+1.e-9,"invalid lower bound")
        lower.append(bound["floor"]/GF)
        gap.append(residual)
    return max(0.,max(lower)),max(gap)


def assess(part,scene,prefix):
    law=p.SHORT if part.level==5. else p.GLIDE
    d=p.shift(p.permission(scene,part.level),law)
    j,n=frames(d)
    w=d.run(j+2*n)
    ref=d.run(omit=d.moves[1])
    for a,b,earlier in zip(w,ref,prefix,strict=True):
        need(np.array_equal(a[:j],b[:j]) and np.array_equal(a[:len(earlier)],earlier),
             "earlier command changed")
    mechanical(d,w)
    minimum,error=balance(d,w,part)
    commands=[u[:j+2*n].copy() for u in d.commands]
    for u in commands:u[j:j+n,0]=u[j-1,0]
    a,b=p.readings(d,w)
    choices=[]
    for side,sensed in zip((0,1,None),(a,b,.5*(a+b)),strict=True):
        view=p.view(w,d.commands,side)
        view.estimated=sensed
        choices.append(p.compare(view,p.view(ref,commands,side),**d.moves[1]))
    l,r,avg=choices
    start=d.plan.marks()[1]+1900
    slip=max(max(abs(x[start:]-x[start-1])) for y in (w,ref)
          for x in (y.block.slip_a,y.block.slip_b))
    travel=max(max(abs(v[k])) for y in (w,ref) for v in y[:2] for k in ("x","carrier","finger"))
    held=all(p.support(y.block,d.moves[1])["lift"] for y in (w,ref)) and (
                  slip<.0001 and travel<=.008 and not w.block.denied[-1])
    aa=max(l["absolute_gf"],r["absolute_gf"])
    need(aa+1.e-6>=minimum,"lower bound violated")
    return dict(held=int(held),step=int(l["step"] and r["step"]),
        full_both=int(held and l["both"] and r["both"]),full_mean=int(held and avg["both"]),
        average_gf=avg["adjustment_gf"],individual_gf=aa,
        floor_gf=minimum,allows=int(minimum<=.25),reconstruction_nN=1.e9*error,
        peak_N=max(max(v.peak) for v in w[:2]),slip_um=slip*1.e6,
        rise_mm=1000.*max(w.block.height[start:]),travel_mm=travel*1000.),[
        data_hash(v.tobytes()) for v in (*w,*ref)]


def trials(part):
    scene,g,prior,fits=prepare(part,part.angles)
    estimate=.5*np.subtract(*fits["both"]) if fits["both"] else 0.
    observed=measure(scene,g,part)
    missed=measure(scene,g,part,miss=2)
    tilt=.5*np.subtract(*part.angles)
    rng=np.random.default_rng([part.seed,part.i,901])
    repeat=rng.uniform(-.015,.015)
    alternatives=[("same",0.)]
    if part.level==4.5:
        alternatives.extend([("inferred",adjustment(estimate,repeat)),
            ("tracked",adjustment(observed,repeat)),("ideal",tilt),
            ("fixture",tilt+.04),("missed",adjustment(missed,repeat))])
    for name,turn in alternatives:
        if turn:
            s,other,info,_=prepare(part,part.angles-np.array([turn,-turn]))
        else:s,other,info=scene,g,prior
        response,signals=assess(part,s,other)
        # Keep the old criteria unchanged. Expose the separate validity
        # of both preparatory scans instead of silently awarding a pass.
        valid=bool(info["visit_ok"] and (not turn or prior["visit_ok"]))
        row=dict(seed=part.seed,index=part.i,mu=part.mu,level_N=part.level,strategy=name,
              angle_deg=tilt,fit_ok=int(fits["both"] is not None),fit_deg=estimate,
              lateral_deg=observed,lost_deg=missed,stage_deg=repeat,actual_turn_deg=turn,
              remaining_deg=tilt-turn,scan=int(valid),complete=int(valid and response["full_both"]))
        yield rounded(row|response,10),signals


def main(record):
    outputs=[]
    hashes=[]
    original={(int(r["index"]),float(r["mu"]),float(r["level_N"])):r
               for r in b.read("take_precision_cases")}
    for seed in (p.FRESH,FRESH):
        for part in panel(seed):
            for row,log in trials(part):
                if seed==p.FRESH and row["strategy"]=="same":
                    reference=original.pop((part.i,part.mu,part.level))
                    for k in ("held","step","full_mean","full_both","average_gf","individual_gf","peak_N",
                              "travel_mm","slip_um"):
                        need(np.isclose(row[k],float(reference[k]),atol=1.e-8,rtol=1.e-7),"changed original "+k)
                outputs.append(row)
                hashes.append(log)
                print(seed,part.i,part.mu,part.level,row["strategy"],row["held"],row["full_both"],
                      row["scan"],row["remaining_deg"],row["floor_gf"],row["individual_gf"],flush=True)
    need(not original,"incomplete historical comparison")
    save(EVIDENCE/"repeat_pose.csv",tab(outputs),record)
    save(EVIDENCE/"repeat_pose.json",canonical(dict(model=finger.sources(),series=hashes,
        dependencies={Path(mod.__file__).name:digest(Path(mod.__file__)) for mod in [c,b,plane,p,w]},
        method=digest(Path(__file__)),input=digest(EVIDENCE/"take_precision_cases.csv"))),record)


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--record",action="store_true")
    main(arg.parse_args().record)
