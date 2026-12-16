"""Repeat the inclined 360 g lift with the antirotation guide released in air."""
from dataclasses import replace,asdict
import csv
from pathlib import Path
import argparse
import json
import numpy as np

from . import turning as t,alignment as base,GF,EVIDENCE,OUT
from .finger import INPUT,DT,FS,balance
from .reference import rounded
from ..baseline import tab,save
from ..held import need,digest,data_hash,canonical

p=base.p
BODY=t.Body()


def settings(article,pose,grid=1):
    # The rotation fixture never receives the measured angle as a control
    # target. As in the prior trial a rigid guide initially holds the part.
    s,previous,info,_=base.prepare(article,article.angles)
    angle=.5*np.subtract(*article.angles)
    shift=0.
    valid=bool(info["visit_ok"])
    if pose=="tracked":
        prior=base.measure(s,previous,article)
        error=np.random.default_rng([article.seed,article.i,901]).uniform(-.015,.015)
        shift=base.adjustment(prior,error)
    elif pose=="ideal":shift=angle
    else:need(pose=="same","unsupported presentation")
    if shift:
        s,previous,info,_=base.prepare(article,article.angles-np.array([shift,-shift]))
        valid=valid and bool(info["visit_ok"])
    need(article.mu==.5 and article.level==4.5,"one loaded comparison")
    d=p.shift(p.permission(s,article.level),p.GLIDE)
    if grid>1:
        # Same already identified geometry. Repeat the actual motion and
        # the two drive integrations, preserving acquisition and decision rates.
        for side in d.devices:side.world.update(refine=grid)
        d.block.update(refine=grid)
    return d,valid,float(angle-shift)


def before(v):
    return np.r_[0.,v[:-1]]


def energy(y):
    z=y.block
    # Residuals at the exchange interfaces. A finger has its own
    # electrical, drive, contact and friction energy check.
    return {name:max(abs(z[key])) for name,key in (
        ("horizontal_uJ","cross_J"),("vertical_uJ","balance_J"),("sensor_uJ","reciprocity_J"))}


