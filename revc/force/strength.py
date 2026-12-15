"""How hard can the same finger squeeze?

The controller and 8:1 reduction are fixed. Compare instrument range
and two physical supports at loads of interest for lateral pinch.
Report travel, winding loss and mechanical extrapolations as independent
tests. Simulation does not establish strength, fatigue life or safety.
"""
import argparse
from dataclasses import dataclass,replace

import numpy as np
from scipy.optimize import brentq

from ..baseline import save,tab
from ..held import need,Mismatch
from . import GF,OUT,EVIDENCE
from .encounter import specimen,seconds
from .finger import FS,run
from .grip_drive import FLEX,MATCH
from .grip_panel import selected,change,physical
from .reference import rounded
from .spokes import rod
from .transition import measure
from .unseen import spectrum

SEED=1582741
# Nominal volts at 5 V excitation and manufacturer rated loads.
BRIDGES={"small":dict(range_N=780.*GF,signal_uV=4000.),
         "reference":dict(range_N=3000.*GF,signal_uV=10000.),
         "large":dict(range_N=5000.*GF,signal_uV=5000.)}
HARD=replace(FLEX,stiffness=155000.,gap=.00028,ramp=.00022)
TIMES={4.:.15,10.5:.32,20.:.55,31.4:.80}


def paths():
    # Off-axis loading and viscoelastic backing are separate challenges.
    for force in (GF,.12,1.,*TIMES):
        for label,stage in (("early",FLEX),("strong",HARD)):
            def residue(f):
                return f+stage.at(rod(stage.web,f,512)["displacement"])-force
            strip=brentq(residue,0.,force,xtol=1.e-14)
            state=rod(stage.web,strip,512)
            z=state["displacement"]
            k=stage.stiffness
            d=2.*force/(600.+np.sqrt(600.**2+1600000.*force))
            # A torque-producing current here uses peak sine phase
            # amplitude in a three-phase balanced winding.
            t=force*.035/8.
            torque_current=t/.032909
            heat=1.5*torque_current**2*.765
            yield rounded(dict(profile=label,force_N=force,motor_Nm=t,
              sinusoidal_A=torque_current,nominal_W=heat,
              cable_N=force*35./16.+5.,strain_energy_mJ=1000.*(
                  .5*600.*d*d+800000.*d**3/6.),
              cord_mm=d*1000.,free_for_object_mm=8.-1000.*(d+z),
              area_kPa=force/(np.pi*stage.web.radius**2)/1000.,
              modulus_MPa=1.e-6*k*stage.depth/(np.pi*stage.radius**2),
              simple_um=1.e6*stage.invert(force),rod_um=1.e6*z,
              support_N=force-strip,max_strip_pct=100.*state["max_strain"],
              compression_pct=100.*max(0.,z-stage.gap)/stage.depth),8)


@dataclass(frozen=True)
class Test:
    name: str
    force: float
    bridge: str="reference"
    support: str="strong"
    style: str="mechanics"

    def design(self):
        q=selected()
        stage={"early":FLEX,"strong":HARD}[self.support]
        # The same control gains, with a different nominal estimate of
        # where the support starts carrying load.
        q=change(q,plan_stop=stage.gap,plan_support=stage.stiffness,plan_ramp=stage.ramp)
        q=physical(q,**BRIDGES[self.bridge])
        t=TIMES[self.force]
        plan=replace(MATCH,high=self.force,rise=t,fall=t,during=.30)
        return q|dict(plan=plan,stage=q["stage"]|stage.inputs(),style=self.style)


def designs():
    yield Test("original4",4.,"small","early")
    yield Test("reference4",4.,support="early")
    yield Test("strong4",4.)
    yield Test("small10",10.5,"small")  # Overload counterexample.
    yield Test("early10",10.5,support="early")
    yield Test("strong10",10.5)
    yield Test("large10",10.5,"large")
    yield Test("strong20",20.)
    yield Test("large31",31.4,"large")


def world(i,q,seed):
    # A fixture of known stiffness to the evaluator only. Cycle three
    # stiffnesses against eight independently seeded motor populations.
    gap,w=specimen(i,q["stage"],seed,q["style"])
    stiffness=(2000.,10000.,30000.)[i%3]
    w["tip_mass"]*=q["place"]
    w.update(g1=0.,g2=0.,g3=0.,power=1.,pad=1./stiffness,dissipation=0.)
    return gap,w|q["extra"]


def replay(i,q,seed=SEED,refine=1):
    gap,w=world(i,q,seed)
    x=q["plan"].inputs(gap)
    while True:
        try:
            w["refine"]=refine
            y=run(x,w,q["law"],spectrum(i,True,seed))
            return y,w
        except Mismatch as err:
            if "shorter integration" not in str(err) or refine>=8: raise
            refine*=2


