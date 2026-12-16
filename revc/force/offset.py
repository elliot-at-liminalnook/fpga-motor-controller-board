"""Resolve pressure, rocking and eight individual posts under a shifted contact."""
from dataclasses import dataclass,replace
import argparse
import numpy as np

from ..held import need
from ..baseline import tab,save
from . import GF,EVIDENCE,OUT
from .rim import Rim
from .vent import VENT
from .annulus import SHEET
from .traverse import article
from .agitation import EXTRA
from .harmony import Tone
from .elastic_trials import slow,readback,LIGHT,totals
from .finger import INPUT,balance,run,FS
from .reference import rounded

SEED=352861


@dataclass(frozen=True)
class Wide:
    name:str="wide"
    size:Rim=Rim(radius=.0105)
    elastic:float=1.5e6
    arm:float=.003
    under:bool=False
    scatter:bool=True
    slope:float=0.
    second:float=0.
    uneven:float=0.
    phase:float=0.
    scale:float=1.
    damping:float=1.
    top:float=0.
    approach:float=.006
    integral_gain:float|None=None
    visor:float=20.e-6     # added cover, lugs and fraction of annular film

    @property
    def assembly(self):
        s=self.size
        R=s.radius
        r=s.stem
        cap=np.pi*r*r*s.lid*s.rho
        rods=s.moving-cap
        mass=s.moving+self.visor+s.post_mass/3.
        val=.25*(cap+self.visor)*r*r+rods*(R*R+R*r+r*r)/6.+s.post_mass*R*R/6.
        return mass,val

    def apply(self,rig,m):
        x,w,c,z,meta=rig
        mass,J=self.assembly
        s=self.size
        # Limit this study to one normal force at a fixed location.
        # Use the same static location in the bridge strain model.
        x[:,list(INPUT).index("offset_mm")]=self.arm*1000.
        x[:,list(INPUT).index("tangent")]=0.
        x[:,list(INPUT).index("side_read")]=0.
        design=replace(VENT,name=self.name,rate=s.stiffness,back=self.under,E=self.elastic,
                     weight=mass*self.scale,scatter=self.scatter)
        design.apply(rig,m)
        rnd=np.random.default_rng([meta["seed"],meta["i"],5825])
        a,b,d,e=rnd.uniform(-1.,1.,4) if self.scatter else np.zeros(4)
        w["face_dash"]*=self.damping
        c["seek"]=self.approach
        if self.integral_gain is not None:c["boost"]=self.integral_gain
        if self.top:
            need(w["power"]==1. and not w.get("contact_law"),"series cushion needs a linear object")
            w["pad"]+=1./self.top
        Q=SHEET.outside/s.stem
        w.update(rim=s.radius,rim_inner=s.stem,rim_inertia=J*w["face_mass"]/mass,
            rim_lever=self.arm,rim_first=np.log(Q)*(Q*Q+1.)/(Q*Q-1.),
            rim_phase=self.phase+np.pi*e/8.,rim_slope=self.slope+.000040*a,
            rim_pair=self.second+.000025*b,rim_scale=self.uneven+.10*d)


LARGE=Wide()
SOFT=replace(LARGE,name="low",elastic=.4e6)
CENTRE=replace(LARGE,name="centre",arm=0.)
CARRIED=replace(LARGE,name="guided",under=True)


def inspect(y,parts):
    x,w,c,z=parts
    alpha=np.rad2deg(y.tilt)
    change=w["rim_inertia"]*FS*np.diff(y.tilt_rate)
    net=w["rim_lever"]*y.actual-y.moment
    diff=max(abs(change-net[1:]))
    need(diff<2.e-10,"angular momentum mismatch")
    valid=max(abs(alpha))<=5. and max(y.rim_bound)<=.0016
    return rounded(dict(lever_mm=w["rim_lever"]*1000.,in_angle=int(max(abs(alpha))<=5.),
        in_fit=int(max(y.rim_bound)<=.0016),small=int(valid),
        tilt_deg=max(abs(alpha)),outer_mm=max(y.rim_bound)*1.e3,top_N=max(y.post_peak),
        post_pct=max(y.post_peak)*100.*8./14200./.004,
        seat_mg=w["face_mass"]*1.e6,clip=int(max(y.acc_clip)),
        moment_error_nNm=diff*1.e9,pressure_nJ=max(abs(balance(y)))*1.e9),9)


