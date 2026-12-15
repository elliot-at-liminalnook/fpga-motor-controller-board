"""Support a delicate face with a progressively engaging backing.

A distribution of contact heights can bring a stiff support into use
gradually without changing the bending strips or their unloaded mass.
Compare equal nominal stiffness, phase of engagement and full-travel
clearance. Evaluate all alternatives with the same force transducer.
"""
import argparse
from dataclasses import replace

import numpy as np
from scipy.optimize import brentq

from ..baseline import tab,save
from ..held import Mismatch
from . import OUT,EVIDENCE,GF
from .grip_drive import FLEX
from .grip_panel import change
from .stronger import ATTEMPTS
from .plate import score
from .reference import rounded
from .spokes import rod
from .strength import HARD,Test,aggregate,replay,describe

SLOPE=replace(HARD,gap=.00019,ramp=.00030,stiffness=235000.,order=4)
STAGES={"early":FLEX,"plain":HARD,"shaped":replace(HARD,order=4),
       "short":replace(HARD,gap=.00018,order=4),
       "full":SLOPE,"uniform":replace(SLOPE,order=2),
       "easy":replace(SLOPE,ramp=.00039,stiffness=130000.),
       "shield":replace(SLOPE,gap=.00023,ramp=.00025,stiffness=210000.)}
TUNING=1125411
UNSEEN=3610423


def profile(q,s,model=True):
    mode=(1. if s.order==4 else 2.) if model else 0.
    law=change(q,plan_stop=s.gap,
               plan_linear=s.web.k,plan_web=s.web.cubic,plan_support=s.stiffness,
               plan_ramp=s.ramp,plan_grade=mode)
    return law|dict(stage=q["stage"]|s.inputs())


def setup(load,s,law="pressure",bridge="reference",model=True):
    q=profile(Test("fixture",load,bridge).design(),s,model=model)
    return change(q,**ATTEMPTS[law]) if law!="base" else q


def sampled_height(x,load,s):
    # Estimate force carried by a finite number of identical,
    # independent linear bosses. Their closure heights may be uneven.
    def fn(z):
        return s.web.force(z)+s.stiffness*np.mean(np.maximum(0.,z-x))-load
    z=brentq(fn,0.,.01,xtol=1.e-15)
    return z,int(sum(x<z))


def steps():
    # Diagnose a false success caused by infinitely many independent
    # supports. Repeatable height errors include common offset and
    # variation between elements. No angular motion in this calculation.
    rng=np.random.default_rng(551245)
    for label in ("plain","shaped","full","uniform","easy","shield"):
        s=STAGES[label]
        for count in (8,32,128):
            ideal=s.gap+s.ramp*((np.arange(count)+.5)/count)**(1./(s.order-1))
            fraction=rng.uniform(-1.,1.,(64,1))+rng.uniform(-1.,1.,(64,count))
            heights=ideal+fraction*20.e-6
            for f in (GF,.04,.12,1.,4.,10.5,31.4):
                continuous=s.invert(f)
                def result(x):
                    z,n=sampled_height(x,f,s)
                    actual=s.web.force(continuous)+s.stiffness*np.mean(np.maximum(0.,continuous-x))
                    return (z-continuous)*1.e6,n,(actual-f)/GF
                dz,n,r=result(ideal)
                err,active,w=np.array([result(x) for x in heights]).T
                yield rounded(dict(profile=label,elements=count,load_N=f,
                     target_um=continuous*1.e6,variation_um=20.,
                     machining_um=dz,contacts=n,force_without_feedback_gf=r,
                     max_travel_delta_um=max(abs(err)),max_delta_gf=max(abs(w)),
                     contacts_min=int(min(active)),contacts_max=int(max(active))),8)


def static():
    for label,s in STAGES.items():
        for f in (GF,.12,1.,4.,10.5,20.,31.4):
            def difference(film):
                return film+s.at(rod(s.web,film,512)["displacement"])-f
            web=brentq(difference,0.,f,xtol=1.e-14)
            state=rod(s.web,web,512)
            z=state["displacement"]
            share=min(1.,max(0.,z-s.gap)/s.ramp)**(s.order-1)
            yield rounded(dict(profile=label,force_N=f,grade=s.order,
                  first_um=s.gap*1.e6,ramp_um=s.ramp*1.e6,final_N_m=s.stiffness,
                  modulus_MPa=s.stiffness*s.depth/np.pi/s.radius**2*1.e-6,
                  engaged_pct=share*100.,load_N=f-web,rod_um=z*1.e6,
                  fast_um=s.invert(f)*1.e6,peak_pct=state["max_strain"]*100.,
                  compression_pct=max(0.,z-s.gap)/s.depth*100.),8)


def tilt():
    for label in ("plain","full","easy","shield","same_uniform"):
        for order in (1,-1):
            s=replace(STAGES[label],profile=order) if label!="same_uniform" else replace(
                       STAGES["shield"],profile=order,order=2)
            for load in (GF,.12,4.,10.5,20.,31.4):
                for lever in (.001,.003):
                    for shear in (0.,.5,-.5):
                        try:
                            result=score(s,load,lever,shear,n=96,m=144)
                            row=dict(shape=label,equilibrium=1,**result)
                        except Mismatch as err:
                            if "plate equilibrium" not in str(err): raise
                            row=dict(shape=label,equilibrium=0,model_ok=0,
                                backing="centre" if order==1 else "rim",force_N=load,
                                offset_mm=lever*1.e3,shear_ratio=shear,rings=96,sectors=144)
                        yield row


def conditions():
    # The first two differ only in how the controller models the same
    # uniform support. The next eight use their correct nominal law.
    yield "approx",HARD,False
    for label,s in STAGES.items(): yield label,s,True


def family(tests,seed=TUNING,n=12):
    for label,load,q in tests:
        individual=[]
        for i in range(n):
            y,w=replay(i,q,seed)
            m=describe(i,y,w,q)
            a,b,c,d,e,_=q["plan"].marks()
            err=abs(y.actual-y.request)/GF
            peak=a+int(np.argmax(err[a:b]))
            early=(y.request<.25)
            extra=dict(rise_at_N=y.request[peak],time_from_start_ms=(peak-a)*.05,
                       initial_rise_gf=max(err[a:b][early[a:b]]),
                       end_fall_gf=max(err[c:d][early[c:d]]),
                       inferred=y.scale[a-1])
            individual.append(rounded(dict(name=label,seed=seed,**m,**extra),8))
        row=aggregate(individual)
        values={k:np.percentile([x[k] for x in individual],95.)
                for k in ("initial_rise_gf","end_fall_gf")}
        print(label,load,row["strong_ok"],row["rising95_gf"],row["falling95_gf"],
              round(values["initial_rise_gf"],3),flush=True)
        yield individual,rounded(dict(seed=seed,**row,**values),8)


def survey():
    for label,s,model in conditions():
        for load in (4.,10.5):
            yield label,load,setup(load,s,model=model)


def trials(record=False):
    OUT.mkdir(parents=True,exist_ok=True)
    for name,source in (("static",static),("rows",steps),("tilt",tilt)):
        save(EVIDENCE/("grade_"+name+".csv"),tab(list(source())),record)
    sets=list(family(survey()))
    (OUT/"profiles.csv").write_text(tab([x for rows,_ in sets for x in rows]))
    save(EVIDENCE/"profiles.csv",tab([s for _,s in sets]),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    trials(**vars(p.parse_args()))
