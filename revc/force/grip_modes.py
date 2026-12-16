"""An independent small-motion screen for a grip that can rock between two pads."""
from dataclasses import dataclass,asdict
from pathlib import Path
import argparse
import itertools
import numpy as np
from . import EVIDENCE
from .reference import rounded
from ..held import need,digest,canonical
from ..baseline import save,tab


@dataclass(frozen=True)
class Law:
    spring:float=5000.     # N/m
    drag:float=38.         # N s/m
    integral:float=0.      # N/(m s)
    cancel:float=0.        # fraction of filtered reaction removed
    pole:float=.0008       # velocity low-pass, s
    speed:float=24.        # feedback from angle to desired speed, 1/s
    ease:float=0.          # filter of commanded speed, s


@dataclass(frozen=True)
class Object:
    k:float=1354.         # effective sticking tangential stiffness per side
    c:float=2.5           # pad damping per side, N s/m
    J:float=.0003         # kg m²
    r:float=.030          # m
    force:float=4.5       # N per side
    mass:float=.060       # kg of moving mechanism
    time:float=.0065      # mean age of optical reading in s


def reaction(x,u,v,w,b):
    # Stage travel x and rim motion u=r*angle both positive right-up.
    # Linearize the vertical reactions and moments separately. The
    # inclined normal adds a force even when the shear springs do not move.
    ratio=2.*b.force/b.r
    shear=2.*b.k*(x-u)+2.*b.c*(v-w)-ratio*u
    moment=(shear+ratio*x)*b.r
    return shear,moment


def system(a,b):
    need(a.pole>0 and b.time>0 and b.r>0 and b.J>0 and b.mass>0,"grip model parameters")
    # Use coordinate basis vectors to assemble the differential equations.
    # Eliminate unused controller states so a disconnected integrator does
    # not create an apparent neutral mechanical mode.
    rows={}
    keys=["x","v","i","u","w","velocity"]
    if a.cancel:keys+=["delivered","filtered"]
    if a.integral:keys+=["integral"]
    if a.speed:
        keys+=["observation","goal"]
        if a.ease:keys+=["ease"]
    v=dict(zip(keys,np.eye(len(keys)),strict=True))
    x,rate,i,u,w=[v[k] for k in keys[:5]]
    load,torque=reaction(x,u,rate,w,b)
    goal=v.get("goal",0.)
    error=goal-x
    force=(300.*goal+a.spring*error-a.drag*v["velocity"]+
           a.integral*v.get("integral",0.)+a.cancel*v.get("filtered",0.))
    voltage=7.6*force/2.22-3.*i
    rows["x"]=rate
    rows["v"]=(2.22*i-300.*x-2.5*rate-load)/b.mass
    rows["i"]=(voltage-4.6*i-2.22*rate)/.0005
    rows["u"]=w
    rows["w"]=b.r*torque/b.J
    rows["velocity"]=(rate-v["velocity"])/a.pole
    if a.cancel:
        rows["delivered"]=(load-v["delivered"])/.003
        rows["filtered"]=(v["delivered"]-v["filtered"])/.012
    if a.integral:rows["integral"]=error
    if a.speed:
        rows["observation"]=(u-v["observation"])/b.time
        change=-a.speed*v["observation"]
        if a.ease:
            rows["ease"]=(change-v["ease"])/a.ease
            change=v["ease"]
        rows["goal"]=change
    return keys,np.stack([rows[k] for k in keys])


def modes(a,b):
    keys,model=system(a,b)
    poles=np.linalg.eigvals(model)
    root=poles[np.argmax(poles.real)]
    need(np.all(np.isfinite(poles)) and
         abs(poles.sum()-np.trace(model))<1.e-7,"pole calculation")
    return float(root.real),float(abs(root.imag)/(2.*np.pi))


def sample():
    # Bracket local stiffness from the still sticking majority through
    # the whole contact, and include light and broad objects.
    for k,c,J,time in itertools.product((900.,1354.,2500.,5400.),(.75,2.5),
             (.0003*.72**2,.0003,.0003*1.25**2),(.0065,.010)):
        yield Object(k,c,J,time=time)


def candidates():
    from dataclasses import replace
    early=Law(5000.,28.,120000.,1.,.002)
    yield "original",early
    yield "still",replace(early,speed=0.)
    yield "integral",replace(early,cancel=0.)
    yield "cancel",replace(early,integral=0.)
    yield "damp",replace(early,integral=0.,cancel=0.)
    yield "zero",Law(speed=0.)
    yield "mark",Law()
    yield "filtered",Law(3500.,33.,speed=17.,ease=.020)
    yield "filtered_fast",Law(3500.,33.,speed=25.,ease=.014)
    yield "filtered_soft",Law(2200.,24.,speed=17.,ease=.020)
    yield "filtered_slow",Law(3500.,33.,speed=12.,ease=.024)
    for n,(k,c,s,h) in enumerate(itertools.product((1500.,2200.,3000.,4000.,5000.),
                  (19.,26.,36.,48.,66.),(10.,14.,18.,24.,32.),(.008,.014,.020,.026,.035))):
        yield f"t{n}",Law(k,c,speed=s,ease=h)


def evaluate(label,law,cases):
    roots=np.array([modes(law,b) for b in cases])
    i=int(np.argmax(roots[:,0]))
    center,hz=modes(law,Object())
    return rounded(dict(name=label,**asdict(law),center_s=center,center_Hz=hz,
          lost=int((roots[:,0]>=0.).sum()),median_s=np.median(roots[:,0]),
          worst_s=roots[i,0],worst_Hz=roots[i,1],case=i),8)


def main(record=False):
    scenarios=list(sample())
    results=[evaluate(name,law,scenarios) for name,law in candidates()]
    winner=min(results,key=lambda v:v["worst_s"])
    print("Slowest decay or fastest growth, 1/s. Frequency in Hz")
    for r in results[:11]+[winner]:print(r)
    save(EVIDENCE/"grip_modes.csv",tab(results),record)
    save(EVIDENCE/"grip_modes.json",canonical(dict(method=digest(Path(__file__)),
         article=asdict(Object()),trials=[asdict(b) for b in scenarios],minimax=winner["name"])),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
