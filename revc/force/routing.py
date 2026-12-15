"""Measure reversal errors with and without tendon resistance.

Every comparison uses the same angle, motor perturbations, load, material
and recorded sensor noise seed. The independent table comparison tests
scaling, not transfer of a friction fit to our proposed geometry.
"""
import argparse

import numpy as np

from ..baseline import save, tab
from ..held import need
from . import EVIDENCE, GF, OUT
from .finger import INPUT, LOOP, FS, run
from .reference import rounded
from .touch import OBS, measure, start
from .unseen import trial, spectrum, PADS, stimulus

# B. Hannaford, IROS 2017 Workshop, Raven-II slides 17–20, presenting
# Miyasaka et al., IROS 2015. Radius in mm, c1, c2 in N, c3 per degree.
GUIDES = {
    "small": (3.80,.0128,.0261,2.79e-5),
    "medium": (7.82,.00416,.0165,1.02e-5),
    "large": (11.45,.00239,.0129,7.37e-6),
}


def cable(size,tension,n=1,angle=85.):
    radius,c1,c2,c3=GUIDES[size]
    return n*((c1+c3*(angle-85.))*tension+c2)


def bench():
    # Rounded visual readings of dashed means on slide 18, nine medium
    # guide pulleys, 85 degrees. Use ±0.02 N reading uncertainty here.
    rows=[]
    for t,reading in ((1.07,.18),(5.07,.35),(15.1,.75),(30.,1.39),(35.1,1.65)):
        rows.append(("medium",9,t,reading,.02))
    # Slide 19, use separate regressions at three tensions and pulley counts.
    small=[
        (5,[(.00466,1.40405),(.00177,.78436),(.000859,.347504)]),
        (9,[(.00828,2.86946),(.00422,1.491),(.00108,.70750)]),
        (15,[(.0135,5.6162),(.00548,3.09749),(.00197,1.37956)])]
    for n,coeff in small:
        for t,(a,b) in zip([32.,16.,5.6],coeff,strict=True):
            rows.append(("small",n,t,a*85.+b,0.))
    values=[]
    for size,n,t,r,u in rows:
        pred=cable(size,t,n)
        values.append(rounded(dict(pulley=size,count=n,tension_N=t,read_N=r,
                  read_interval_N=u,pooled_N=pred,error_N=pred-r,relative=(pred-r)/r)))
    return values


def pair(size="small", preload=5., n=1, angle=85., scale=16./35.):
    # A held return tension and an active tension T=preload+F/scale.
    # Each side passes n identical pulleys. Refer both losses to the tip.
    baseline=cable(size,preload,n,angle)
    return dict(dry=2.*scale*baseline,
                per_load=scale*(cable(size,preload+1./scale,n,angle)-baseline))


SPRING = dict(series=10000., transfer=1.)
ROUTES = {
    "rigid": {},
    "free": SPRING,
    "small": SPRING | pair(),
    "medium": SPRING | pair("medium"),
    "large": SPRING | pair("large"),
    "giving": SPRING | pair() | dict(pre=4.e-6),
    "rolling": SPRING | pair() | dict(pre=40.e-6),
    "slack": SPRING | pair() | dict(output_dry=.015,gap=40.e-6,sliding=.8),
    "joint": SPRING | pair() | dict(output_dry=.015,gap=40.e-6,sliding=.8,sense_link=1.),
}

HIGH = OBS|dict(integrate=1200.,damping=25.,push=5.,bandwidth=110.)
SYSTEMS = dict(regular=(OBS,0.,0.), aggressive=(HIGH,0.,0.),
               pulses=(OBS,625.,1.2), rapid=(OBS,1200.,3.))


def pulse(u,hz,f):
    if not f:
        return u
    out=u.copy()
    out[:,list(INPUT).index("current")]+=np.sin(2*np.pi*hz*np.arange(len(u))/FS)*f/LOOP["factor"]
    return out