def verify(body,d,y,r,slide=None):
    # Reconstruct the geometry and all three generalized impulses without
    # using the simulator's torque or its contact position calculations.
    z=y.block
    mass=d.block["mass"]
    J=body.inertia(mass)
    delta=lambda q:q-before(q)
    magnitude=lambda u:float(np.max(abs(u)))
    active=np.maximum.accumulate(before(z.height)>=body.release)&(not body.locked)
    need(np.array_equal(active,r.free.astype(bool)),"guide release")
    j=np.flatnonzero(active)
    mid=before(r.theta)+.5*DT*before(r.omega)
    x=before(z.center)+.5*DT*before(z.lateral)
    height=.5*(z.lift+before(z.lift))-before(z.height)-.5*DT*before(z.speed)
    need(magnitude(r.mid-mid)<1.e-12,"rotation timestamp")
    total=np.zeros(len(x))
    discrepancy=0.
    force_error=0.
    extent=0.
    # The centre of pressure must remain on the modelled plane.
    for index,sign in enumerate((1,-1)):
        side="ab"[index]
        a=y[index]
        gap=d.commands[index][0,list(INPUT).index("surface")]
        face=before(a.finger)+.5*DT*before(a.speed)
        dx=sign*(face-gap-body.side)-x-body.shift
        dy=height-before(z["bend_"+side])-body.above
        if slide is not None:dy-=sign*.5*(slide+before(slide))
        X=sign*z["horizontal_"+side]
        Y=z["shear_"+side]
        angle=d.block["tilt_"+side]+sign*mid
        extent=max(extent,magnitude(dy*np.cos(mid)-dx*np.sin(mid)+body.above))
        nd=np.cos(angle)*sign*X+np.sin(angle)*Y
        qt=np.cos(angle)*Y-np.sin(angle)*sign*X
        need(magnitude(nd-a.actual)<1.e-8 and magnitude(qt-z["tangential_"+side])<1.e-8,
             "force vector projection")
        need(max(abs(qt)-.5*nd)<1.e-8,"friction estimate")
        discrepancy=max(discrepancy,
            magnitude((dx-sign*r[side+"x"])[1:]),magnitude((dy-r[side+"z"])[1:]))
        total+=dx*Y-dy*X
    # Verify impulse and the torque that would have to be supplied by
    # the guide while rotation is forbidden. The guide produces no work.
    error=magnitude((total-r.torque)[1:])
    angular=magnitude((J*delta(r.omega)*FS-total*active)[1:])
    lateral=mass*delta(z.lateral)*FS-z.horizontal_a+z.horizontal_b
    vertical=mass*(delta(z.speed)*FS+9.80665)-z.shear_a-z.shear_b-z.floor
    force_error=max(magnitude(lateral),magnitude(vertical))
    rotation=magnitude(r.work-.5*J*r.omega**2)
    linear=energy(y)
    need(discrepancy<1.e-10 and error<1.e-10 and angular<1.e-9 and force_error<1.e-8
         and rotation<1.e-10 and magnitude(r.residual)<1.e-10,"rigid body balance")
    # At multiple integration steps a single endpoint trapezoid is
    # only approximate for velocity. The torque equality is still exact.
    turn=magnitude(delta(r.theta)-.5*DT*(r.omega+before(r.omega)))
    if d.block["refine"]==1:need(turn<1.e-12,"angular integration")
    # The angular mode lacks a collision law for landing on one corner.
    # Check a box extending 5 mm beyond both contacts for the whole lift.
    floor=(z.height+(body.z+body.above)*(1.-np.cos(r.theta))-
        (body.side+.005+abs(body.shift))*abs(np.sin(r.theta)))
    height_ok=bool(len(j) and min(floor[j])>0.) if not body.locked else True
    # Contact at an edge of the plane and angular landing are not simulated.
    domain=extent<body.z-.005 and height_ok
    end=base.frames(d)[0]
    return dict(release=int(j[0]) if len(j) else -1,domain=int(domain),
        edge_mm=1000.*(body.z-extent),floor_mm=1000.*min(floor[j]) if len(j) else None,
        drive_uJ=1.e6*max(magnitude(balance(a)) for a in y[:2]),
        angle_deg=np.rad2deg(r.theta[-1]),swing_deg=np.rad2deg(magnitude(r.theta)),
        during_deg=np.rad2deg(np.ptp(r.theta[end-900:])),
        omega=magnitude(r.omega),trajectory_nrad=turn*1.e9,
        error_pNm=angular*1.e12,lever_pm=discrepancy*1.e12,force_nN=force_error*1.e9,
        held_torque_mNm=magnitude(r.torque[end-900:])*1000.,
        torque_mNm=magnitude(r.torque)*1000.,rotational_pJ=rotation*1.e12,
        **{k:v*1.e6 for k,v in linear.items()})


def run_pair(body,d):
    j,n=base.frames(d)
    y,angle=t.run(body,d,j+2*n)
    ref,other=t.run(body,d,omit=d.moves[1])
    hashes=[]
    for a,b in zip((*y,angle),(*ref,other),strict=True):
        need(np.array_equal(a[:j],b[:j]),"step changed its own history")
        hashes.extend([data_hash(q.tobytes()) for q in (a,b)])
    o=verify(body,d,y,angle)
    v=verify(body,d,ref,other)
    for k in ("horizontal_uJ","vertical_uJ","sensor_uJ","drive_uJ","force_nN","rotational_pJ","error_pNm","lever_pm"):
        o[k]=max(o[k],v[k])
    o.update(domain=min(o["domain"],v["domain"]),other_deg=v["swing_deg"],
             edge_mm=min(o["edge_mm"],v["edge_mm"]))
    if o["floor_mm"] is not None:
        need(v["floor_mm"] is not None,"one release only")
        o["floor_mm"]=min(o["floor_mm"],v["floor_mm"])
    return y,angle,ref,other,o,hashes