def approach(i,pad=LARGE,seed=SEED,seek=0.,k=0.,boost=None,refine=1,tune=None):
    meta,leg,parts=article(i,4.,seed=seed)
    x,w,c,z=parts
    stop=leg[0][0]["at"]
    t=Tone(load=4.)
    replace(LIGHT,refine=refine).apply(i,seed,t)(x,w,c,z,leg[0][1]["at"])
    rig=(*parts,meta)
    EXTRA.apply(rig,t)
    pad.apply(rig,t)
    if seek:c["seek"]=seek
    if k:w["pad"]+=1./k
    if boost is not None:c["boost"]=boost
    if tune:c.update(tune)
    return run(x[:stop],w,c,z),parts


CAP=replace(LARGE,name="cap",visor=.000058,damping=3.8,approach=.0056,top=12500.)
CAP_LOW=replace(CAP,name="cap low",elastic=.4e6)
CAP_CENTER=replace(CAP,name="cap centre",arm=0.)
CAP_GUIDE=replace(CAP,name="cap guide",under=True)


def test(i,f,pad,seed=SEED,refine=1):
    y,leg,parts=slow(i,f,pad,seed=seed,instrument=replace(LIGHT,refine=refine))
    line=readback(i,f,pad,seed,False,y,leg,parts)
    detail=inspect(y,parts)
    line.update(detail)
    k=leg[0][0]["at"]
    start=np.nonzero(y.actual[:k]>0.)[0]
    j=int(start[0]) if len(start) else k
    peak=np.argmax(y.peak[:k])
    travel=parts[1]["face_knee"]
    plate=parts[1]["rim_inner"]
    return line|rounded(dict(strain_pct=None,refine=refine,arrival_ms=j*1.e3/FS,
         peak_ms=(peak-j)*1.e3/FS,speed_mm_s=(y.speed[j-1]-pad.arm*y.tilt_rate[j-1])*1000.,
         post_gf=y.post_peak[peak]/GF,angle_at_deg=np.rad2deg(y.tilt[peak]),
         inner_mm=plate*1000.,gap_mm=travel*1000.,peak_tip_mm=max(y.height)*1.e3,
         bounded_task=int(line["task"] and detail["small"]),cap=pad.top,
         together=int(line["space_task"] and detail["small"])),9)


def cycles(record,big):
    f=10.5 if big else 4.
    cases=[]
    panel=[]
    for pad in (LARGE,CAP,CAP_LOW,CAP_CENTER,CAP_GUIDE):
        d=[test(i,f,pad) for i in range(12)]
        cases+=d
        out=totals(d)
        for k in ("small","in_angle","in_fit","bounded_task","together","clip"):
            out[k]=sum(r[k] for r in d)
        for k in ("tilt_deg","outer_mm","top_N","post_pct","moment_error_nNm","arrival_ms",
                  "seat_mg","peak_ms"):
            out[k]=max(r[k] for r in d)
        panel.append(out)
        print(pad.name,f,*(out[k] for k in ("task","steady","bounded_task","together","in_angle","in_fit",
                 "first_gf","biggest_gf","tilt_deg","outer_mm","stroke_mm","post_pct")),flush=True)
        (OUT/"offset_work.csv").write_text(tab(cases))
    tag="offset_strong" if big else "offset_light"
    save(EVIDENCE/(tag+".csv"),tab(panel),record)
    save(EVIDENCE/(tag+"_cases.csv"),tab(cases),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--strong",action="store_true")
    p.add_argument("--record",action="store_true")
    args=p.parse_args()
    cycles(args.record,args.strong)
