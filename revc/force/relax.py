"""Loading history and contact recovery on three published time scales.

Check the material update against independent integration and against
published plots. Compare controllers with and without load relaxation.
"""
import argparse
import math
import numpy as np
from scipy.integrate import quad

from ..baseline import save, tab
from ..held import need
from . import GF, EVIDENCE
from .finger import DT, FS, run, schedule, balance
from .reference import rounded
from .touch import measure, start, OBS, stats

# Wu et al., Medical Engineering & Physics 25 (2003), pp. 399–401.
# Force in N at 1 mm, exponent, two Prony weights, two seconds.
WU = {
    "A": (.2368, 2.0696, .2359, .1541, .1182, 5.45),
    "B": (.1727, 2.8694, .3866, .1560, .1802, 5.45),
}
# Intervals read from Fig. 4a,c at 1.90 and 2.80 mm respectively.
# Half-widths include marker/trace thickness and overlap. These data
# average six trials and helped fit the original model.
MARKS = {
    "A": [(1.90,.1,.58,.63), (1.90,.9,.69,.75), (1.90,1.5,.67,.74)],
    "B": [(2.80,.3,1.88,2.08), (2.80,2.3,2.63,2.84), (2.80,4.,2.66,2.87)],
}


def wu(series):
    a,b,g,h,t,u=WU[series]
    return dict(pad=.001*a**(-1./b),power=1./b,g1=g,g2=h,t1=t,t2=u)


# Hiramatsu slow fit + normalized mean rates of Pawluk & Howe Table 1.
# A constructed stress model, not a single subject or silicone material.
def rapid():
    relaxed=.31/.99
    return dict(pad=.00157*relaxed**.4,power=.4,g1=.45/.99,g2=.14/.99,g3=.09/.99,
                t1=1./212.,t2=1./10.,t3=1./.64)


def elastic(c, slow=False):
    ratio=1.-sum(c.get(k,0.) for k in ("g1","g2","g3")) if slow else 1.
    return dict(pad=c["pad"]/ratio**c["power"],power=c["power"])


def prescribed(series, depth_mm, speed_mm_s, after=0.):
    """Independent Duhamel integral over displacement, with no time stepping."""
    a,b,g,h,t,u=WU[series]
    period=depth_mm/speed_mm_s
    def integrand(y):
        age=period*(1.-y)+after
        return b*y**(b-1)*(1.-g-h+g*math.exp(-age/t)+h*math.exp(-age/u))
    ratio, bound=quad(integrand,0.,1.,epsabs=1.e-11,epsrel=1.e-11)
    need(bound<5.e-10,"relaxation quadrature")
    return a*depth_mm**b*ratio


def plate(series, depth_mm, speed_mm_s):
    # A kinematic fixture uses a very large inertia. Each wall location
    # is set to its frame midpoint. The force law has no speed inputs.
    duration=depth_mm/speed_mm_s
    n=round(duration*FS)
    t=(np.arange(n+FS//2)+.5)*DT
    command=np.minimum(t*speed_mm_s,depth_mm)
    y=run(schedule(len(t)/FS,surface=-command*.001),
          wu(series)|dict(magnet=0.,load_mass=1.e13,viscous=0.),dict(drive=0))
    need(max(abs(y.x))<1.e-9,"fixture moved")
    model=np.array([prescribed(series,command[k],speed_mm_s,
                      max(t[k]-duration,0.)) for k in (n-1,len(t)-1)])
    measured=y.actual[[n-1,-1]]
    discrepancy=max(abs(model-measured))
    need(discrepancy<1.e-5,"convolution mismatch")
    return dict(frame_error_uN=discrepancy*1.e6,
                frame_balance_uJ=max(abs(balance(y)))*1.e6,
                average_N=measured[0],after_500ms_N=measured[-1])


def reference():
    rows=[]
    for series,markers in MARKS.items():
        for d,v,low,high in markers:
            prediction=prescribed(series,d,v)
            test=plate(series,d,v)
            gap=max(0.,low-prediction,prediction-high)
            rows.append(rounded(dict(series=series,depth_mm=d,speed_mm_s=v,
                        marker_low_N=low,marker_high_N=high,
                        predicted_N=prediction,inside_plot_reading=int(gap==0.),
                        outside_gf=gap/GF,**test),7))
    return rows


def grip():
    u=start()
    rows=[]
    for name,profile in (("A",wu("A")), ("B",wu("B")), ("mixed",rapid())):
        for label,c in [("initial",elastic(profile)),("relaxed",elastic(profile,True)),
                        ("history",profile)]:
            settings=c|dict(viscous=1.,dead=60.e-9)
            batch=[]
            for j in range(24):
                deg=360.*j/24+.12
                w=settings|dict(theta=math.radians(deg),seed=1337+j*139)
                y=run(u,w,OBS)
                batch.append(dict(deg=deg,**measure(y)))
            rows.append(stats(name,label,batch))
    return rows


def main(record=False):
    cases=reference()
    for item in cases:
        print(item["series"], item["speed_mm_s"],item["outside_gf"],
              item["frame_error_uN"],item["frame_balance_uJ"])
    save(EVIDENCE/"ramp.csv",tab(cases),record)
    results=grip()
    for r in results:
        print(r["task"],r["control"],r["mean_within_quarter"],r["holds_last_quarter"],
              r["worst_ripple_gf"],r["worst_overshoot_gf"])
    save(EVIDENCE/"relax.csv",tab(results),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(ap.parse_args().record)