def score(d,y,ref):
    # Grade pressure against the external demand for BOTH fingers.
    j,n=base.frames(d)
    commands=[u[:j+2*n].copy() for u in d.commands]
    for u in commands:u[j:j+n,0]=u[j-1,0]
    scores=[]
    readings=p.readings(d,y)
    for side in (0,1,None):
        trial=p.view(y,d.commands,side)
        trial.estimated=.5*(readings[0]+readings[1]) if side is None else readings[side]
        scores.append(p.compare(trial,p.view(ref,commands,side),**d.moves[1]))
    left,right,avg=scores
    start=d.plan.marks()[1]+1900
    slip=max(max(abs(x[start:]-x[start-1])) for a in (y,ref)
          for x in (a.block.slip_a,a.block.slip_b))
    travel=max(max(abs(v[k])) for a in (y,ref) for v in a[:2] for k in ("x","carrier","finger"))
    held=(all(p.support(a.block,d.moves[1])["lift"] for a in (y,ref)) and
          slip<.0001 and travel<=.008 and not y.block.denied[-1] and not ref.block.denied[-1])
    return dict(held=int(held),step=int(left["step"] and right["step"]),
        full_both=int(held and left["both"] and right["both"]),full_mean=int(held and avg["both"]),
        average_gf=avg["adjustment_gf"],individual_gf=max(left["absolute_gf"],right["absolute_gf"]),
        left_gf=left["adjustment_gf"],right_gf=right["adjustment_gf"],
        indicated_gf=max(left["indicated_error_gf"],right["indicated_error_gf"]),
        indicated_step_gf=avg["indicated_increase_gf"],
        settled_ms=max(left["settled_ms"],right["settled_ms"]),
        back_ms=max(left["back_ms"],right["back_ms"]),
        ripple_gf=max(left["ripple_gf"],right["ripple_gf"]),
        min_change_gf=min(left["observed_increase_gf"],right["observed_increase_gf"]),
        max_change_gf=max(left["observed_increase_gf"],right["observed_increase_gf"]),
        min_reverse_gf=min(left["observed_decrease_gf"],right["observed_decrease_gf"]),
        max_reverse_gf=max(left["observed_decrease_gf"],right["observed_decrease_gf"]),
        side_gf=max(left["causal_error_gf"],right["causal_error_gf"]),
        peak_N=max(max(v.peak) for v in y[:2]),slip_um=slip*1.e6,travel_mm=travel*1000.,
        minimum_mm=min(min(v.block.height[j-900:]) for v in (y,ref))*1.e3)


def article(i,seed=p.FRESH):
    item,=[a for a in base.panel(seed) if a.i==i and a.level==4.5]
    return item


def pilot(i=34,pose="same"):
    part=article(i)
    d,valid,remain=settings(part,pose)
    print("object",i,pose,valid,remain,flush=True)
    for name,body in (("guide",replace(BODY,locked=True)),("loose",BODY),
                   ("right",replace(BODY,shift=.001)),("left",replace(BODY,shift=-.001))):
        y,r,ref,b,check,hashes=run_pair(body,d)
        print(name,rounded(check|score(d,y,ref),5),flush=True)
        if name=="guide":
            old=d.run(len(y.left))
            need(all(np.array_equal(x,v) for x,v in zip(y,old,strict=True)),"different guided history")




