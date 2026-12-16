"""Preserve the integrator repair and shaped force-control experiments."""
import argparse
from collections import Counter
from . import prototype as p,jobs as j,lab,EVIDENCE
from ..reference import rounded
from ...baseline import save,tab


def result(q,k):
    if k==3:
        return j.adjustments({s:lab.engine(q,3,s) for s in (0,1,-1)})
    return j.grade(k,lab.engine(q,k),q.device.gap)


def run(record=False):
    rows=[]
    stats=Counter()
    for i in range(8):
        a=j.sample(j.POP["development"],i)
        for name in ("micro","hpcb","dc25","gm28","roller"):
            q=p.configuration(a,name)
            for law in (dict(mode=1),dict(mode=2),p.shaped(q)):
                level=law["mode"]
                b=q.modify(law=law)
                for k in j.PRESS if level==3 else (1,):
                    if k!=3:
                        y=lab.engine(b,k)
                        d=j.grade(k,y,a.gap)
                        ix=min(len(y)-1,j.first(y.peak>0.))
                        v=y.speed[max(0,ix-1)]*1000
                    else:
                        d=result(b,k)
                        v=0.
                    stats[name,level,k]+=d["success"]
                    rows.append(rounded(dict(device=i,material=a.material,motor=name,mode=level,job=k,
                        success=d["success"],trip=d["trip"],max_A=d["phase_A"],
                        travel_mm=d["travel_mm"],peak_N=d["peak_N"],tail_gf=d.get("tail_worst_gf",""),
                        approach_mm_s=v if k!=3 else "",winding_J=d["winding_J"],
                        step_error_gf=d.get("relative_gf",""),ripple_gf=d.get("ripple_gf",""),
                        track_rms_N=d.get("track_rms_N",""))))
    save(EVIDENCE/"approach.csv",tab(rows),record)
    for name in ("micro","hpcb","dc25","gm28","roller"):
        print(name,*(stats[name,l,1] for l in (1,2)),*(stats[name,3,k] for k in j.PRESS))


if __name__=="__main__":
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--record",action="store_true")
    run(cmd.parse_args().record)