def describe(i,y,w,q):
    plan=q["plan"]
    a,b,c,d,e,n=plan.marks()
    m=measure(y,plan)
    last=seconds(.045)
    late=slice(c-last,c)
    error=y.actual[late]-plan.high
    compression=100.*np.maximum(0.,y.carrier-y.finger-w["face_knee"])/.002
    torque=np.abs(y.q*w["kt"])
    travel=m["travel_mm"]
    strong=(np.max(abs(error))<=.005*plan.high and m["max_N"]<=1.1*plan.high)
    ok=(not m["trip"] and not m["overload"] and m["contact"] and m["entry_ok"]
          and m["return_ok"] and m["clear"] and strong)
    return rounded(dict(i=i,k_N_m=1./w["pad"],load_N=plan.high,refine=w["refine"],
        **m,accepted_force=int(ok),within_travel=int(ok and travel<=8.),
        span_gf=w["range_N"]/GF,
        force_mean_N=np.mean(y.actual[late]),estimated_mean_N=np.mean(y.estimated[late]),
        high_mean_gf=np.mean(error)/GF,high_peak_pct=100.*np.max(abs(error))/plan.high,
        held_W=(y.heat[c-1]-y.heat[c-last-1])*FS/last,
        largest_torque_Nm=max(torque),held_torque_Nm=np.mean(torque[late]),
        peak_cable_N=6.+max(abs(y.joint))*35./16.,
        compression_pct=max(compression),supply_J=y.source[-1],
        moving_tip_mm=1.e3*max(abs(y.carrier)),
        sense_peak_N=max(abs(y.sensed)),current_limit_frames=int(np.count_nonzero(abs(y.amps)>=6.)),
        slope_N_s=FS*max(abs(np.diff(y.request[:e])))),8)


def aggregate(rows):
    def col(k): return np.array([r[k] for r in rows])
    def worst(k): return np.max(col(k))
    def med(k): return np.median(col(k))
    def tail(k): return np.percentile(col(k),95.)
    need(len(set(col("i")))==len(rows) and len(set(col("name")))==1,"strength group")
    counts={k:sum(col(k)) for k in ("overload","trip","entry_ok","return_ok","contact",
               "clear","strong_ok","force_only","completed","accepted_force","within_travel")}
    return rounded(dict(name=rows[0]["name"],force_N=rows[0]["load_N"],n=len(rows),
       **counts,travel_ok=sum(col("travel_mm")<=8.),staged20=sum(col("compression_pct")<=20.),
       travel_mm=worst("travel_mm"),worst_N=worst("max_N"),max_first_gf=worst("first_gf"),
       rising95_gf=tail("up_error_gf"),falling95_gf=tail("down_error_gf"),
       strong95_gf=tail("high_error_gf"),worst_pct=worst("high_peak_pct"),
       late95_gf=tail("return_error_gf"),max_compression_pct=worst("compression_pct"),
       max_A=worst("phase_A"),limit_frames=worst("current_limit_frames"),
       max_Nm=worst("largest_torque_Nm"),max_mean_Nm=worst("held_torque_Nm"),
       median_W=med("held_W"),hottest_W=worst("held_W"),energy_J=med("heat_J"),
       maximum_cable_N=worst("peak_cable_N"),max_speed=worst("speed_mm_s"),
       request_N_s=worst("slope_N_s"),finest=worst("refine"),
       balance_uJ=worst("balance_uJ")),8)


def trial(t,i):
    q=t.design()
    y,w=replay(i,q)
    return dict(name=t.name,**describe(i,y,w,q))


def bench():
    for test in designs():
        rows=[trial(test,i) for i in range(24)]
        print(tab([aggregate(rows)]).splitlines()[1],flush=True)
        yield from rows


def main(record=False):
    OUT.mkdir(parents=True,exist_ok=True)
    save(EVIDENCE/"strong_static.csv",tab(list(paths())),record)
    results=list(bench())
    groups=[aggregate([r for r in results if r["name"]==t.name]) for t in designs()]
    short=[aggregate([r for r in results if r["name"]==t.name and r["i"]%3==j])
           |dict(contact_N_m=float((2000.,10000.,30000.)[j])) for t in designs() for j in range(3)]
    (OUT/"strong_individual.csv").write_text(tab(results))
    save(EVIDENCE/"strong_grasp.csv",tab(groups),record)
    save(EVIDENCE/"strong_spring.csv",tab(short),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