# At the worst frame, each error is a common bias plus or minus
# a load difference. Resolve the difference into angle, acceleration
# and unequal support using a second set of coordinate identities.
def split(d,y,r):
    j,n=base.frames(d)
    k=np.concatenate([np.arange(start-900,start) for start in (j,j+n,j+2*n)])
    L,R,z=y
    x1,x2=z.horizontal_a[k],z.horizontal_b[k]
    y1,y2=z.shear_a[k],z.shear_b[k]
    left,right=L.actual[k],R.actual[k]
    half=.5*(left-right)
    mean=.5*(left+right)-d.commands[0][k,0]
    a,b=d.block["tilt_a"],d.block["tilt_b"]
    shape=.5*(a+b)
    tilt=.5*(a-b)+r.mid[k]
    S,C=np.sin(shape),np.cos(shape)
    angle=.5*np.sin(tilt)*(C*(y1+y2)-S*(x1+x2))
    support=.5*S*np.cos(tilt)*(y1-y2)
    acceleration=.5*C*np.cos(tilt)*(x1-x2)
    need(max(abs(half-angle-support-acceleration))<1.e-10,"unexplained force difference")
    m=np.argmax(abs(half)+abs(mean))
    # Reconstruct the controller's original static projection and
    # replace first the calibration then the projection angles only.
    # Keep the true impulses for both replacements. This decomposition
    # diagnoses a discrepancy, it does not rerun the controller.
    guess=np.array([d.rule.get("guess_"+side,0.) for side in "ab"])
    guessed=.5*(x1*np.cos(guess[0])+x2*np.cos(guess[1])+
                 y1*np.sin(guess[0])+y2*np.sin(guess[1]))
    indicated=.5*sum(a[k] for a in p.readings(d,y))
    asked=d.commands[0][k,0]
    geometric=mean+asked-guessed
    instrument=guessed-indicated
    follow=indicated-asked
    need(max(abs(geometric+instrument+follow-mean))<1.e-11,"unexplained mean force")
    return dict(worst=int(k[m]),common_gf=mean[m]/GF,half_gf=half[m]/GF,
        geometric_gf=geometric[m]/GF,observation_gf=instrument[m]/GF,following_gf=follow[m]/GF,
        shape_deg=np.rad2deg(shape),assumed_deg=np.rad2deg(np.mean(guess)),
        tilt_assumed_deg=np.rad2deg(.5*(guess[0]-guess[1])),
        tilt_gf=angle[m]/GF,support_gf=support[m]/GF,accel_gf=acceleration[m]/GF,
        worst_deg=np.rad2deg(tilt[m]),final_deg=np.rad2deg(tilt[-1]),
        sustained_deg=np.rad2deg(np.mean(tilt)),
        average_peak_gf=max(abs(mean))/GF,difference_peak_gf=max(abs(half))/GF)


GUIDE=replace(BODY,locked=True)
BODIES=dict(guide=GUIDE,centre=BODY,right=replace(BODY,shift=.001),
            left=replace(BODY,shift=-.001),early=replace(BODY,release=.0002),
            light=replace(BODY,radius=.72),broad=replace(BODY,radius=1.25),
            top=replace(BODY,above=.010),bottom=replace(BODY,above=-.010))
CASES=("same","tracked","ideal")
# Four different challenging objects. The two additional articles
# use the second calibration population and are absent from the earlier 48.
LIMITS=((p.FRESH,34),(p.FRESH,54),(base.FRESH,44),(base.FRESH,49))


def index_of(row):
    return int(row["seed"]),int(row["index"]),row["strategy"]


def anchor():
    proof=json.loads((EVIDENCE/"repeat_pose.json").read_text())
    need(proof["method"]==digest(Path(base.__file__)) and
         proof["model"]==t.sources()["baseline"],"old lift evidence out of date")
    with (EVIDENCE/"repeat_pose.csv").open() as file:
        return {index_of(row):(row,h) for row,h in zip(csv.DictReader(file),proof["series"],strict=True)
                if float(row["level_N"])==4.5 and row["strategy"] in CASES}


def match(row,hashes,previous,old):
    need([hashes[i] for i in (0,2,4,1,3,5)]==old,"guide changed a signal")
    for k in ("held","step","full_mean","full_both","average_gf","individual_gf","peak_N",
              "travel_mm","slip_um","remaining_deg","complete","scan"):
        need(np.isclose(row[k],float(previous[k]),atol=1.e-9,rtol=1.e-9),"guide score changed "+k)


def schedule():
    for seed in (p.FRESH,base.FRESH):
        for part in base.panel(seed):
            if part.level!=4.5:continue
            for pose in CASES:
                bodies=["guide","centre","right","left"]
                if (seed,part.i) in LIMITS and pose=="tracked":
                    bodies.extend(("early","light","broad","top","bottom"))
                yield part,pose,1,bodies
    for pair in LIMITS:
        seed,i=pair
        for pose in ("same","tracked"):
            yield article(i,seed),pose,4,["centre","right"]


