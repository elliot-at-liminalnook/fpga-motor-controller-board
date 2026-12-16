"""Pressure on inclined surfaces versus what the drive actually measures."""
import argparse
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import GF,EVIDENCE,OUT
from .delicate import compare
from .finger import FS
from .flight import support,view,witness
from .projection import local
from .reference import rounded
from .sharing import tune


NEW=5870249


def trial(i,angles,observed=None,seed=NEW,refine=1,adjust=None):
    scene=tune(i,seed)
    a,b=np.deg2rad(angles)
    for m in scene.devices: m.world["refine"]=refine
    scene.block.update(tilt_a=a,tilt_b=b,refine=refine)
    scene.meta["refine"]=refine
    if observed is not None:
        l,r=np.deg2rad(observed)
        scene.rule.update(normal_goal=1.,guess_a=l,guess_b=r)
    if adjust: adjust(scene)
    return scene


def orientation(i,shape):
    # Matched physical cases. The direction of the surface and the
    # orientation of the right-hand instrument are independent.
    sign=-1. if i//3%2 else 1.
    if shape=="parallel": return sign,-sign
    if shape=="taper": return sign,sign
    if shape=="wide":
        d=(2.,3.,4.,5.)[i%4]*sign
        return d,(-d if (i*3//4)%2 else d)
    if shape=="flat": return 0.,0.
    raise ValueError("angle set")


def known(i,angles,policy,seed=NEW):
    if policy=="blind": return None
    if policy=="given": return angles
    rng=np.random.default_rng(seed+71*i+90783)
    s=rng.choice([-1.,1.],size=2)
    err={"precise":.02,"small":.10,"large":1.}[policy]
    return np.array(angles)+s*err


def mechanical(d,g):
    a,b,z=g
    left=d.block["tilt_a"]
    right=d.block["tilt_b"]
    m=d.block["mass"]
    vx=np.diff(z.lateral,prepend=0.)*FS
    vy=np.diff(z.speed,prepend=0.)*FS
    dx=z.horizontal_a-z.horizontal_b-m*vx
    dy=z.shear_a+z.shear_b+z.floor-m*(9.80665+vy)
    residual=max(np.max(abs(dx)),np.max(abs(dy)))
    need(residual<1.e-8,"force balance")
    if left==-right:
        needed=np.cos(left)*m*vx+np.sin(left)*(m*(9.80665+vy)-z.floor)
        need(np.max(abs(a.actual-b.actual-needed))<1.e-8,"projection of motion")
    k=d.plan.marks()[1]+round(.095*FS)
    j=d.moves[1]["at"]
    return dict(residual_pN=residual*1.e12,early_lift_mm=max(z.height[:k])*1.e3,
        range_uJ=np.ptp(z.rotation_J)*1.e6,peak_offset_N=max(abs(z.correction_N)),
        peak_lift_mm=max(z.height[k:j])*1.e3,
        tilt_left_deg=np.rad2deg(left),tilt_right_deg=np.rad2deg(right),
        read_a_deg=np.rad2deg(d.rule.get("guess_a",0.)),
        read_b_deg=np.rad2deg(d.rule.get("guess_b",0.)))


def readings(scene,g):
    z=g.block
    sign=scene.sensors.get("orient_b",1.)
    guess=scene.rule
    l=np.rad2deg(guess.get("guess_a",0.))
    r=np.rad2deg(guess.get("guess_b",0.))
    a=local(g.left.estimated,z.side_a,l)[0]
    b=local(g.right.estimated,sign*z.side_b,r)[0]
    return a,b


def measure(d,g,ref):
    # The task and reference share every previous command and stochastic
    # sample. Test both sides before asking any question about the average.
    a,b,z=g
    m=d.moves[1]
    j=m["at"]
    n=m["count"]
    commands=[u[:len(ref.left)].copy() for u in d.commands]
    for u in commands: u[j:j+n,0]=u[j-1,0]
    result=witness(g,d)|mechanical(d,g)
    target=d.plan.high
    twin_ok=support(ref.block,m)["lift"]
    carried=result["feasible"] and not result["premature"] and twin_ok
    sensor=readings(d,g)
    jx=[slice(x-900,x) for x in (j,j+n,j+2*n)]
    scores=[]
    for ix in (0,1,None):
        y=view(g,d.commands,ix)
        g0=view(ref,commands,ix)
        y.estimated=sensor[ix] if ix is not None else .5*(sensor[0]+sensor[1])
        scores.append(compare(y,g0,**m))
    left,right,shared=scores
    mid=.5*(a.actual+b.actual)
    half=.5*(a.actual-b.actual)
    expected=(d.block["mass"]*9.80665*np.sin(d.block["tilt_a"])*.5
              if abs(d.block["tilt_a"]+d.block["tilt_b"])<1.e-12 else 0.)
    difference=max(np.max(abs(half[x]-expected)) for x in jx)
    offset=max(np.max(abs(half[x])) for x in jx)
    steady=next(iter(jx))
    mean=lambda v:np.mean(v[steady])
    command=d.commands[0][:,0]
    def peak(v): return max(max(abs(v[x])) for x in jx)/GF
    adjusted=max(peak(a.actual-command-expected),peak(b.actual-command+expected))
    return rounded(result|dict(supported=int(carried),change=int(left["step"] and right["step"]),
        mean_ok=int(shared["both"] and carried),
        raw_ok=int(left["both"] and right["both"] and carried),
        allocated_ok=int(max(adjusted,shared["absolute_gf"])<=.25 and
            shared["step"] and left["step"] and right["step"] and carried),
        mean_error_gf=shared["absolute_gf"],equal_error_gf=max(left["absolute_gf"],right["absolute_gf"]),
        displayed_gf=shared["indicated_error_gf"],
        individual_gf=adjusted,offset_gf=offset/GF,
        weight_offset_gf=expected/GF,weight_residual_gf=difference/GF,
        actual_left_gf=(mean(a.actual)-target)/GF,actual_right_gf=(mean(b.actual)-target)/GF,
        normal_mean_gf=(mean(mid)-target)/GF,
        indicated_mean_gf=(mean(.5*(sensor[0]+sensor[1]))-target)/GF,
        caused_gf=shared["adjustment_gf"],change_error_gf=shared["causal_error_gf"],
        side_change_gf=max(left["causal_error_gf"],right["causal_error_gf"]),
        left_shear=mean(z.shear_a),right_shear=mean(z.shear_b),
        correction_gf=mean(z.correction_N)/GF),9)


def example(d):
    g=d.run()
    return measure(d,g,d.run(omit=d.moves[1]))


def summarize(rows):
    x=rows[0]
    def count(k): return sum(r[k] for r in rows)
    def q(k,p=95.,valid=True):
        vals=[abs(r[k]) for r in rows if not valid or r["supported"]]
        return np.percentile(vals,p) if len(vals) else None
    return rounded(dict(shape=x["shape"],readout=x["readout"],seed=x["seed"],n=len(rows),
        **{k:count(k) for k in ("lift","grounded","clear","denied","supported","change",
              "mean_ok","raw_ok","allocated_ok")},
        error95_gf=q("mean_error_gf"),display95_gf=q("displayed_gf"),
        equal95_gf=q("equal_error_gf"),allocated95_gf=q("individual_gf"),
        residual95_gf=q("weight_residual_gf"),step95_gf=q("change_error_gf"),
        side95_gf=q("side_change_gf"),highest_shift_gf=q("correction_gf",100.,False),
        highest_early_mm=q("early_lift_mm",100.,False),max_slide_mm=q("launch_slide_mm",100.,False),
        force_error_pN=q("residual_pN",100.,False),cross_nJ=q("cross_nJ",100.,False),
        return_nJ=q("reciprocal_nJ",100.,False),before_gf=q("first_gf",100.,False)),8)


def robustness(record):
    rows=[]
    for i,angles in [(3,(1.,-1.)),(13,(-1.,-1.)),(10,(4.,-4.)),(14,(-5.,-5.))]:
        for q in (1,2,4,8):
            s=trial(i,angles,angles,refine=q)
            rows.append(example(s)|dict(case="subdivision"))
    for i in [3,4,5,15]:
        for label in ("correct","opposite","positive","negative","lost","frozen","sign"):
            angles=orientation(i,"taper")
            estimate=-np.array(angles) if label=="opposite" else np.array(angles)
            if label in ("positive","negative"):
                estimate=estimate+(.1 if label=="positive" else -.1)
            d=trial(i,angles,estimate)
            if label=="lost": d.sensors["cut"]=1.4
            if label=="frozen": d.sensors["seized"]=1.4
            if label=="sign": d.sensors["total_scale"]*=-1.
            rows.append(example(d)|dict(case=label))
    keys=("case","i","seed","mass","refine","tilt_left_deg","tilt_right_deg","read_a_deg",
          "read_b_deg","supported","change","mean_ok","allocated_ok","normal_mean_gf",
          "indicated_mean_gf","mean_error_gf","caused_gf","peak_N","launch_slide_mm",
          "clearance_mm","cross_nJ","reciprocal_nJ","motor_nJ","vertical_nJ","range_uJ")
    save(EVIDENCE/"incline_stress.csv",tab([{k:r[k] for k in keys} for r in rows]),record)


def main(record):
    items=[]
    out=[]
    for shape in ("parallel","taper","wide"):
        for p in (("blind","given","small") if shape=="wide" else
                 ("blind","given","precise","small","large")):
            rows=[]
            for i in range(18 if shape!="wide" else 20):
                angles=orientation(i,shape)
                d=trial(i,angles,known(i,angles,p))
                rows.append(example(d)|dict(shape=shape,readout=p))
            items+=rows
            t=summarize(rows)
            print(shape,p,*(t[k] for k in ("supported","change","mean_ok","raw_ok","allocated_ok")),
              *(round(t[k],3) if t[k]!=None else "-" for k in
                ("error95_gf","equal95_gf","allocated95_gf","highest_early_mm")),flush=True)
            out.append(t)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"incline_all.csv").write_text(tab(items))
    save(EVIDENCE/"incline.csv",tab(out),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--stress",action="store_true")
    a=p.parse_args()
    (robustness if a.stress else main)(a.record)
