"""Move a costed 80 g tool. Hold out both part variations and contact locations."""
from dataclasses import replace
from pathlib import Path
import argparse
import json
import numpy as np
from . import crossover as x,cross_trials as bench,shop,OUT,EVIDENCE
from ..baseline import save,tab
from ..held import digest,need,canonical,data_hash

SEED=5793194
SIZE=16
WEIGHT=.080
q=x.q


def nominal(i,style="equal",check=bench.BLEND,goal=.025,shift=0,at=13060,
            mass=WEIGHT,stiffness=None,drag=None,**change):
    # Identical mechanical draws for all sensor and command alternatives.
    rand=np.random.default_rng([SEED,i,4917]).uniform
    torque=rand(19000.,25000.)
    damping=rand(.215,.285)
    level=rand(.000055,.000105)
    gap=rand(.035,.065)
    arg=dict(seed=SEED,shaft=torque if stiffness is None else stiffness,
             angle=gap,damp=damping if drag is None else drag,gap=level,at=at)
    t,m,panel,kit=x.coupled(i,check,style,goal=goal,
                         shift=at if shift else -1,missed=shift,**(arg|change))
    # The arm receives the same calibrated *total* attachment mass.
    spec=replace(t.spec,load=mass)
    job=replace(t,spec=spec)
    tool=replace(m,t=replace(m.t,spec=spec))
    return job,tool,panel,kit


def cases():
    names=(("raw25",dict(check=bench.RAW)),("fused25",{}),
           ("fused50",dict(goal=.05)),("fine25",dict(style="fine")))
    for i in range(SIZE):
        for tag,setting in names:
            yield tag,i,nominal(i,**setting)
    for i in range(4):
        yield "light_damping",i,nominal(i,drag=.10)
        yield "light_damping50",i,nominal(i,goal=.05,drag=.10)
        yield "fine50",i,nominal(i,goal=.05,style="fine")
        yield "uneven50",i,nominal(i,goal=.05,style="late")
    for i in (0,1):
        for key,args in (("shortage",dict(shift=-1)),("surplus",dict(shift=1)),
                ("many",dict(shift=-4)),("many_other",dict(shift=4)),
                ("raw_shortage",dict(check=bench.RAW,shift=-1)),
                ("drop",dict(fault=1)),("blank",dict(fault=2)),
                ("negative",dict(fault=3)),("reversed",dict(fault=4)),
                ("excess",dict(fault=8,terminal=5.)),("decay",dict(fault=8,terminal=-5.)),
                ("expired",dict(expired=True)),("early",dict(fault=2,at=8200))):
            yield key,i,nominal(i,**args)
    for i in range(3):
        for key,args in (("fused25",{}),("fused50",dict(goal=.05)),("excess",dict(fault=8,terminal=5.))):
            yield key+"_fine",i,nominal(i,steps=2,**args)


def install(wd):
    x.install(wd)
    # A 790 ms visit now includes over 56 million mechanical updates
    # on the finer grid. Keep all event durations and account for the
    # low bits lost when adding a short duration to the arm clock.
    q.p.arm_bench.patch(wd,"../plant/flex_arm.hpp",
        ("double removed=0.,time=0.;","double removed=0.,time=0.,residue=0.;"),
        ("        time+=dt;", """        double part=dt-residue;
        double advance=time+part;
        residue=(advance-time)-part;
        time=advance;"""))


def sources(wd,info):
    return x.sources(wd,info)|dict(schedule=digest(Path(__file__)),mass_g=WEIGHT*1000.,
        clock=digest(wd/"plant/flex_arm.hpp"),
        price=digest(shop.FILES["lines"]),bench=digest(Path(bench.__file__)),seed=SEED)


def run(name,study,setup,record,meta=None,score=None,resume=False):
    folder=OUT/name
    folder.mkdir(parents=True,exist_ok=True)
    rows=[]
    runs=[]
    with q.p.fixture(setup) as (wd,tool,info):
        title=sources(wd,info)
        if meta:title.update(meta(wd))
        build=data_hash(canonical(title).encode())
        for n,(label,i,(t,model,panel,_)) in enumerate(study()):
            key=dict(case=n,group=label,device=i)
            stim=key|dict(stimulus=data_hash(t.line().encode()))
            file=folder/f"{n}.npz"
            index=folder/f"{n}.json"
            if resume and index.is_file() and file.is_file():
                log=json.loads(index.read_text())
                need(log["build"]==build and all(log["receipt"][k]==v for k,v in stim.items())
                     and digest(file)==log["file"],"incompatible saved visit, rerun without --resume")
                result=log["result"]
                receipt=log["receipt"]
            else:
                d,z,packet=q.packet(wd,tool,t)
                result=q.score(t,model,d,z)
                error=max(abs(d[5]["time"]-np.arange(1,t.frames+1)*.00005))
                need(error<2.e-12,"compensated shaft clock")
                result["clock_fs"]=float(round(error*1.e15,4))
                signal=q.m.capture(d,z)
                if score:
                    result.update(score(t,d,z,result))
                    signal.update({"watch_"+k:d[-1][k] for k in
                        ("h","e","code_h","code_e","actual_h","actual_e","target_h","target_e")})
                else:
                    result={"scale_mm":panel["length_mm"]}|result
                np.savez_compressed(file,**signal)
                receipt=stim|dict(result=packet,signals={k:data_hash(v.tobytes()) for k,v in signal.items()})
                index.write_text(json.dumps(dict(result=result,receipt=receipt,build=build,file=digest(file)),allow_nan=False))
            rows.append(key|result)
            runs.append(receipt)
            print(n,label,i,*[result[k] for k in ("trip","mask","independent_trip",
              "peak_gf","max_error_gf","clock_fs","accepted")],flush=True)
    save(EVIDENCE/(name+".csv"),tab(rows),record)
    save(EVIDENCE/(name+".json"),canonical(title|dict(cases=runs)),record)
    print(name,len(rows),"completed")


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--record",action="store_true")
    need(0.<=WEIGHT*1.e3-shop.bill("probe")["local_g"]<1.,"mass schedule")
    arg.add_argument("--resume",action="store_true",help="reuse individually authenticated scratch visits")
    args=arg.parse_args()
    run("mounted_count",cases,install,args.record,resume=args.resume)
