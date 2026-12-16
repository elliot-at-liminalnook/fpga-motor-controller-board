"""Unknown gaps and moving-coil pressure changes before and after the backing."""
import argparse
from pathlib import Path
import numpy as np

from ..held import digest,data_hash,canonical
from ..baseline import tab,save
from . import EVIDENCE,OUT,GF
from . import stylus as s,stylus_tune as pole
from .reference import rounded

TRAIN=490121
FRESH=288974


def sample(i,seed=TRAIN):
    gen=np.random.default_rng([seed,i])
    r=gen.uniform
    return s.Head(carrier=r(.014,.022),disk=r(.00004,.00009),centre=r(108.,132.),
        viscous=r(.9,2.1),bias=r(-.012,.012),dry=r(.0001,.0025),yield_um=r(2.,22.),
        skin=r(38.,86.),loss=r(.016,.095),support=r(.00035,.00048),
        back=r(7000.,17000.),catch_b=r(.25,.65),ohm=r(4.39,5.65),
        inductance=r(.00040,.00064),BL=r(2.05,2.32),curve=r(.85,1.15),
        zero=r(-.00060,.00060),gain=r(.997,1.003),noise=r(.3,.49),
        sensitivity=r(2750.,4250.)/(500.*GF),outboard=np.random.default_rng([seed,i,7]).uniform(.00025,.0018),
        transport=r(.000014,.000075),
        gradient=r(-.00026,.00026),pitch=r(.0000003,.0000012),
        pos_bias=r(-.00001,.00001),pos_noise=r(0.,.00000055),
        i_pitch=r(.00004,.00020),i_bias=r(-.00045,.00045),
        v_step=r(.00018,.00074),v_gain=r(.98,1.02),extra=int(gen.integers(0,3)),
        seed=int(gen.integers(1,2**31-1)),wall=np.exp(r(np.log(2500.),np.log(100000.))),
        drag=r(2.,30.),onset=0. if i%6==0 else r(.00004,.0006),
        level=r(.00015,.00115),t0=r(0.,1.))


def evaluation(p,c,goal,window=.03,steps=48,wall=None,housing=None,fault=0):
    a=s.frames(p,goal,wall,housing,fault)
    y=s.simulate(p,c,a,steps)
    row=s.score(p,y,window)
    first=np.flatnonzero(goal>0.)[0]
    change=np.flatnonzero((goal[1:]>goal[:-1])&(goal[:-1]>0.))
    z=change[0]+1 if len(change) else len(goal)
    contact=row["touch"]
    f=y["force"]/GF
    actual=GF**-1*y["target"]
    duration=round(.020/s.FRAME)
    settled=-1
    if first+duration<z:
        d=np.cumsum(np.r_[0,np.abs(f[first:z]-actual[first:z])>.25])
        ix=np.flatnonzero((d[duration:]-d[:-duration])==0)
        if len(ix):settled=ix[0]
    at=max(0,contact-1)
    incoming=y["face_w"][at]*1000. if contact>=0 else None
    scoring=bool(row["complete"] and row["initial_gf"]<=goal[first]/GF+.5
                 and row["peak_gf"]<=max(goal)/GF+.5 and 0<=contact<=row["arrived"]<z)
    result=rounded(dict(**row,arrival_mm_s=incoming,
           settled_ms=float(settled)*.05 if settled>=0 else None,
           early=int(row["arrived"]>=0 and (contact<0 or row["arrived"]<contact)),
           all_tests=int(scoring)))
    return result,y,a


def store(suite,title,record,keep=()):
    logs=[]
    results=[]
    build=s.stand()[1]
    case_dir=OUT/title
    case_dir.mkdir(parents=True,exist_ok=True)
    for i,(label,number,p,c,goal,changes) in enumerate(suite):
        r,y,a=evaluation(p,c,goal,**changes)
        out=rounded(dict(case=i,group=label,device=number,level_gf=max(goal)/GF,
                 level_mm=1000.*p.level,k=p.skin,range_mm=1000.*p.support,wall=p.wall,
                 drag=p.drag,reach_mm=p.onset*1000.,rate=c.poke*1000.,**r))
        results.append(out)
        if i in keep:np.savez_compressed(case_dir/f"{i}.npz",**y)
        logs.append(dict(case=i,line=s.line(p,c),data=data_hash(a.tobytes()),
             settings={k:v for k,v in changes.items() if np.isscalar(v)},
             results=data_hash(np.array(list(y.values())).tobytes())))
        if i and i%50==0:print("evaluated",i,flush=True)
    receipt=dict(build=build,tool=digest(Path(s.__file__)),tune=digest(Path(pole.__file__)),
                 stand=digest(Path(__file__)),runs=logs)
    save(EVIDENCE/(title+".csv"),tab(results),record)
    save(EVIDENCE/(title+".json"),canonical(receipt),record)
    return results


def summarize(results):
    groups=dict.fromkeys(r["group"] for r in results)
    rows=[]
    for name in groups:
        grab=[x for x in results if x["group"]==name]
        row=dict(group=name,n=len(grab))
        for k in ("all_tests","complete","early","over"):
            row[k]=sum(z[k] for z in grab)
        row.update(denied=sum(z["trip"]>=0 for z in grab),
                   backing=sum(z["post_mm"]>0. for z in grab),
                   missed=sum(z["touch"]<0 for z in grab))
        for key in ("initial_gf","peak_gf","step_error_gf","windows_gf","gap_mm",
                 "arrival_mm_s","latency_ms","observed_ms","settled_ms","rms_gf","heat_mJ"):
            values=[z[key] for z in grab if z[key] is not None]
            for q,f in ((50,"median"),(95,"q95"),(100,"largest")):
                row[key+"_"+f]=np.percentile(values,q) if values else None
        rows.append(rounded(row))
        print(*(row[k] for k in ("group","n","all_tests","early","denied","backing")),
              *(round(row[k] or 0.,4) for k in
                ("initial_gf_q95","peak_gf_largest","step_error_gf_q95","windows_gf_q95",
                 "arrival_mm_s_median","settled_ms_median")),flush=True)
    return rows


def options():
    yield "force",s.Regulator(rule=0.)
    yield "pi",s.Regulator()
    yield "travel",s.Regulator(rule=2.)
    yield "limited",pole.poles(180.)
    for f in (90.,120.,150.,180.,210.,250.,300.):
        yield "t"+str(int(f)),pole.poles(f,prefilter=1.)
    yield "blend",pole.poles(180.,prefilter=1.,conditional=1.)
    yield "reduce",pole.poles(180.,prefilter=1.,rule=3.)
    yield "launch",pole.poles(180.,prefilter=1.,launch=.03)
    yield "launch12",pole.poles(180.,prefilter=1.,launch=.012)
    yield "witness",pole.poles(180.,prefilter=1.,count=7,arrival=.0026,free_limit=.012)
    yield "compromise",pole.poles(180.,prefilter=1.,launch=.02,count=5,arrival=.0022,
                                   poke=.005,free_limit=.013)


def cases():
    for tag,c in options():
        target=s.step_script(seek=.32,hold=.08)
        for i in range(36):
            yield tag,i,sample(i),c,target,{}


def main(record):
    rows=store(cases(),"stylus_panel",record)
    save(EVIDENCE/"stylus_rank.csv",tab(summarize(rows)),record)


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--record",action="store_true")
    main(a.parse_args().record)