def summary(y):
    m=measure(y)
    valid=not (m["stopped"] or m["overload"] or m["travel_mm"]>8.
               or max(abs(y.finger))>.008)
    return rounded(dict(valid=int(valid),step=int(valid and m["step_error_gf"]<=.25),
             hold=int(valid and m["peak_error_gf"]<=.25),
             both=int(valid and m["step_error_gf"]<=.25 and m["peak_error_gf"]<=.25),
             sticks=np.mean(y.stuck), copper_mW=y.heat[-1]*FS*1e3/len(y),
             peak_link_N=max(abs(y.joint)), output_mm=1e3*max(abs(y.finger)),
             dry_mW=y.drag_J[-1]*FS*1e3/len(y), **m),7)


def nominal():
    rows=[]
    for k in (0.,4000.,10000.,35000.):
        for d,p in [(0.,0.),(.06,0.),(.06,.1),(.06,3.),(.06,40.)]:
            for control,(loop,hz,f) in SYSTEMS.items():
                if control!="regular" and not (d and k==10000.): continue
                u=pulse(start(),hz,f)
                w=dict(series=k,dry=d,pre=p*1e-6,viscous=1.,transfer=float(k!=0.))
                rows.append(dict(stiffness=k,dry=d,pre_um=p,control=control,
                                 **summary(run(u,w,loop))))
    return rows


def conditions():
    chosen=[]
    for name in ROUTES:
        chosen.append((name,"regular"))
    for name in ("small","giving","rolling","slack"):
        for how in ("aggressive","pulses","rapid"):
            chosen.append((name,how))
    return chosen


def routing(size=32):
    records=[]
    programs={k:pulse(stimulus("gentle"),hz,f) for k,(_,hz,f) in SYSTEMS.items()}
    for i in range(size):
        w=trial(i,True)
        table=spectrum(i,True)
        for name,how in conditions():
            y=run(programs[how],w|ROUTES[name],SYSTEMS[how][0],table)
            records.append(dict(route=name,control=how,sample=i,material=PADS[i%len(PADS)],
                                **summary(y)))
    return records


def aggregate(rows):
    result=[]
    for name,how in conditions():
        keep=[r for r in rows if r["route"]==name and r["control"]==how]
        def col(k):
            return np.array([r[k] for r in keep])
        good=col("valid")>0
        result.append(rounded(dict(route=name,method=how,n=len(keep),
             invalid=sum(~good),delivered=sum(col("step")),held=sum(col("hold")),
             both=sum(col("both")),wrong_sign=sum((col("rise_gf")<=0.)|(col("fall_gf")<=0.)),
             rise_gf=np.median(col("rise_gf")),fall_gf=np.median(col("fall_gf")),
             typical_peak_gf=np.median(col("peak_error_gf")),
             worst_peak_gf=max(col("peak_error_gf")),worst_step_gf=max(col("step_error_gf")),
             worst_overshoot_gf=max(col("overshoot_gf")),median_mW=np.median(col("copper_mW")),
             worst_estimate_gf=max(col("estimate_gf")),
             worst_id=int(np.argmax(col("peak_error_gf"))),
             balance_uJ=max(col("energy_uJ"))),6))
    return result


def main(record=False):
    values=bench()
    need(.229<max(v["relative"] for v in values)<.24,"lost pulley model mismatch")
    save(EVIDENCE/"pulleys.csv",tab(values),record)
    reference=nominal()
    save(EVIDENCE/"micromotion.csv",tab(reference),record)
    rows=routing()
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"routing-all.csv").write_text(tab(rows))
    result=aggregate(rows)
    print("path method bad steps holds both reversed peak mean mW worst")
    for r in result:
        print(*(r[k] for k in ("route","method","invalid","delivered","held",
            "both","wrong_sign","typical_peak_gf","median_mW","worst_peak_gf")),flush=True)
    save(EVIDENCE/"routing.csv",tab(result),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(ap.parse_args().record)