def histories(y,k):
    return [data_hash(a[:k].tobytes()) for a in y]


def batch(part,pose,grid,bodies,previous,old):
    d,scan,remain=settings(part,pose,grid)
    for name in bodies:
        body=BODIES[name]
        y,r,ref,other,check,hashes=run_pair(body,d)
        if name=="guide":
            ix=np.flatnonzero(y.block.height>=BODY.release)
            need(len(ix)>0,"no elevation")
            cut=int(ix[0])+1
            past=histories(y,cut)
        elif grid==1 and body.release==BODY.release:
            need(check["release"]==cut and histories(y,cut)==past,"activity before release")
        outcome=score(d,y,ref)
        pieces=split(d,y,r)
        peak=abs(pieces["common_gf"])+abs(pieces["half_gf"])
        need(abs(peak-outcome["individual_gf"])<1.e-7*max(1.,peak),"wrong worst sample")
        row=rounded(dict(seed=part.seed,index=part.i,strategy=pose,body=name,refine=grid,
            remaining_deg=remain,scan=int(scan),complete=int(scan and check["domain"] and
            outcome["full_both"]))|outcome|pieces|check,10)
        if name=="guide":match(row,hashes,previous,old)
        del y,r,ref,other
        yield row,hashes


def fingerprint():
    return dict(bench=t.sources(),method=digest(Path(__file__)),inputs={
        p.name:digest(p) for p in (Path(base.__file__),EVIDENCE/"repeat_pose.csv",EVIDENCE/"repeat_pose.json")},
        settings={k:asdict(v) for k,v in BODIES.items()})


def main(record=False,resume=False,only=None):
    original=anchor()
    plans=list(schedule())
    if only is None:
        need(len(original)==72,"missing three-pose references")
    else:
        need(0<=only<len(plans),"unknown comparison")
        plans=[plans[only]]
    receipt=fingerprint()
    folder=OUT/"turn"/data_hash(canonical(receipt).encode())[:20]
    folder.mkdir(parents=True,exist_ok=True)
    tables=[]
    signals=[]
    for case,(part,pose,grid,names) in enumerate(plans):
        previous,old=original[part.seed,part.i,pose]
        key=f"{part.seed}_{part.i}_{pose}_{grid}"
        path=folder/(key+".json")
        if resume and path.is_file():
            a=json.loads(path.read_text())
            need(a["sha"]==data_hash(json.dumps(a["items"],allow_nan=False).encode()),"incomplete comparison")
            data=a["items"]
        else:
            data=list(batch(part,pose,grid,names,previous,old))
            # Preserve column order so an interrupted run produces the
            # same CSV as a fresh build. Hash the ordered payload as well.
            path.write_text(json.dumps(dict(items=data,sha=data_hash(json.dumps(data,allow_nan=False).encode())),allow_nan=False))
        for (row,hashes),name in zip(data,names,strict=True):
            need(index_of(row)==(part.seed,part.i,pose) and row["refine"]==grid and
                 row["body"]==name and len(hashes)==8,"wrong pairing")
            print(case,key,name,*[row[k] for k in ("domain","held","step","complete",
                "individual_gf","swing_deg","slip_um","horizontal_uJ","drive_uJ")],flush=True)
            tables.append(row)
            signals.append(hashes)
    need(receipt==fingerprint(),"changed simulation")
    if only is None:
        save(EVIDENCE/"turning.csv",tab(tables),record)
        save(EVIDENCE/"turning.json",canonical(receipt|dict(signals=signals)),record)


if __name__=="__main__":
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument("--record",action="store_true")
    args.add_argument("--resume",action="store_true")
    args.add_argument("--pilot",action="store_true")
    args.add_argument("--only",type=int)
    cmd=args.parse_args()
    if cmd.pilot:pilot()
    else:main(cmd.record,cmd.resume,cmd.only)
